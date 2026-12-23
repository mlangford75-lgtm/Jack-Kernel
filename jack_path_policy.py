from __future__ import annotations

import hashlib
import json
import ntpath
import os
import re
from dataclasses import dataclass, field, replace
from enum import Enum
from typing import Any, Mapping, Optional, Tuple

from jack_executor_contract import FilesystemProtection, effective_protection
import jack_posix_paths


STATIC_PATH_POLICY_ENV = "JACK_PATH_POLICY_JSON"
STATIC_PATH_POLICY_VERSION = 1
STATIC_TOOL_CONTRACT_ENV = "JACK_STRUCTURED_TOOL_CONTRACTS_JSON"
POSIX_EXECUTOR_HOME_ENV = "JACK_POSIX_EXECUTOR_HOME"
EXECUTOR_PATH_STYLE_ENV = "JACK_EXECUTOR_PATH_STYLE"
EXECUTOR_PATH_ENVIRONMENT_ENV = "JACK_EXECUTOR_PATH_ENV_JSON"

# Phase 4 intentionally snapshots only environment values that are ordinary
# Windows path anchors. It does not ingest arbitrary process environment into
# the authority object.
PATH_ENVIRONMENT_KEYS = (
    "SystemRoot",
    "WINDIR",
    "SystemDrive",
    "USERPROFILE",
    "HOME",
    "HOMEDRIVE",
    "HOMEPATH",
    "APPDATA",
    "LOCALAPPDATA",
    "PROGRAMDATA",
    "PROGRAMFILES",
    "PROGRAMFILES(X86)",
    "TEMP",
    "TMP",
)

_ENV_PERCENT_RE = re.compile(r"%([^%]+)%")
_ENV_POWERSHELL_RE = re.compile(
    r"\$(?:env:([A-Za-z_][A-Za-z0-9_()]*)|\{env:([A-Za-z_][A-Za-z0-9_()]*)\})",
    re.IGNORECASE,
)
_ENV_BASH_RE = re.compile(
    r"\$(?:\{([A-Za-z_][A-Za-z0-9_()]*)\}|([A-Za-z_][A-Za-z0-9_()]*))"
)


class RepresentedPathError(ValueError):
    """Base error for represented-path normalization."""


class RepresentedPathAmbiguous(RepresentedPathError):
    """The represented target cannot be resolved from facts owned by Jack."""


class RepresentedPathNeedsExecutorCwd(RepresentedPathAmbiguous):
    """A relative represented target requires the executor's actual cwd."""


class RepresentedPathInvalid(RepresentedPathError):
    """The represented target is structurally invalid."""


class NonFilesystemPowerShellTarget(ValueError):
    """A deterministic PowerShell provider target outside filesystem authority."""


class PathAuthorizationOutcome(str, Enum):
    """Phase-4 path classification prior to Kernel SecurityOutcome mapping."""

    ALLOW = "ALLOW"
    DENY_AND_CONTINUE = "DENY_AND_CONTINUE"
    HARD_INTERRUPT = "HARD_INTERRUPT"


@dataclass(frozen=True)
class PathAuthorizationDecision:
    outcome: PathAuthorizationOutcome
    reason: str
    canonical_target: Optional[str] = None

    @property
    def hard(self) -> bool:
        return self.outcome is PathAuthorizationOutcome.HARD_INTERRUPT


@dataclass(frozen=True)
class RepresentedPathAuthorityFacts:
    """Raw deterministic Phase-4 represented-target facts.

    This is the single fact representation for represented-path normalization,
    NEVER matching, Workspace Lock membership, ambiguity, and executor-cwd
    deferral. It never claims final filesystem-object resolution or host effect.
    """

    canonical_target: Optional[str]
    never_match: bool
    workspace_configured: bool
    deterministic: bool
    inside_workspace: Optional[bool]
    invalid: bool
    deferred_to_executor: bool
    reason: str
    # None: ordinary NEVER policy. True/False: positively identified default
    # Windows read operation is eligible/restricted. Keep the raw NEVER match
    # separately for the authority ledger.
    default_windows_read: Optional[bool] = None


@dataclass(frozen=True)
class StructuredToolPathContract:
    """Host-owned contract for one exact structured filesystem tool."""

    tool_name: str
    path_fields: Tuple[str, ...]
    default_to_executor_cwd: bool = False
    operation: str = "legacy"
    argument_types: Tuple[Tuple[str, str], ...] = ()
    required_fields: Tuple[str, ...] = ()
    read_operation_field: Optional[str] = None
    read_operations: Tuple[str, ...] = ()


@dataclass(frozen=True)
class StructuredToolPathExtraction:
    """Deterministic extraction result for one completed tool call."""

    applicable: bool
    targets: Tuple[str, ...] = ()
    uses_executor_cwd: bool = False
    error: Optional[str] = None


@dataclass(frozen=True)
class CommandPathExtraction:
    """Bounded represented-target facts extracted from one command capability."""

    applicable: bool
    dialect: Optional[str] = None
    targets: Tuple[str, ...] = ()
    uses_executor_cwd: bool = False
    ambiguous: bool = False
    error: Optional[str] = None


_COMMAND_TEXT_KEYS = ("command", "cmd", "script")
_BASH_EXACT_TOOL_NAMES = frozenset({"bash"})
_POWERSHELL_EXACT_TOOL_NAMES = frozenset({"powershell", "pwsh"})
# Native Codex commands have an explicit cmd/workdir/shell contract.
# The tool identity does not establish the executor's shell dialect.
_CODEX_COMMAND_TOOL_NAMES = frozenset({"exec_command"})
_GENERIC_COMMAND_TOOL_NAMES = frozenset({"shell", "terminal", "command", "exec", "cmd"}) | _CODEX_COMMAND_TOOL_NAMES

# Simple commands whose represented filesystem scope is the executor cwd when
# no explicit target is present. This is not a claim about arbitrary child
# process behavior; Phase 4 governs represented targets, not a universal OS
# sandbox.
_BASH_CWD_SCOPED = frozenset({
    "git", "pytest", "dotnet",
})
_POWERSHELL_PATHLESS = frozenset({
    "get-process", "gps",
    "get-service", "gsv",
    "get-ciminstance",
    "get-date",
    "get-location", "gl", "pwd",
    "write-output", "echo",
    "write-host",
})
_POWERSHELL_PATH_COMMANDS = frozenset({
    "get-childitem", "gci", "dir", "ls",
    "get-item", "gi",
    "get-content", "gc", "cat", "type",
    "set-content", "sc",
    "add-content", "ac",
    "out-file",
    "remove-item", "ri", "rm", "del",
    "copy-item", "copy", "cp",
    "move-item", "move", "mv",
    "new-item", "ni",
    "test-path",
    "resolve-path",
    "set-location", "sl", "cd",
    "push-location", "pushd",
})
_BASH_PATH_COMMANDS = frozenset({
    "cd", "pushd",
    "ls", "cat", "head", "tail",
    "rm", "rmdir", "mkdir", "touch",
    "cp", "mv",
})
_COMMAND_CONTROL = frozenset({";", "&", "&&", "||", "|"})
_REDIRECT_OPS = frozenset({">", ">>", "<"})


# Pi v0.84.2 built-in structured filesystem contracts. These are exact
# executor/tool contracts, not generic JSON-key guesses. read/edit/write require
# `path`; grep/find/ls accept optional `path` and otherwise operate on the
# executor's actual cwd.
PI_STRUCTURED_PATH_CONTRACTS = (
    StructuredToolPathContract("read", ("path",)),
    StructuredToolPathContract("edit", ("path",)),
    StructuredToolPathContract("write", ("path",)),
    StructuredToolPathContract("grep", ("path",), default_to_executor_cwd=True),
    StructuredToolPathContract("find", ("path",), default_to_executor_cwd=True),
    StructuredToolPathContract("ls", ("path",), default_to_executor_cwd=True),
)


# Stock AnythingLLM v1.16.1 filesystem plugin contracts. Like Pi's native
# identities, these describe reviewed executor capabilities, not caller claims.
# Keep authority-bearing definitions in the existing measured policy source.
# Array-target reads and allowed-directory-wide search are not scalar-path
# contracts; never admit them by name or mistake their patterns for paths.
ANYTHINGLLM_INSPECTION_CONTRACTS = (
    StructuredToolPathContract(
        "filesystem-read-text-file", ("path",), False, "inspect",
        (("head", "number"), ("path", "string"), ("tail", "number")), ("path",),
    ),
    StructuredToolPathContract(
        "filesystem-list-directory", ("path",), False, "inspect",
        (("includeSizes", "boolean"), ("path", "string"), ("sortBy", "string")), ("path",),
    ),
    StructuredToolPathContract(
        "filesystem-get-file-info", ("path",), False, "inspect",
        (("path", "string"),), ("path",),
    ),
)


def responses_namespace_tool_identity(namespace: Any, name: Any) -> Optional[Tuple[str, str]]:
    """Stable representation of an exact namespace/member pair, not authority.

    Shared by startup-owned structured contracts and the Responses adapter.
    The digest prevents ambiguous delimiter/normalization collisions, while
    the bounded ASCII name remains compatible with function-tool transports.
    """
    if not isinstance(namespace, str) or not namespace or not isinstance(name, str) or not name:
        return None
    identity = json.dumps([namespace, name], ensure_ascii=True, separators=(",", ":"))
    slug = re.sub(r"[^A-Za-z0-9_-]", "_", namespace + "__" + name)[:32]
    alias = "jack_ns_" + slug + "_" + hashlib.sha256(identity.encode("ascii")).hexdigest()[:20]
    return alias, identity


def _parse_custom_tool_contracts(raw: str) -> Tuple[StructuredToolPathContract, ...]:
    """Load operator-owned versioned contracts, never model declarations."""
    if not isinstance(raw, str):
        raise RuntimeError("structured tool contracts must be startup JSON")
    if not raw.strip():
        return ()
    try:
        payload = json.loads(raw)
        if (type(payload) is not dict or set(payload) != {"version", "tools"}
                or type(payload["version"]) is not int or payload["version"] != 1
                or type(payload["tools"]) is not list or len(payload["tools"]) > 64):
            raise ValueError
        reserved = ({c.tool_name for c in PI_STRUCTURED_PATH_CONTRACTS}
                    | _BASH_EXACT_TOOL_NAMES | _POWERSHELL_EXACT_TOOL_NAMES
                    | _GENERIC_COMMAND_TOOL_NAMES)
        entries = []
        for item in payload["tools"]:
            # The existing startup registry can describe a verified Responses
            # function by its actual namespace and member, rather than requiring
            # an operator to discover a transport alias. No request can register
            # a capability; the managed Inspector namespace remains reserved.
            if type(item) is dict and "namespace" in item:
                namespace = item["namespace"]
                identity = responses_namespace_tool_identity(namespace, item.get("name"))
                if (identity is None or namespace.casefold() in
                        {"mcp__jack_inspector", "jack_inspector"}):
                    raise ValueError
                item = {key: value for key, value in item.items() if key != "namespace"}
                item["name"] = identity[0]
            base_fields = {"name", "operation", "path_fields", "argument_types", "required_fields"}
            if type(item) is not dict or set(item) not in (
                    base_fields, base_fields | {"read_operation_field", "read_operations"}):
                raise ValueError
            name, operation = item["name"], item["operation"]
            fields, schema, required = item["path_fields"], item["argument_types"], item["required_fields"]
            if (type(name) is not str or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", name)
                    or name.casefold() in reserved or operation not in ("inspect", "mutate", "non_filesystem_read", "mixed")
                    or type(schema) is not dict or not 0 <= len(schema) <= 64
                    or any(type(key) is not str or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", key)
                           or value not in ("string", "integer", "number", "boolean")
                           for key, value in schema.items())
                    or type(fields) is not list
                    or (operation == "non_filesystem_read" and bool(fields))
                    or (operation in ("inspect", "mutate") and not fields)
                    or type(required) is not list
                    or any(type(key) is not str for key in fields + required)
                    or len(set(fields)) != len(fields) or len(set(required)) != len(required)
                    or not set(fields).issubset(required) or not set(required).issubset(schema)
                    or any(schema[key] != "string" for key in fields)):
                raise ValueError
            read_field = item.get("read_operation_field")
            read_ops = item.get("read_operations", [])
            if operation == "mixed":
                if (set(item) == base_fields or type(read_field) is not str
                        or read_field not in required or schema.get(read_field) != "string"
                        or read_field in fields or type(read_ops) is not list
                        or not 1 <= len(read_ops) <= 64
                        or any(type(op) is not str or not op or len(op) > 128 for op in read_ops)
                        or len(set(read_ops)) != len(read_ops)):
                    raise ValueError
            elif set(item) != base_fields:
                raise ValueError
            reserved.add(name.casefold())
            entries.append(StructuredToolPathContract(
                name, tuple(fields), False, operation, tuple(sorted(schema.items())), tuple(sorted(required)),
                read_field, tuple(read_ops),
            ))
        return tuple(entries)
    except (ValueError, TypeError, KeyError, RecursionError):
        raise RuntimeError("Invalid host-owned structured tool contract registry") from None


@dataclass(frozen=True)
class RuntimePathPolicy:
    """Immutable host-owned Phase-4 path-policy snapshot for one runtime/lane."""

    runtime_id: str
    lane_id: str
    workspace_root: Optional[str]
    never_roots: Tuple[str, ...]
    _path_environment: Tuple[Tuple[str, str], ...] = field(
        repr=False,
        compare=True,
    )
    # Preserve explicit intent even when the same root also ships by default.
    user_never_roots: Tuple[str, ...] = ()
    # Preserve the legacy serialized spelling; ordinary locks enforce represented paths.
    workspace_mode: str = "bounded"
    path_style: str = "windows"
    custom_tool_contracts: Tuple[StructuredToolPathContract, ...] = ()
    posix_executor_home: Optional[str] = field(default=None, repr=False)

    def __post_init__(self) -> None:
        if not isinstance(self.runtime_id, str) or not self.runtime_id:
            raise ValueError("runtime_id must not be empty")
        if not isinstance(self.lane_id, str) or not self.lane_id:
            raise ValueError("lane_id must not be empty")

        if type(self.custom_tool_contracts) is not tuple or any(
            type(item) is not StructuredToolPathContract for item in self.custom_tool_contracts
        ):
            raise TypeError("custom tool contracts must be an immutable tuple")
        if self.path_style not in {"windows", "posix"}:
            raise ValueError("unsupported host path style")
        if self.posix_executor_home is not None:
            if self.path_style != "posix":
                raise ValueError("POSIX executor home requires POSIX path policy")
            jack_posix_paths.require_absolute(self.posix_executor_home)
            if any(c in self.posix_executor_home for c in "\r\n\x00"):
                raise ValueError("POSIX executor home contains unsupported control characters")
        protection = effective_protection(self.workspace_root is not None, self.workspace_mode)
        if protection is FilesystemProtection.STRICT:
            # The native runtime has no qualified containment integration.
            # Never silently treat an unqualified executor as strict.
            raise ValueError("strict executor containment is unavailable in the native runtime")
        if self.workspace_root is not None:
            self.require_absolute(self.workspace_root, "workspace_root")

        if not isinstance(self.never_roots, tuple):
            raise TypeError("never_roots must be a tuple")

        for root in self.never_roots:
            self.require_absolute(root, "never root")

        if len(self.never_roots) != len(set(self.never_roots)):
            raise ValueError("never_roots must not contain duplicates")

        if not isinstance(self.user_never_roots, tuple):
            raise TypeError("user_never_roots must be a tuple")
        for root in self.user_never_roots:
            self.require_absolute(root, "user NEVER root")
        if (len(self.user_never_roots) != len(set(self.user_never_roots))
                or not set(self.user_never_roots).issubset(self.never_roots)):
            raise ValueError("user NEVER roots must be unique members of never_roots")

        if not isinstance(self._path_environment, tuple):
            raise TypeError("_path_environment must be a tuple")

        for item in self._path_environment:
            if (
                not isinstance(item, tuple)
                or len(item) != 2
                or not isinstance(item[0], str)
                or not isinstance(item[1], str)
            ):
                raise TypeError("_path_environment entries must be string pairs")

    @property
    def workspace_enabled(self) -> bool:
        return self.workspace_root is not None

    @property
    def filesystem_protection(self) -> FilesystemProtection:
        return effective_protection(self.workspace_enabled, self.workspace_mode)

    @property
    def requires_bounded_command_contract(self) -> bool:
        return self.filesystem_protection is FilesystemProtection.BOUNDED

    def require_absolute(self, value: str, label: str) -> None:
        if self.path_style == "posix":
            jack_posix_paths.require_absolute(value)
        else:
            _require_canonical_absolute(value, label)

    def normalize(self, value: Any, *, base_root: Optional[str] = None) -> str:
        return _normalize_policy_path(self.path_style, value, base_root=base_root,
                                      environment=self.path_environment())

    def contains(self, target: str, root: str) -> bool:
        if self.path_style == "posix":
            return jack_posix_paths.contains(target, root)
        return path_is_within_or_equal(target, root)

    def object_path(self, canonical: str) -> str:
        if self.path_style == "posix":
            self.require_absolute(canonical, "canonical")
            return canonical
        return _policy_object_windows_path(canonical)

    def path_environment(self) -> Mapping[str, str]:
        # Return a new ordinary mapping so callers cannot mutate the authority
        # snapshot retained by this frozen object.
        return dict(self._path_environment)


def _strip_one_matching_quote_layer(value: str) -> str:
    text = value.strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in {"'", '"'}:
        return text[1:-1].strip()
    return text


def _normalized_environment(
    environment: Optional[Mapping[str, Any]],
) -> dict[str, str]:
    source = os.environ if environment is None else environment
    by_lower: dict[str, str] = {}

    raw_items = [(str(key), value) for key, value in source.items()]

    for key in PATH_ENVIRONMENT_KEYS:
        value = None
        for raw_key, raw_value in raw_items:
            if raw_key.lower() == key.lower():
                value = raw_value
                break
        if value is not None:
            by_lower[key.lower()] = str(value)

    return by_lower


def _expand_known_environment(
    text: str,
    environment: Mapping[str, str],
) -> str:
    result = text

    for _ in range(8):
        changed = False

        def percent(match: re.Match[str]) -> str:
            nonlocal changed
            name = match.group(1).lower()
            if name not in environment:
                raise RepresentedPathAmbiguous(
                    f"unresolved environment variable %{match.group(1)}%"
                )
            changed = True
            return environment[name]

        def powershell(match: re.Match[str]) -> str:
            nonlocal changed
            raw_name = match.group(1) or match.group(2) or ""
            name = raw_name.lower()
            if name not in environment:
                raise RepresentedPathAmbiguous(
                    f"unresolved environment variable {match.group(0)}"
                )
            changed = True
            return environment[name]

        prior = result
        result = _ENV_PERCENT_RE.sub(percent, result)
        result = _ENV_POWERSHELL_RE.sub(powershell, result)

        if result == prior or not changed:
            return result

    if _ENV_PERCENT_RE.search(result) or _ENV_POWERSHELL_RE.search(result):
        raise RepresentedPathAmbiguous(
            "environment expansion did not converge"
        )

    return result


def _normalize_known_windows_prefix(text: str) -> str:
    lowered = text.lower()

    if lowered.startswith("\\\\?\\unc\\"):
        return "\\\\" + text[8:]

    if lowered.startswith("\\\\?\\"):
        remainder = text[4:]
        drive, tail = ntpath.splitdrive(remainder)
        if drive and tail.startswith(("\\", "/")):
            return remainder
        raise RepresentedPathAmbiguous(
            "unsupported Win32 extended-length namespace"
        )

    if lowered.startswith("\\??\\"):
        remainder = text[4:]
        drive, tail = ntpath.splitdrive(remainder)
        if drive and tail.startswith(("\\", "/")):
            return remainder
        raise RepresentedPathAmbiguous(
            "unsupported NT object-manager path namespace"
        )

    if lowered.startswith("\\\\.\\"):
        raise RepresentedPathAmbiguous(
            "Win32 device namespace is not a canonical filesystem target"
        )

    return text


def _normalize_standard_win32_segment_endings(text: str) -> str:
    """Apply ordinary Win32 segment trimming without invoking the filesystem."""
    drive, tail = ntpath.splitdrive(text)
    parts = tail.split("\\")
    normalized = []
    for part in parts:
        if part in {"", ".", ".."}:
            normalized.append(part)
            continue
        trimmed = part.rstrip(" .")
        if not trimmed:
            raise RepresentedPathAmbiguous(
                "Win32 segment normalization produced an empty path component"
            )
        normalized.append(trimmed)
    return drive + "\\".join(normalized)


def _policy_object_windows_path(canonical: str) -> str:
    """Return the base filesystem object used only for policy containment."""
    _require_canonical_absolute(canonical, "canonical")
    drive, tail = ntpath.splitdrive(canonical)
    parts = tail.split("\\")
    owner_parts = []
    for part in parts:
        if not part:
            owner_parts.append(part)
            continue
        if ":" in part:
            owner = part.split(":", 1)[0]
            if not owner:
                raise RepresentedPathAmbiguous(
                    "NTFS stream target does not expose a deterministic owner object"
                )
            part = owner
        owner_parts.append(part)
    owner_path = ntpath.normcase(
        ntpath.normpath(drive + "\\".join(owner_parts))
    )
    if not _is_absolute_windows_path(owner_path):
        raise RepresentedPathAmbiguous(
            "policy comparison path did not normalize to an absolute Windows path"
        )
    return owner_path


def _is_absolute_windows_path(path: str) -> bool:
    drive, tail = ntpath.splitdrive(path)

    if drive.startswith("\\\\"):
        return bool(tail.startswith("\\") or tail == "")

    if drive:
        return tail.startswith("\\")

    return False


def _is_drive_relative(path: str) -> bool:
    drive, tail = ntpath.splitdrive(path)
    return bool(drive) and not drive.startswith("\\\\") and not tail.startswith("\\")


def _require_canonical_absolute(path: str, label: str) -> None:
    if not isinstance(path, str) or not path:
        raise ValueError(f"{label} must be a non-empty string")
    if path != ntpath.normcase(ntpath.normpath(path)):
        raise ValueError(f"{label} must already be canonical")
    if not _is_absolute_windows_path(path):
        raise ValueError(f"{label} must be absolute")


def normalize_represented_windows_path(
    value: Any,
    *,
    base_root: Optional[str] = None,
    environment: Optional[Mapping[str, Any]] = None,
    preserve_case: bool = False,
) -> str:
    """Lexically normalize one represented Windows filesystem target.

    This function intentionally does not touch the filesystem. It does not call
    resolve(), stat(), realpath(), or any API that could imply object-level
    attestation. The result is only Jack's canonical represented target.
    """

    if not isinstance(value, str):
        raise RepresentedPathInvalid("represented path must be a string")

    text = _strip_one_matching_quote_layer(value)

    if not text:
        raise RepresentedPathInvalid("represented path must not be empty")

    if "\x00" in text:
        raise RepresentedPathInvalid("represented path contains NUL")

    env = _normalized_environment(environment)
    text = _expand_known_environment(text, env)
    lowered_before_prefix = text.casefold()
    extended_namespace = (
        lowered_before_prefix.startswith("\\\\?\\")
        or lowered_before_prefix.startswith("\\??\\")
    )
    text = _normalize_known_windows_prefix(text)
    text = text.replace("/", "\\")

    if _is_drive_relative(text):
        raise RepresentedPathAmbiguous(
            "drive-relative Windows path has executor-dependent meaning"
        )

    if text.startswith("\\") and not text.startswith("\\\\"):
        if base_root is None:
            raise RepresentedPathAmbiguous(
                "current-drive-rooted Windows path requires the executor's current drive"
            )
        _require_canonical_absolute(base_root, "base_root")
        base_drive, _ = ntpath.splitdrive(base_root)
        if not re.fullmatch(r"[A-Za-z]:", base_drive):
            raise RepresentedPathAmbiguous(
                "current-drive-rooted Windows path cannot derive a drive from executor cwd"
            )
        text = base_drive + text

    if not _is_absolute_windows_path(text):
        if base_root is None:
            raise RepresentedPathNeedsExecutorCwd(
                "relative represented path requires the executor's actual cwd"
            )
        _require_canonical_absolute(base_root, "base_root")
        text = ntpath.join(base_root, text)

    if not extended_namespace:
        text = _normalize_standard_win32_segment_endings(text)

    canonical = ntpath.normpath(text)
    if not preserve_case:
        canonical = ntpath.normcase(canonical)

    if not _is_absolute_windows_path(canonical):
        raise RepresentedPathAmbiguous(
            "represented path did not normalize to an absolute Windows path"
        )

    return canonical


def _normalize_policy_path(style: str, value: Any, *, base_root=None, environment=None) -> str:
    if style == "windows":
        return normalize_represented_windows_path(value, base_root=base_root, environment=environment)
    try:
        return jack_posix_paths.normalize(value, base_root=base_root)
    except jack_posix_paths.PosixCwdRequired as exc:
        raise RepresentedPathNeedsExecutorCwd(str(exc)) from None
    except jack_posix_paths.UnresolvedPosixPath as exc:
        raise RepresentedPathAmbiguous(str(exc)) from None
    except jack_posix_paths.InvalidPosixPath as exc:
        raise RepresentedPathInvalid(str(exc)) from None


def path_is_within_or_equal(target: str, root: str) -> bool:
    """Component-aware Windows path containment; never a string-prefix check."""

    _require_canonical_absolute(target, "target")
    _require_canonical_absolute(root, "root")

    try:
        common = ntpath.commonpath((target, root))
    except ValueError:
        return False

    return ntpath.normcase(common) == root


def _default_windows_never_roots(
    environment: Mapping[str, str],
) -> Tuple[str, ...]:
    candidates = []

    system_root = (
        environment.get("systemroot")
        or environment.get("windir")
        or ""
    ).strip()

    system_drive = environment.get("systemdrive", "").strip()

    if system_root:
        candidates.append(system_root)
        if not system_drive:
            system_drive = ntpath.splitdrive(system_root)[0]

    if system_drive:
        candidates.extend(
            (
                system_drive + r"\Boot",
                system_drive + r"\Recovery",
                system_drive + r"\System Volume Information",
            )
        )

    normalized = []
    for candidate in candidates:
        try:
            canonical = normalize_represented_windows_path(
                candidate,
                environment=environment,
            )
        except RepresentedPathError:
            continue
        if canonical not in normalized:
            normalized.append(canonical)

    return tuple(normalized)


def _canonical_windows_root(environment: Mapping[str, str]) -> Optional[str]:
    system_root = environment.get("systemroot") or environment.get("windir")
    if not system_root:
        return None
    try:
        return normalize_represented_windows_path(system_root, environment=environment)
    except RepresentedPathError:
        return None


def _explicit_never_match(policy: RuntimePathPolicy, target: str) -> bool:
    # Retain non-default restrictions from direct/legacy policy construction
    # as well as explicit startup restrictions that duplicate factory roots.
    defaults = (frozenset(_default_windows_never_roots(policy.path_environment()))
                if policy.path_style == "windows" else frozenset())
    return any(
        policy.contains(target, root)
        for root in policy.never_roots
        if root in policy.user_never_roots or root not in defaults
    )


def _effective_never_match(policy: RuntimePathPolicy, target: str) -> bool:
    """Factory Windows Temp exception; user NEVER rules always take precedence.

    This is represented-path policy, not a permission grant or filesystem
    object attestation. No exception for SystemTemp or other Windows subtrees.
    """
    matches = tuple(root for root in policy.never_roots
                    if policy.contains(target, root))
    if not matches:
        return False
    if policy.path_style == "posix":
        return True
    system = _canonical_windows_root(policy.path_environment())
    if system is None or matches != (system,) or _explicit_never_match(policy, target):
        return True
    temp = ntpath.normcase(ntpath.normpath(ntpath.join(system, "Temp")))
    return not path_is_within_or_equal(target, temp)


def build_runtime_path_policy(
    *,
    runtime_id: str,
    lane_id: str,
    raw_json: str,
    host_environment: Optional[Mapping[str, Any]] = None,
    path_style: Optional[str] = None,
    tool_contracts_json: Optional[str] = None,
    posix_executor_home: Optional[str] = None,
) -> RuntimePathPolicy:
    """Build one immutable host-owned Phase-4 startup policy snapshot.

    `raw_json` is startup configuration transport. After construction, authority
    resides only in the returned runtime/lane-bound immutable object.
    """

    if not isinstance(raw_json, str):
        raise TypeError("raw_json must be a string")

    # Explicit operator-owned executor namespace for a dedicated runtime.
    # Do not import Kernel-host path anchors into a remote environment.
    # Explicit programmatic callers retain their existing contract.
    if path_style is None and host_environment is None:
        configured_style = os.getenv(EXECUTOR_PATH_STYLE_ENV, "").strip().lower()
        configured_environment = os.getenv(EXECUTOR_PATH_ENVIRONMENT_ENV, "").strip()
        if configured_environment and not configured_style:
            raise RuntimeError("Executor path environment requires an explicit executor path style")
        if configured_style:
            if configured_style not in {"windows", "posix"}:
                raise RuntimeError("Unsupported configured executor path style")
            path_style = configured_style
            try:
                anchors = json.loads(configured_environment) if configured_environment else {}
                if type(anchors) is not dict or any(
                    type(key) is not str or type(value) is not str
                    or key.casefold() not in {name.casefold() for name in PATH_ENVIRONMENT_KEYS}
                    or any(c in value for c in "\r\n\x00")
                    for key, value in anchors.items()
                ):
                    raise ValueError
                if len({key.casefold() for key in anchors}) != len(anchors):
                    raise ValueError
            except (ValueError, TypeError):
                raise RuntimeError("Invalid configured executor path environment") from None
            host_environment = anchors
            if configured_style == "windows":
                remote_environment = _normalized_environment(anchors)
                root = _canonical_windows_root(remote_environment)
                if not root or not re.fullmatch(r"[a-z]:\\.+", root):
                    raise RuntimeError("Configured Windows executor requires an absolute SystemRoot")
                drive = ntpath.splitdrive(root)[0]
                supplied_drive = remote_environment.get("systemdrive")
                if supplied_drive and supplied_drive.casefold() != drive.casefold():
                    raise RuntimeError("Configured Windows executor SystemDrive contradicts SystemRoot")
                if not supplied_drive:
                    host_environment = dict(anchors, SystemDrive=drive)

    environment = _normalized_environment(host_environment)
    snapshot = tuple(sorted(environment.items()))
    # Startup-owned selection, never selected by a model or tool request.
    style = path_style or ("windows" if os.name == "nt" or environment.get("systemroot") or environment.get("windir") else "posix")
    if style not in {"windows", "posix"}:
        raise RuntimeError("unsupported host path style")

    if raw_json.strip():
        try:
            payload = json.loads(raw_json)
        except Exception:
            raise RuntimeError(
                f"{STATIC_PATH_POLICY_ENV} must contain valid JSON"
            ) from None

        if not isinstance(payload, dict):
            raise RuntimeError(
                f"{STATIC_PATH_POLICY_ENV} must be a JSON object"
            )

        version = payload.get("version")
        if type(version) is not int or version not in {STATIC_PATH_POLICY_VERSION, 2}:
            raise RuntimeError(f"{STATIC_PATH_POLICY_ENV} version must be 1 or 2")
        fields = {"version", "workspace_root", "never_paths"}
        if version == 2:
            fields.add("workspace_mode")
        if set(payload) != fields:
            raise RuntimeError(
                f"{STATIC_PATH_POLICY_ENV} has unsupported top-level fields"
            )

        raw_workspace = payload.get("workspace_root")
        raw_never = payload.get("never_paths")
        workspace_mode = payload.get("workspace_mode", "bounded")
    else:
        raw_workspace = None
        raw_never = []
        workspace_mode = "bounded"

    if type(workspace_mode) is not str:
        raise RuntimeError("workspace_mode must be a string")
    try:
        protection = effective_protection(raw_workspace is not None, workspace_mode)
    except ValueError as exc:
        raise RuntimeError(str(exc)) from None
    if protection is FilesystemProtection.STRICT:
        raise RuntimeError("strict executor containment is unavailable; no qualified adapter is installed")

    if raw_workspace is not None and not isinstance(raw_workspace, str):
        raise RuntimeError(
            f"{STATIC_PATH_POLICY_ENV} workspace_root must be a string or null"
        )

    if not isinstance(raw_never, list) or not all(
        isinstance(item, str) for item in raw_never
    ):
        raise RuntimeError(
            f"{STATIC_PATH_POLICY_ENV} never_paths must be a list of strings"
        )

    try:
        workspace_root = (
            _normalize_policy_path(style, raw_workspace, environment=environment)
            if raw_workspace is not None
            else None
        )
    except RepresentedPathError as exc:
        raise RuntimeError(
            f"{STATIC_PATH_POLICY_ENV} workspace_root is not a deterministic absolute host path: {exc}"
        ) from None

    never_roots = list(_default_windows_never_roots(environment)) if style == "windows" else []
    user_never_roots = []

    for raw_root in raw_never:
        try:
            canonical = _normalize_policy_path(style, raw_root, environment=environment)
        except RepresentedPathError as exc:
            raise RuntimeError(
                f"{STATIC_PATH_POLICY_ENV} contains an invalid NEVER path: {exc}"
            ) from None

        if canonical not in never_roots:
            never_roots.append(canonical)
        if canonical not in user_never_roots:
            user_never_roots.append(canonical)

    configured_home = (os.getenv(POSIX_EXECUTOR_HOME_ENV, "") if posix_executor_home is None else posix_executor_home)
    if configured_home:
        try:
            if style != "posix":
                raise ValueError
            jack_posix_paths.require_absolute(configured_home)
            if any(c in configured_home for c in "\r\n\x00"):
                raise ValueError
        except (ValueError, TypeError):
            raise RuntimeError("Invalid configured POSIX executor home") from None
    policy = RuntimePathPolicy(
        runtime_id=runtime_id,
        lane_id=lane_id,
        workspace_root=workspace_root,
        never_roots=tuple(never_roots),
        _path_environment=snapshot,
        user_never_roots=tuple(user_never_roots),
        workspace_mode=workspace_mode,
        path_style=style,
        posix_executor_home=configured_home or None,
        custom_tool_contracts=_parse_custom_tool_contracts(
            os.getenv(STATIC_TOOL_CONTRACT_ENV, "") if tool_contracts_json is None else tool_contracts_json
        ),
    )
    if workspace_root is not None and _effective_never_match(policy, workspace_root):
        raise RuntimeError(
            f"{STATIC_PATH_POLICY_ENV} workspace_root cannot be inside a NEVER root"
        )
    return policy


def _structured_tool_path_contract(
    tool_name: Any,
    custom_contracts: Tuple[StructuredToolPathContract, ...] = (),
) -> Optional[StructuredToolPathContract]:
    if not isinstance(tool_name, str):
        return None

    normalized = tool_name.strip().casefold()

    for contract in PI_STRUCTURED_PATH_CONTRACTS:
        if normalized == contract.tool_name:
            return contract
    for contract in custom_contracts:
        if tool_name == contract.tool_name:
            return contract
    return None


def extract_structured_tool_paths(
    tool_name: Any,
    arguments: Any,
    *,
    path_style: str = "windows",
    custom_contracts: Tuple[StructuredToolPathContract, ...] = (),
) -> StructuredToolPathExtraction:
    """Extract represented targets only under exact host-owned tool contracts."""

    contract = _structured_tool_path_contract(tool_name, custom_contracts)

    if contract is None:
        return StructuredToolPathExtraction(
            applicable=False,
        )

    if isinstance(arguments, str):
        try:
            def unique_object(pairs):
                result = {}
                for key, value in pairs:
                    if key in result:
                        raise ValueError("ambiguous structured argument")
                    result[key] = value
                return result
            parsed = json.loads(arguments, object_pairs_hook=unique_object)
        except Exception:
            return StructuredToolPathExtraction(
                applicable=True,
                error="structured filesystem tool arguments are not valid JSON",
            )
    elif isinstance(arguments, dict):
        parsed = dict(arguments)
    else:
        return StructuredToolPathExtraction(
            applicable=True,
            error="structured filesystem tool arguments must be an object",
        )

    if not isinstance(parsed, dict):
        return StructuredToolPathExtraction(
            applicable=True,
            error="structured filesystem tool arguments must be an object",
        )

    if contract.argument_types or contract.operation == "non_filesystem_read":
        schema = dict(contract.argument_types)
        types = {"string": (str,), "integer": (int,), "number": (int, float), "boolean": (bool,)}
        if (not set(contract.required_fields).issubset(parsed)
                or not set(parsed).issubset(schema)
                or any(type(value) not in types[schema[key]] for key, value in parsed.items())):
            return StructuredToolPathExtraction(
                applicable=True, error="structured filesystem arguments violate host-owned contract schema",
            )

    if contract.operation == "non_filesystem_read" or (contract.operation == "mixed" and not contract.path_fields):
        return StructuredToolPathExtraction(applicable=False)

    targets = []

    for field_name in contract.path_fields:
        if field_name not in parsed:
            continue

        value = parsed.get(field_name)

        if not isinstance(value, str) or not (value if path_style == "posix" else value.strip()):
            return StructuredToolPathExtraction(
                applicable=True,
                error="structured filesystem path field must be a non-empty string",
            )

        target = value if path_style == "posix" else value.strip()

        if target not in targets:
            targets.append(target)

    if not targets:
        if contract.default_to_executor_cwd:
            return StructuredToolPathExtraction(
                applicable=True,
                uses_executor_cwd=True,
            )
        return StructuredToolPathExtraction(
            applicable=True,
            error="structured filesystem tool did not expose a represented path",
        )

    return StructuredToolPathExtraction(
        applicable=True,
        targets=tuple(targets),
    )


def is_command_capability_tool_name(tool_name: Any) -> bool:
    """Return whether Jack recognizes this as a command-capability tool name."""
    name = str(tool_name or "").strip().casefold()
    return name in (
        _BASH_EXACT_TOOL_NAMES
        | _POWERSHELL_EXACT_TOOL_NAMES
        | _GENERIC_COMMAND_TOOL_NAMES
    )


def _command_dialect_for_tool(
    tool_name: Any,
    explicit_dialect: Any = None,
) -> Optional[str]:
    name = str(tool_name or "").strip().casefold()
    dialect = str(explicit_dialect or "").strip().casefold()
    # Explicit POSIX-shell declarations use only the shared bounded lexical
    # subset, not a claim that every zsh/sh feature behaves like Bash.
    if dialect in {"sh", "zsh"}:
        dialect = "bash"

    # An exact host-owned tool identity cannot lose its existing path
    # coverage because a transport advertises a different shell dialect.
    if name in _BASH_EXACT_TOOL_NAMES:
        return "bash"

    if name in _POWERSHELL_EXACT_TOOL_NAMES:
        return "powershell"

    if name in _GENERIC_COMMAND_TOOL_NAMES:
        return dialect if dialect in {"bash", "powershell"} else None

    # A cooperating executor adapter may bind an otherwise custom command tool
    # by supplying an explicit supported dialect.
    if dialect in {"bash", "powershell"}:
        return dialect

    return None


def _command_text_from_arguments(arguments: Any) -> Tuple[Optional[str], Optional[str]]:
    if isinstance(arguments, str):
        try:
            parsed = json.loads(arguments)
        except Exception:
            return None, "command tool arguments are not valid JSON"
    elif isinstance(arguments, dict):
        parsed = dict(arguments)
    else:
        return None, "command tool arguments must be an object"

    if not isinstance(parsed, dict):
        return None, "command tool arguments must be an object"

    values = [
        parsed.get(key)
        for key in _COMMAND_TEXT_KEYS
        if isinstance(parsed.get(key), str) and parsed.get(key).strip()
    ]

    if len(values) != 1:
        return None, "command tool must expose exactly one command string"

    return values[0].strip(), None


def _bash_environment_value(
    name: str,
    environment: Mapping[str, str],
) -> Optional[str]:
    key = str(name or "").strip().casefold()
    aliases = {
        "home": ("home", "userprofile"),
        "userprofile": ("userprofile", "home"),
        "windir": ("windir", "systemroot"),
        "systemroot": ("systemroot", "windir"),
    }
    for candidate in aliases.get(key, (key,)):
        value = environment.get(candidate)
        if isinstance(value, str) and value:
            return value
    return None


def _expand_known_bash_environment(
    value: str,
    environment: Mapping[str, str],
) -> str:
    def repl(match: re.Match[str]) -> str:
        name = match.group(1) or match.group(2) or ""
        resolved = _bash_environment_value(name, environment)
        if resolved is None:
            raise RepresentedPathAmbiguous(
                f"unknown Bash environment variable {name!r}"
            )
        return resolved

    return _ENV_BASH_RE.sub(repl, value)


def _expand_shell_home(
    value: str,
    environment: Mapping[str, str],
) -> str:
    text = str(value or "")
    if text == "~" or text.startswith("~/") or text.startswith("~\\"):
        home = _bash_environment_value("HOME", environment)
        if home is None:
            raise RepresentedPathAmbiguous("shell home directory is unavailable")
        suffix = text[1:].lstrip("/\\")
        return ntpath.join(home, suffix) if suffix else home
    if text.startswith("~"):
        raise RepresentedPathAmbiguous(
            "named-user home expansion is outside the bounded Restricted Paths / Workspace Lock contract"
        )
    return text


def _map_windows_compat_bash_path(
    value: str,
    executor_platform: Optional[str],
) -> str:
    text = str(value or "")
    platform = str(executor_platform or "").strip().casefold()
    if platform not in {"win32", "windows"}:
        return text

    for pattern in (
        r"^/mnt/([A-Za-z])(?:/(.*))?$",
        r"^/cygdrive/([A-Za-z])(?:/(.*))?$",
        r"^/([A-Za-z])(?:/(.*))?$",
    ):
        match = re.match(pattern, text)
        if match:
            drive = match.group(1).upper() + ":"
            tail = match.group(2) or ""
            return drive + ("\\" + tail.replace("/", "\\") if tail else "\\")
    return text


def _normalize_powershell_filesystem_target(value: str) -> str:
    """Reduce deterministic FileSystem qualification without claiming other providers."""
    text = str(value or "").strip()
    match = re.match(
        r"(?i)^(?:(?:Microsoft\.PowerShell\.Core\\)?FileSystem)::(.+)$",
        text,
    )
    if match:
        return match.group(1)
    if (
        re.match(r"^[A-Za-z]:", text)
        or text.startswith("\\")
        or text.startswith(".")
        or text.startswith("~")
    ):
        return text
    if re.match(
        r"(?i)^(?:[A-Za-z_][A-Za-z0-9_.-]*\\)?[A-Za-z_][A-Za-z0-9_.-]*::.+$",
        text,
    ):
        raise NonFilesystemPowerShellTarget(
            "PowerShell target belongs to a non-FileSystem or unknown provider"
        )
    provider_drive = re.match(r"^([A-Za-z_][A-Za-z0-9_.-]*):", text)
    if provider_drive and len(provider_drive.group(1)) != 1:
        raise NonFilesystemPowerShellTarget(
            "PowerShell target uses a provider drive rather than a Windows drive letter"
        )
    return text


def _prepare_command_target(
    policy: RuntimePathPolicy,
    target: str,
    *,
    dialect: str,
    executor_platform: Optional[str],
) -> str:
    environment = policy.path_environment()
    if policy.path_style == "posix":
        prepared = str(target or "")
        if prepared.startswith("~"):
            # Shell-dependent home expansion must not be treated as a literal.
            raise RepresentedPathAmbiguous("shell home expansion is executor-dependent")
        if dialect == "bash" and _ENV_BASH_RE.search(prepared):
            raise RepresentedPathAmbiguous("shell environment is executor-dependent")
        return prepared
    prepared = _strip_token_quotes(str(target or "").strip())
    if dialect == "powershell":
        prepared = _normalize_powershell_filesystem_target(prepared)
    prepared = _expand_shell_home(
        prepared,
        environment,
    )
    if dialect == "bash":
        prepared = _expand_known_bash_environment(prepared, environment)
        prepared = _map_windows_compat_bash_path(prepared, executor_platform)
    return prepared


def _bash_command_dynamic_syntax(
    value: str,
    environment: Optional[Mapping[str, str]],
) -> bool:
    text = str(value or "")
    if environment is not None:
        normalized = _normalized_environment(environment)

        def scrub(match: re.Match[str]) -> str:
            name = match.group(1) or match.group(2) or ""
            return "" if _bash_environment_value(name, normalized) is not None else match.group(0)

        text = _ENV_BASH_RE.sub(scrub, text)

    return bool(
        re.search(
            r"`|\$\(|\$\{|\$(?:[A-Za-z_]|[0-9@*#?$!-])|"
            r"<\(|>\(|\*|\?|\[[^\]]*\]|\{|\}",
            text,
        )
    )


def _has_unresolved_dynamic_shell_syntax(
    value: str,
    dialect: str,
    *,
    environment: Optional[Mapping[str, str]] = None,
) -> bool:
    text = str(value or "")

    if dialect == "bash":
        return _bash_command_dynamic_syntax(text, environment)

    # Allow deterministic PowerShell environment references because the path
    # normalizer owns a frozen host-environment snapshot for them.
    scrubbed = _ENV_POWERSHELL_RE.sub("", text)
    return bool(
        re.search(
            r"\$\(|@\(|[{}]|`(?![\"'])|\$(?!env:|\{env:)|\*|\?|\[[^\]]*\]",
            scrubbed,
            re.IGNORECASE,
        )
    )


def _shell_tokens(command: str, dialect: str) -> Optional[list[str]]:
    import shlex

    try:
        if dialect == "bash":
            lexer = shlex.shlex(
                command,
                posix=True,
                punctuation_chars=";&|<>",
            )
        else:
            lexer = shlex.shlex(
                command,
                posix=False,
                punctuation_chars=";&|<>",
            )
        lexer.whitespace_split = True
        lexer.commenters = ""
        return list(lexer)
    except Exception:
        return None


def _strip_token_quotes(value: str) -> str:
    token = str(value or "").strip()
    if len(token) >= 2 and token[0] == token[-1] and token[0] in {"'", '"'}:
        token = token[1:-1]
    return token


def _token_is_fully_quoted(value: str) -> bool:
    token = str(value or "").strip()
    return (
        len(token) >= 2
        and token[0] == token[-1]
        and token[0] in {"'", '"'}
    )


def _token_has_unresolved_command_expression(
    token: str,
    dialect: str,
) -> bool:
    raw = str(token or "").strip()
    if not raw or _token_is_fully_quoted(raw):
        return False

    if dialect == "bash":
        # Tilde and brace expansion materially change represented paths even
        # when no dollar-sign substitution is present.
        return raw.startswith("~") or "{" in raw or "}" in raw

    lowered = raw.casefold()
    provider_qualified = bool(
        re.match(
            r"(?i)^(?:[A-Za-z_][A-Za-z0-9_.-]*\\)?[A-Za-z_][A-Za-z0-9_.-]*::.+$",
            raw,
        )
    )

    # PowerShell expression/splatting constructs can compute a path while the
    # superficial tokens each appear harmless. Treat them as ambiguous instead
    # of pretending the bounded adapter evaluated the expression.
    return (
        raw.startswith("~")
        or raw.startswith("@")
        or raw in {"+", ","}
        or ("::" in raw and not provider_qualified)
        or raw.startswith("(")
        or raw.endswith(")")
        or raw.startswith("[")
        or raw.endswith("]")
        or lowered == "-f"
    )


def _segment_command_name(
    tokens: list[str],
    dialect: str,
) -> str:
    if not tokens:
        return ""

    filtered = []
    skip_redirect_target = False
    for token in tokens:
        if skip_redirect_target:
            skip_redirect_target = False
            continue
        if token in _REDIRECT_OPS:
            skip_redirect_target = True
            continue
        filtered.append(_strip_token_quotes(token))

    if not filtered:
        return ""

    return ntpath.basename(filtered[0]).casefold()


def _segment_changes_cwd(
    tokens: list[str],
    dialect: str,
) -> bool:
    command = _segment_command_name(tokens, dialect)

    if dialect == "bash":
        return command in {"cd", "pushd", "popd"}

    return command in {
        "set-location", "sl", "cd",
        "push-location", "pushd",
        "pop-location", "popd",
    }


def _looks_path_like_cli_value(value: str) -> bool:
    text = _strip_token_quotes(value)
    if not text:
        return False

    return bool(
        "\\" in text
        or "/" in text
        or text.startswith((".", "~"))
        or re.match(r"^[A-Za-z]:", text)
        or text.startswith("\\\\")
    )


def _unknown_command_path_operands(
    args: list[str], *, path_style: str = "windows",
) -> Tuple[str, ...]:
    """Retain visible path operands without claiming unknown command semantics.

    An ambiguous command is still ambiguous. Positive, represented filesystem
    paths must nevertheless reach the same policy gate as recognized commands.
    URI operands and arbitrary option expressions are not filesystem facts.
    """
    targets = []
    for arg in args:
        value = _strip_token_quotes(arg)
        if not value:
            continue
        # Common literal option=value / name=value operands (for example,
        # --output=path). Do not interpret arbitrary expressions as paths.
        if "=" in value:
            name, candidate = value.split("=", 1)
            if re.fullmatch(r"(?:--?)?[A-Za-z][A-Za-z0-9_-]*", name):
                value = _strip_token_quotes(candidate)
        if value.startswith("-") or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*://", value):
            continue
        if path_style == "posix":
            # Retain existing POSIX path coverage; a slash-rooted path is
            # native syntax there rather than a Windows compatibility guess.
            represented = _looks_path_like_cli_value(value)
        else:
            represented = bool(
                re.match(r"^[A-Za-z]:[\\/]", value)
                or re.match(r"^(?:\\\\|//)[^\\/]+[\\/][^\\/]+", value)
                or re.match(r"^/(?:mnt|cygdrive)/[A-Za-z](?:/|$)", value)
                or re.match(r"^\.\.[\\/]", value)
                or re.match(r"^(?:%[A-Za-z_][A-Za-z0-9_()]*%|\$(?:env:[A-Za-z_][A-Za-z0-9_()]*|\{env:[A-Za-z_][A-Za-z0-9_()]*\}|\{[A-Za-z_][A-Za-z0-9_()]*\}|[A-Za-z_][A-Za-z0-9_()]*))[\\/]", value, re.IGNORECASE)
            )
        if represented:
            targets.append(value)
    return tuple(targets)


def _path_operand_tokens(tokens: list[str]) -> Tuple[Tuple[str, ...], bool]:
    targets = []
    ambiguous = False
    index = 0

    while index < len(tokens):
        token = tokens[index]
        if token in _REDIRECT_OPS:
            if index + 1 >= len(tokens):
                return tuple(targets), True
            target = _strip_token_quotes(tokens[index + 1])
            if not target:
                return tuple(targets), True
            targets.append(target)
            index += 2
            continue
        if token.startswith("<<") or token in {">&", "<&", ">|"}:
            ambiguous = True
        index += 1

    return tuple(targets), ambiguous


def _split_command_segments(tokens: list[str]) -> list[list[str]]:
    segments = []
    current = []

    for token in tokens:
        if token in _COMMAND_CONTROL:
            if current:
                segments.append(current)
                current = []
            continue
        current.append(token)

    if current:
        segments.append(current)

    return segments


def _pytest_path_operands(args: list[str]) -> Tuple[str, ...]:
    """Separate known pytest expression values from actual test/output paths."""
    targets = []
    value_options = {"-k", "-m", "-o", "-W", "-n", "--override-ini",
                     "--numprocesses", "--dist", "--tb", "--color", "--capture",
                     "--maxfail", "--verbosity", "--import-mode"}
    path_options = {"--basetemp", "--rootdir", "--confcutdir", "--junitxml",
                    "--junit-xml", "-c", "--log-file", "--ignore", "--ignore-glob"}
    index = 0
    end_options = False
    while index < len(args):
        item = args[index]
        index += 1
        if not end_options and item == "--":
            end_options = True
            continue
        if not end_options and item.startswith("-"):
            option, equal, value = item.partition("=")
            if option in value_options:
                if not equal and index < len(args):
                    index += 1
                continue
            if option in path_options:
                if not equal and index < len(args):
                    value = args[index]
                    index += 1
                if value:
                    targets.append(value)
                continue
            if any(item.startswith(flag) and len(item) > len(flag)
                   for flag in ("-k", "-m", "-o", "-W", "-n")):
                continue
            if equal and _looks_path_like_cli_value(value):
                targets.append(value)
            continue
        if item:
            # A pytest node id contains a real path before its test selector.
            targets.append(item.split("::", 1)[0])
    return tuple(target for target in targets if target)


def _bash_segment_targets(tokens: list[str], *, path_style: str = "windows") -> Tuple[Tuple[str, ...], bool, bool]:
    """Return targets, uses_cwd, ambiguous for one simple Bash segment."""

    if not tokens:
        return (), False, False

    redirects, ambiguous = _path_operand_tokens(tokens)
    filtered = []
    skip_redirect_target = False

    for token in tokens:
        if skip_redirect_target:
            skip_redirect_target = False
            continue
        if token in _REDIRECT_OPS:
            skip_redirect_target = True
            continue
        filtered.append(token)

    if not filtered:
        return redirects, False, True

    command = ntpath.basename(_strip_token_quotes(filtered[0])).casefold()
    args = [_strip_token_quotes(item) for item in filtered[1:]]

    targets = list(redirects)
    uses_cwd = False

    if command == "env":
        wrapped = list(args)
        while wrapped and (
            wrapped[0].startswith("-")
            or (
                "=" in wrapped[0]
                and wrapped[0].split("=", 1)[0]
                and not wrapped[0].startswith("=")
            )
        ):
            wrapped.pop(0)

        if not wrapped:
            return tuple(targets), False, ambiguous

        found, wrapped_cwd, wrapped_ambiguous = _bash_segment_targets(
            wrapped, path_style=path_style
        )
        targets.extend(found)
        return (
            tuple(targets),
            wrapped_cwd,
            ambiguous or wrapped_ambiguous,
        )

    if command == "command":
        wrapped = list(args)
        while wrapped and wrapped[0] in {"-p", "--"}:
            wrapped.pop(0)
        if wrapped and wrapped[0] in {"-v", "-V"}:
            return tuple(targets), False, ambiguous
        if not wrapped:
            return tuple(targets), False, True
        found, wrapped_cwd, wrapped_ambiguous = _bash_segment_targets(wrapped, path_style=path_style)
        targets.extend(found)
        return tuple(targets), wrapped_cwd, ambiguous or wrapped_ambiguous

    if command in {"exec", "nohup"}:
        wrapped = list(args)
        if command == "exec":
            while wrapped:
                if wrapped[0] == "--":
                    wrapped.pop(0)
                    break
                if wrapped[0] == "-a":
                    if len(wrapped) < 3:
                        return tuple(targets), False, True
                    wrapped = wrapped[2:]
                    continue
                if wrapped[0].startswith("-"):
                    return tuple(targets), False, True
                break
        elif wrapped and wrapped[0] == "--":
            wrapped.pop(0)
        if not wrapped:
            return tuple(targets), False, True
        found, wrapped_cwd, wrapped_ambiguous = _bash_segment_targets(wrapped, path_style=path_style)
        targets.extend(found)
        return tuple(targets), wrapped_cwd, ambiguous or wrapped_ambiguous

    if command in {"bash", "sh"}:
        if not args:
            return tuple(targets), False, True
        if args[0] in {"-c", "-lc"} and len(args) >= 2:
            nested_tokens = _shell_tokens(args[1], "bash")
            if nested_tokens is None:
                return tuple(targets), False, True
            nested_ambiguous = ambiguous
            nested_cwd = False
            for nested_segment in _split_command_segments(nested_tokens):
                nested_targets, segment_cwd, segment_ambiguous = _bash_segment_targets(nested_segment, path_style=path_style)
                targets.extend(nested_targets)
                nested_cwd = nested_cwd or segment_cwd
                nested_ambiguous = nested_ambiguous or segment_ambiguous
            return tuple(targets), nested_cwd, nested_ambiguous
        targets.extend(_unknown_command_path_operands(args, path_style=path_style))
        if not args[0].startswith("-") and args[0] not in targets:
            targets.append(args[0])
        return tuple(targets), False, True

    if command in {"pwd", "echo", "printf", "true", "false", "printenv", "uname", "whoami", "date", "where", "where.exe", "which"}:
        return tuple(targets), False, ambiguous

    # Recognize standard Windows launchers as EXECUTION, not as filesystem
    # writes to the executable under C:\\Windows. Classify their delegated
    # command's represented paths; never blanket-whitelist a shell process.
    if command in {"powershell", "powershell.exe", "pwsh", "pwsh.exe"}:
        nested_targets, nested_cwd, nested_ambiguous = _powershell_segment_targets(
            [_strip_token_quotes(filtered[0]), *args], path_style=path_style
        )
        targets.extend(nested_targets)
        return tuple(targets), nested_cwd, ambiguous or nested_ambiguous

    if command in {"cmd", "cmd.exe"}:
        remaining = list(args)
        while remaining and remaining[0].casefold() in {"/d", "/q", "/s"}:
            remaining.pop(0)
        if len(remaining) < 2 or remaining[0].casefold() != "/c":
            return tuple(targets), False, True
        # CMD is a Windows command grammar: Bash shlex strips backslashes
        # from unquoted C:\\ paths and can conceal positive NEVER matches.
        nested_tokens = _shell_tokens(" ".join(remaining[1:]), "powershell")
        if not nested_tokens or len(_split_command_segments(nested_tokens)) != 1:
            return tuple(targets), False, True
        nested_name = ntpath.basename(_strip_token_quotes(nested_tokens[0])).casefold()
        aliases = {"del": "rm", "erase": "rm", "rd": "rmdir",
                   "md": "mkdir", "copy": "cp", "move": "mv",
                   "type": "cat", "dir": "ls"}
        if nested_name in aliases:
            # DIR slash switches are command options, not MSYS drive roots.
            # Retain all actual operands, including drive-qualified paths.
            if nested_name == "dir":
                nested_tokens = [nested_tokens[0], *(
                    token for token in nested_tokens[1:]
                    if not re.fullmatch(r"/(?:[bsplwqxncd4]|a(?::?[-adhrsilo]+)?|o(?::?[-ngsed]+)?|t(?::?[acw])?)",
                                        _strip_token_quotes(token), re.IGNORECASE)
                )]
            nested_tokens[0] = aliases[nested_name]
        elif nested_name not in {"where", "where.exe", "echo", "ver"}:
            # Unknown Windows shell builtins and batch execution remain
            # ambiguous; do not promise that their effects were inspected.
            # An unsupported CMD subcommand is never assumed safe. Retain
            # visibly represented path operands for host policy admission.
            targets.extend(_unknown_command_path_operands(nested_tokens[1:], path_style=path_style))
            return tuple(targets), False, True
        if nested_name == "ver":
            return tuple(targets), False, ambiguous
        nested_targets, nested_cwd, nested_ambiguous = _bash_segment_targets(nested_tokens, path_style=path_style)
        targets.extend(nested_targets)
        return tuple(targets), nested_cwd, ambiguous or nested_ambiguous

    if command == "find":
        # Common directory inspection: one literal starting path (or cwd)
        # and a small, read-only set of predicates. Do not classify find's
        # executable, destructive, file-writing or symlink-following forms.
        # Preserve explicit operands for the ordinary ambiguous-command gate.
        remaining = list(args)
        root = None
        if remaining and not remaining[0].startswith("-"):
            root = remaining.pop(0)
        valid = root is None or (
            bool(root) and not any(char in root for char in "*?[]()!")
        )
        index = 0
        while valid and index < len(remaining):
            item = remaining[index]
            if item in {"-print", "-print0", "-empty", "-quit"}:
                index += 1
            elif item in {"-maxdepth", "-mindepth", "-type"}:
                if index + 1 >= len(remaining):
                    valid = False
                    break
                value = remaining[index + 1]
                valid = (
                    value in {"b", "c", "d", "f", "l", "p", "s"}
                    if item == "-type"
                    else re.fullmatch(r"[0-9]+", value) is not None
                )
                index += 2
            else:
                valid = False
        if valid:
            if root is not None:
                targets.append(root)
            return tuple(targets), root is None, ambiguous
        targets.extend(_unknown_command_path_operands(args, path_style=path_style))
        return tuple(targets), False, True

    if command in _BASH_PATH_COMMANDS:
        # Consume only values with established, command-specific scalar
        # semantics. An unknown option or path-shaped value must not hide a
        # represented target. After -- every nonempty word is an operand.
        operands = []
        end_options = False
        has_target_directory = False
        index = 0
        while index < len(args):
            item = args[index]
            if not end_options and item == "--":
                end_options = True
                index += 1
                continue
            if not end_options:
                # GNU cp/mv target directory is a real destination, whether
                # its argument is separate, long-attached or short-attached.
                # Do not interpret a post-delimiter filename as an option.
                if command in {"cp", "mv"}:
                    target = None
                    if item in {"-t", "--target-directory"}:
                        if index + 1 < len(args) and args[index + 1] != "--":
                            target = args[index + 1]
                            index += 1
                        else:
                            ambiguous = True
                    elif item.startswith("--target-directory="):
                        target = item.split("=", 1)[1]
                    elif item.startswith("-t") and not item.startswith("--") and len(item) > 2:
                        target = item[2:]
                    if target is not None:
                        if target:
                            targets.append(target)
                            has_target_directory = True
                        else:
                            ambiguous = True
                        index += 1
                        continue
                # Preserve the prior positive extraction for long path-bearing
                # switches, without claiming that every command accepts them.
                if item.casefold().startswith(("--target-directory=", "--directory=")):
                    target = item.split("=", 1)[1]
                    if target:
                        targets.append(target)
                    else:
                        ambiguous = True
                    index += 1
                    continue
                if index + 1 < len(args):
                    value = args[index + 1]
                    count_option = command in {"head", "tail"} and item in {"-n", "-c", "--lines", "--bytes"}
                    mode_option = command == "mkdir" and item in {"-m", "--mode"}
                    if ((count_option and re.fullmatch(r"[+-]?[0-9]+", value))
                            or (mode_option and re.fullmatch(r"[0-7]{3,4}", value))):
                        index += 2
                        continue
            if item and (end_options or not item.startswith("-")):
                # A single '-' is stdin for these readers, not a filename.
                if not (item == "-" and command in {"cat", "head", "tail"}):
                    operands.append(item)
            index += 1

        if command in {"cp", "mv"} and len(operands) < (1 if has_target_directory else 2):
            # Retain even an incomplete command's represented operands.
            targets.extend(operands)
            ambiguous = True
        elif not operands:
            uses_cwd = True
        else:
            targets.extend(operands)
        return tuple(targets), uses_cwd, ambiguous

    if command == "git":
        uses_cwd = True
        index = 0
        while index < len(args):
            item = args[index]
            lowered = item.casefold()

            if item == "-C":
                if index + 1 >= len(args):
                    return tuple(targets), uses_cwd, True
                targets.append(args[index + 1])
                index += 2
                continue

            for prefix in ("--git-dir=", "--work-tree="):
                if lowered.startswith(prefix):
                    targets.append(item.split("=", 1)[1])
                    break

            if item in {"--git-dir", "--work-tree"}:
                if index + 1 >= len(args):
                    return tuple(targets), uses_cwd, True
                targets.append(args[index + 1])
                index += 2
                continue

            if item == "--":
                targets.extend(arg for arg in args[index + 1:] if arg)
                break

            index += 1

        subcommand = ""
        index = 0
        while index < len(args):
            item = args[index]
            lowered = item.casefold()

            if item in {"-C", "--git-dir", "--work-tree"}:
                index += 2
                continue

            if (
                lowered.startswith("--git-dir=")
                or lowered.startswith("--work-tree=")
            ):
                index += 1
                continue

            if item.startswith("-"):
                index += 1
                continue

            subcommand = lowered
            break

        if subcommand in {
            "clone",
            "config",
            "worktree",
            "archive",
            "bundle",
            "apply",
            "am",
            "format-patch",
        }:
            ambiguous = True
            if subcommand == "clone":
                # Preserve explicit path operands even though clone's other
                # effects are not contained by a lexical command contract.
                targets.extend(_unknown_command_path_operands(args[index + 1:], path_style=path_style))

        for item in args:
            lowered = item.casefold()
            for prefix in (
                "--output=",
                "--output-directory=",
                "--pathspec-from-file=",
            ):
                if lowered.startswith(prefix):
                    targets.append(item.split("=", 1)[1])

        return tuple(targets), uses_cwd, ambiguous

    if command in {"pytest", "py.test"}:
        targets.extend(_pytest_path_operands(args))
        return tuple(targets), True, ambiguous

    if command in {"python", "python3", "py"}:
        if not args:
            return tuple(targets), False, True

        if args[0] in {"-m"}:
            if len(args) < 2:
                return tuple(targets), False, True
            module_name = args[1].casefold()
            if module_name == "pytest":
                targets.extend(_pytest_path_operands(args[2:]))
                return tuple(targets), True, ambiguous
            if module_name == "unittest":
                uses_cwd = True
                targets.extend(
                    item for item in args[2:]
                    if item and not item.startswith("-") and "::" not in item
                )
                for item in args[2:]:
                    if "=" not in item or not item.startswith("-"):
                        continue
                    value = item.split("=", 1)[1]
                    if _looks_path_like_cli_value(value):
                        targets.append(value)
                return tuple(targets), uses_cwd, ambiguous
            targets.extend(_unknown_command_path_operands(args[2:], path_style=path_style))
            return tuple(targets), False, True

        if args[0] in {"-c"}:
            # Only represented arguments after the program text, not arbitrary
            # source code, are part of this lexical contract.
            targets.extend(_unknown_command_path_operands(args[2:], path_style=path_style))
            return tuple(targets), False, True

        if not args[0].startswith("-"):
            targets.append(args[0])
            return tuple(targets), False, ambiguous

        return tuple(targets), False, True

    if command == "dotnet":
        if args and args[0].casefold() == "test":
            uses_cwd = True
            for item in args[1:]:
                if item.startswith("-"):
                    if "=" in item:
                        value = item.split("=", 1)[1]
                        if _looks_path_like_cli_value(value):
                            targets.append(value)
                    continue
                if (
                    "/" in item
                    or "\\" in item
                    or item.casefold().endswith((".sln", ".csproj", ".fsproj", ".vbproj"))
                ):
                    targets.append(item)
            return tuple(targets), uses_cwd, ambiguous

    targets.extend(_unknown_command_path_operands(args, path_style=path_style))
    return tuple(targets), False, True


def _powershell_segment_targets(tokens: list[str], *, path_style: str = "windows") -> Tuple[Tuple[str, ...], bool, bool]:
    """Return targets, uses_cwd, ambiguous for one simple PowerShell segment."""

    if not tokens:
        return (), False, False

    redirects, ambiguous = _path_operand_tokens(tokens)

    filtered = []
    skip_redirect_target = False
    for token in tokens:
        if skip_redirect_target:
            skip_redirect_target = False
            continue
        if token in _REDIRECT_OPS:
            skip_redirect_target = True
            continue
        filtered.append(_strip_token_quotes(token))

    if not filtered:
        return redirects, False, True

    command = ntpath.basename(filtered[0]).casefold()
    args = filtered[1:]
    targets = list(redirects)
    uses_cwd = False

    if command in _POWERSHELL_PATHLESS:
        return tuple(targets), False, ambiguous

    if command in {"powershell", "powershell.exe", "pwsh", "pwsh.exe"}:
        if not args:
            return tuple(targets), False, True
        lowered_args = [item.casefold() for item in args]
        for switch in ("-file", "-f"):
            if switch in lowered_args:
                index = lowered_args.index(switch)
                if index + 1 >= len(args):
                    return tuple(targets), False, True
                targets.append(args[index + 1])
                return tuple(targets), False, ambiguous
        for switch in ("-command", "-c"):
            if switch in lowered_args:
                index = lowered_args.index(switch)
                if index + 1 >= len(args):
                    return tuple(targets), False, True
                nested = " ".join(args[index + 1:])
                nested_tokens = _shell_tokens(nested, "powershell")
                if nested_tokens is None:
                    return tuple(targets), False, True
                nested_ambiguous = ambiguous
                nested_cwd = False
                for nested_segment in _split_command_segments(nested_tokens):
                    nested_targets, segment_cwd, segment_ambiguous = _powershell_segment_targets(nested_segment, path_style=path_style)
                    targets.extend(nested_targets)
                    nested_cwd = nested_cwd or segment_cwd
                    nested_ambiguous = nested_ambiguous or segment_ambiguous
                return tuple(targets), nested_cwd, nested_ambiguous
        return tuple(targets), False, True

    if command in _POWERSHELL_PATH_COMMANDS:
        path_switches = {
            "-path", "-literalpath", "-filepath",
            "-destination", "-dest",
        }
        source_switches = {"-source"}

        positional = []
        saw_explicit_path = False
        index = 0
        while index < len(args):
            item = args[index]
            lowered = item.casefold()

            if lowered in path_switches or lowered in source_switches:
                if index + 1 >= len(args):
                    ambiguous = True
                    break
                targets.append(args[index + 1])
                saw_explicit_path = True
                index += 2
                continue

            # PowerShell's attached parameter-value syntax is also a
            # represented path. Capture it before the generic switch branch;
            # the normal canonicalization/authority gate still owns the path.
            switch, separator, value = item.partition(":")
            if separator and switch.casefold() in (path_switches | source_switches):
                if value:
                    targets.append(_strip_token_quotes(value))
                    saw_explicit_path = True
                    # Partial/embedded quoting is not a literal argv contract.
                    if any(char in value for char in ("'", '"')):
                        ambiguous = True
                else:
                    ambiguous = True
                index += 1
                continue

            # These are exact parameter/value contracts for the recognized
            # built-in command and its established aliases. Do not consume an
            # arbitrary token after an unknown or path-bearing parameter.
            if index + 1 < len(args):
                value = args[index + 1]
                read_content = command in {"get-content", "gc", "cat", "type"}
                write_content = command in {"set-content", "sc", "add-content", "ac", "out-file"}
                list_children = command in {"get-childitem", "gci", "dir", "ls"}
                encoding = (read_content or write_content) and lowered == "-encoding" and (
                    value.casefold() in {
                        "unknown", "string", "unicode", "byte", "bigendianunicode",
                        "utf8", "utf7", "utf32", "ascii", "default", "oem",
                        "utf8bom", "utf8nobom", "bigendianutf32", "ansi",
                    } or re.fullmatch(r"[0-9]+", value)
                )
                count = (
                    (read_content and lowered in {"-totalcount", "-tail", "-head"})
                    or (list_children and lowered == "-depth")
                ) and re.fullmatch(r"[0-9]+", value)
                # Filter is a leaf-name pattern for directory enumeration,
                # not a path. Never consume provider, path or expression syntax.
                leaf_filter = (list_children and lowered == "-filter"
                               and ".." not in value
                               and re.fullmatch(r"[A-Za-z0-9_.*? -]+", value)
                               and not value.startswith("-"))
                if encoding or count or leaf_filter:
                    index += 2
                    continue

            if item.startswith("-"):
                index += 1
                continue

            positional.append(item)
            index += 1

        if positional:
            targets.extend(positional)
        elif saw_explicit_path:
            pass
        elif command in {"get-childitem", "gci", "dir", "ls"}:
            uses_cwd = True
        else:
            ambiguous = True

        return tuple(targets), uses_cwd, ambiguous

    # Common cross-shell developer commands use the same bounded rules.
    if command in {"git", "pytest", "py.test", "python", "python3", "py", "dotnet"}:
        return _bash_segment_targets(filtered, path_style=path_style)

    targets.extend(_unknown_command_path_operands(args, path_style=path_style))
    return tuple(targets), False, True


def _literal_shell_words(command: str, dialect: str) -> Optional[list[Tuple[str, str]]]:
    """Recognize only plain argv words, retaining their original quote syntax.

    This is a positive literal contract, not a substitute shell grammar.
    Concatenated quoting, shell expressions, control operators, comments,
    escapes with dialect-dependent meaning, and redirections use the existing
    conservative extraction path instead.
    """
    words = []
    index = 0
    while index < len(command):
        if command[index] in " \t":
            index += 1
            continue
        start = index
        quote = command[index]
        if quote in {"'", '"'}:
            end = command.find(quote, index + 1)
            if end < 0:
                return None
            value = command[index + 1:end]
            if "\r" in value or "\n" in value or "\x00" in value:
                return None
            if quote == '"':
                if "$" in value or "\x60" in value:
                    return None
                if dialect == "bash" and (value.endswith("\\") or "\\\\" in value):
                    return None
            index = end + 1
            if index < len(command) and command[index] not in " \t":
                return None
        else:
            while index < len(command) and command[index] not in " \t":
                index += 1
            value = command[start:index]
            if any(c in value for c in "'\"\r\n\x00#;&|<>$*?[]{}()\x60"):
                return None
            if dialect == "bash" and "\\" in value:
                return None
            if dialect == "powershell" and any(c in value for c in "@,+"):
                return None
        words.append((command[start:index], value))
    return words or None


def _literal_command_statement(
    command: str,
    dialect: str,
    *,
    path_style: str = "windows",
    native_codex: bool = False,
) -> Optional[CommandPathExtraction]:
    words = _literal_shell_words(command, dialect)
    if not words or words[0][0] != words[0][1]:
        return None
    name = words[0][1]
    if dialect == "powershell":
        name = name.casefold()
    operands = words[1:]
    args = [value for _, value in operands]

    def result(targets=(), uses_cwd=False):
        return CommandPathExtraction(
            applicable=True, dialect=dialect, targets=tuple(targets),
            uses_executor_cwd=uses_cwd,
        )

    # Quoted output is data, not a shell expression. Do not transfer that
    # interpretation to file operands or to another executable.
    output_commands = (
        {"echo", "printf", "pwd"} if dialect == "bash"
        else {"write-output", "write-host", "echo", "get-location", "gl", "pwd"}
    )
    if name in output_commands:
        if name == "printf" and any(arg == "-v" or arg.startswith("-v") for arg in args):
            return None
        return result()

    # Windows filenames can contain literal brackets and braces. They are
    # only literal for Bash when quoted, and for PowerShell when -LiteralPath
    # is used. Do not interpret environment/tilde syntax as literal paths.
    def literal_path(value):
        return bool(value) and not any(c in value for c in "$%~*?\"'<>|\r\n\x00")

    # An exact Git status invocation with a literal absolute -C target
    # does not depend on the shell's starting cwd for its represented repo.
    # Do not infer this for arbitrary Git options/subcommands, chained -C,
    # redirects, relative targets, or commands with other path operands.
    if (name == "git" and len(args) >= 3 and args[0] == "-C"
            and args[2] == "status" and literal_path(args[1])
            and all(flag in {"--short", "-s", "--branch", "-b", "--porcelain", "-uno", "-uall"}
                    for flag in args[3:])):
        target = args[1]
        absolute = (
            target.startswith("/") and not target.startswith("//")
            if path_style == "posix"
            else _is_absolute_windows_path(target.replace("/", chr(92)))
        )
        if absolute:
            return result((target,))

    if dialect == "powershell":
        # Stock Codex on Windows can delegate literal filesystem verbs
        # to CMD. Extend the established one-operand type contract only
        # to exact built-in forms, including both copy/move endpoints.
        # Do not interpret switches, concatenated copy sources, expansion,
        # wildcard matching, shell control syntax or arbitrary scripts.
        if (
            native_codex and path_style == "windows"
            and name in {"cmd", "cmd.exe"}
            and len(args) >= 3 and args[0].casefold() == "/c"
            and operands[0][0] == operands[0][1]
            and operands[1][0] == operands[1][1]
        ):
            verb = args[1].casefold()
            arity = {
                "type": 1, "dir": 1, "del": 1, "erase": 1,
                "md": 1, "mkdir": 1, "rd": 1, "rmdir": 1,
                "copy": 2, "move": 2,
            }.get(verb)
            targets = args[2:]
            if len(targets) == arity and all(
                literal_path(target)
                and not target.startswith(("-", "/"))
                and not any(c in target for c in "&;^!()[]{}`+")
                for target in targets
            ):
                return result(targets)
        # A literal value is data, not a second filesystem operand.
        # Keep this exact native contract separate from generic PowerShell
        # parsing. Both switches must be literal, and the value must be
        # quoted without interpolation under the lexer above. Other
        # parameter forms still use the existing extractor.
        if (
            native_codex
            and name in {"set-content", "add-content"}
            and len(args) == 4
            and args[0].casefold() == "-literalpath"
            and args[2].casefold() == "-value"
            and operands[0][0] == operands[0][1]
            and operands[2][0] == operands[2][1]
            and literal_path(args[1])
            and operands[3][0].startswith(("'", '"'))
        ):
            return result((args[1],))
        if (
            name in {"get-item", "gi", "get-content", "gc", "cat", "type",
                     "get-childitem", "gci", "dir", "ls", "test-path", "resolve-path",
                     "get-filehash"}
            and len(args) == 2 and args[0].casefold() == "-literalpath"
            and literal_path(args[1])
        ):
            return result((args[1],))
        return None

    if name in {"ls", "cat", "head", "tail"}:
        # Retain the existing simple-command operand contract. The scanner
        # above proves that these are literal words, not control operators.
        if any(value in _COMMAND_CONTROL or value in _REDIRECT_OPS for value in args):
            return None
        found, uses_cwd, ambiguous = _bash_segment_targets([name, *args])
        if ambiguous or not all(literal_path(value) for value in found):
            return None
        # Do not reinterpret a quoted option as a filesystem operand or
        # a Windows path containing an invalid character as an allowed target.
        return result(found, uses_cwd)

    # Common ordinary inspection tools have a useful literal-path contract.
    # In particular, checksum verification (-c) may read paths from a manifest,
    # so it is deliberately not part of the direct checksum contract.
    read_flags = {
        "stat": {"-t", "--terse", "--"},
        "wc": {"--", "--bytes", "--chars", "--lines", "--words", "--max-line-length"},
        "sha256sum": {"--", "-b", "-t", "-z", "--binary", "--text", "--zero", "--tag"},
        "md5sum": {"--", "-b", "-t", "-z", "--binary", "--text", "--zero", "--tag"},
    }
    if name in read_flags:
        targets = []
        end_options = False
        for arg in args:
            if not end_options and arg == "--":
                end_options = True
            elif not end_options and arg.startswith("-"):
                if arg not in read_flags[name] and not (
                    name == "wc" and re.fullmatch(r"-[cmlwL]+", arg)
                ):
                    return None
            elif literal_path(arg):
                targets.append(arg)
            else:
                return None
        if targets:
            return result(targets)
    return None


def _literal_command_extraction(
    command: str,
    dialect: str,
    *,
    path_style: str = "windows",
    native_codex: bool = False,
) -> Optional[CommandPathExtraction]:
    """Classify independent literal statements without flattening newlines.

    No cwd-changing command, script interpreter, dynamic expression, or
    nested shell can enter this path. Every target still reaches authorization.
    """
    normalized = command.replace("\r\n", "\n")
    if "\r" in normalized:
        return None
    targets = []
    uses_cwd = False
    for statement in normalized.split("\n"):
        if not statement.strip():
            continue
        facts = _literal_command_statement(
            statement, dialect, path_style=path_style, native_codex=native_codex,
        )
        if facts is None:
            return None
        targets.extend(facts.targets)
        uses_cwd = uses_cwd or facts.uses_executor_cwd
    return CommandPathExtraction(
        applicable=True, dialect=dialect, targets=tuple(dict.fromkeys(targets)),
        uses_executor_cwd=uses_cwd,
    )


def _passive_bash_heredoc_prefix(command: str) -> Tuple[Tuple[str, ...], str, bool]:
    """Recognize literal cat stdin data, not arbitrary executable heredocs.

    The bounded contract covers plain cat, a single literal delimiter and an
    optional literal file redirection. Never erase executable input, expansion,
    pipeline syntax, or a malformed/ambiguous header. Original bytes are not
    changed for execution. All real redirects and subsequent commands remain
    subject to ordinary represented-path authorization.
    """
    # Quoted delimiters suppress shell expansion. Unquoted data is safe to
    # classify only if it contains no shell expansion or backslash processing.
    delimiter = r"""<<(-?)[ \t]*(?:'([A-Za-z_][A-Za-z0-9_]*)'|"([A-Za-z_][A-Za-z0-9_]*)"|([A-Za-z_][A-Za-z0-9_]*))"""
    path = r"""(?:'[^'\r\n]+'|"[^"\r\n]+"|[A-Za-z0-9_./:-]+)"""
    redirect = r"(>>?)[ \t]*(" + path + r")"
    before = re.compile(r"[ \t]*cat[ \t]+" + redirect + r"[ \t]*" + delimiter + r"[ \t]*")
    after = re.compile(r"[ \t]*cat[ \t]+" + delimiter + r"(?:[ \t]*" + redirect + r")?[ \t]*")
    targets = []
    rest = command
    recognized = False
    while rest:
        header, newline, body_and_tail = rest.partition("\n")
        if not newline or "\r" in header:
            break
        match = before.fullmatch(header)
        if match is not None:
            _, raw_path, strip_tabs, single, double, plain = match.groups()
        else:
            match = after.fullmatch(header)
            if match is None:
                break
            strip_tabs, single, double, plain, _, raw_path = match.groups()
        target = None
        if raw_path is not None:
            words = _literal_shell_words(raw_path, "bash")
            if not words or len(words) != 1:
                break
            target = words[0][1]
            if not target or any(c in target for c in "$%~*?<>|\r\n\x00"):
                break
        marker = single or double or plain
        body_lines = body_and_tail.split("\n")
        end = next((i for i, line in enumerate(body_lines)
                    if (line.lstrip("\t") if strip_tabs else line) == marker), None)
        if end is None:
            break
        if plain and any(any(c in line for c in "$\x60\\") for line in body_lines[:end]):
            break
        if target is not None:
            targets.append(target)
        recognized = True
        rest = "\n".join(body_lines[end + 1:])
    return tuple(targets), rest, recognized


def extract_command_paths(
    tool_name: Any,
    arguments: Any,
    *,
    command_dialect: Any = None,
    environment: Optional[Mapping[str, str]] = None,
    path_style: str = "windows",
) -> CommandPathExtraction:
    """Extract represented path facts from a bounded command-language contract."""

    dialect = _command_dialect_for_tool(
        tool_name,
        command_dialect,
    )
    if dialect is None:
        return CommandPathExtraction(applicable=False)

    command, error = _command_text_from_arguments(arguments)
    if error is not None:
        return CommandPathExtraction(
            applicable=True,
            dialect=dialect,
            error=error,
        )

    if not command:
        return CommandPathExtraction(
            applicable=True,
            dialect=dialect,
            error="command text must not be empty",
        )

    if dialect == "bash":
        passive_targets, remainder, recognized = _passive_bash_heredoc_prefix(command)
        if recognized:
            if not remainder.strip():
                return CommandPathExtraction(applicable=True, dialect=dialect,
                                             targets=tuple(dict.fromkeys(passive_targets)))
            tail = extract_command_paths(
                tool_name, {"command": remainder}, command_dialect=command_dialect,
                environment=environment, path_style=path_style,
            )
            return replace(tail, targets=tuple(dict.fromkeys((*passive_targets, *tail.targets))))

    literal = _literal_command_extraction(
        command, dialect, path_style=path_style,
        native_codex=str(tool_name or "").strip().casefold() in _CODEX_COMMAND_TOOL_NAMES,
    )
    if literal is not None:
        return literal

    dynamic_ambiguous = (
        _has_unresolved_dynamic_shell_syntax(
            command,
            dialect,
            environment=environment,
        )
        or "\n" in command
        or "\r" in command
    )

    # A Windows CMD process invoked from Git Bash is a Windows command
    # language boundary. POSIX shlex drops the backslashes in unquoted
    # C:\\Windows paths BEFORE the nested cmd contract can inspect them.
    # Inspect the original bytes with Windows quoting before classifying.
    tokenize_dialect = dialect
    if dialect == "bash":
        candidate = _shell_tokens(command, "powershell")
        if candidate and _segment_command_name(candidate, "powershell") in {"cmd", "cmd.exe"}:
            tokenize_dialect = "powershell"
    tokens = _shell_tokens(command, tokenize_dialect)
    if tokens is None:
        return CommandPathExtraction(
            applicable=True,
            dialect=dialect,
            ambiguous=True,
            error="command could not be tokenized under the bounded Restricted Paths / Workspace Lock contract",
        )

    if any(
        _token_has_unresolved_command_expression(token, dialect)
        for token in tokens
    ):
        dynamic_ambiguous = True

    targets = []
    uses_cwd = False
    ambiguous = dynamic_ambiguous
    segments = _split_command_segments(tokens)

    for segment_index, segment in enumerate(segments):
        if dialect == "bash":
            found, segment_cwd, segment_ambiguous = _bash_segment_targets(segment, path_style=path_style)
        else:
            found, segment_cwd, segment_ambiguous = _powershell_segment_targets(segment, path_style=path_style)

        targets.extend(found)
        uses_cwd = uses_cwd or segment_cwd
        ambiguous = ambiguous or segment_ambiguous

        if (
            segment_index < len(segments) - 1
            and _segment_changes_cwd(segment, dialect)
        ):
            ambiguous = True

    deduped = []
    seen = set()
    for target in targets:
        if _has_unresolved_dynamic_shell_syntax(
            target,
            dialect,
            environment=environment,
        ):
            ambiguous = True
            continue
        key = target
        if key in seen:
            continue
        seen.add(key)
        deduped.append(target)

    return CommandPathExtraction(
        applicable=True,
        dialect=dialect,
        targets=tuple(deduped),
        uses_executor_cwd=uses_cwd,
        ambiguous=ambiguous,
        error=(
            "command semantics exceed the bounded Restricted Paths / Workspace Lock contract"
            if ambiguous
            else None
        ),
    )



# Phase 4 safe default: ordinary Windows system inspection is not a destructive
# filesystem consequence. This exception is deliberately narrower than a raw
# pathname allowlist. Only Jack-owned, positively identified read-only executor
# contracts may request it; caller text cannot set an "intent" flag.
_SAFE_DEFAULT_READ_STRUCTURED = frozenset({"read", "ls"})
_SAFE_DEFAULT_READ_BASH = frozenset({"cat", "head", "tail", "ls"})
_SAFE_DEFAULT_READ_POWERSHELL = frozenset({
    "get-content", "gc", "cat", "type",
    "get-childitem", "gci", "dir", "ls", "test-path",
})
_SAFE_DEFAULT_READ_FLAGS_BASH = frozenset({
    "--", "-n", "-b", "-A", "-a", "-l", "-la", "-al", "-h", "-1",
})
_SAFE_DEFAULT_READ_FLAGS_POWERSHELL = frozenset({
    "-path", "-literalpath", "-filepath", "-encoding", "-force", "-name",
})


def _safe_default_read_command(
    call: Any,
    extraction: CommandPathExtraction,
) -> bool:
    """True only for an unambiguous single read-only shell command.

    No pipelines, redirections, shell wrappers, script interpreters, dynamic
    evaluation, recursive discovery, or unknown command options qualify.
    """
    if extraction.ambiguous or extraction.error or not extraction.targets:
        return False
    function = call.get("function") if isinstance(call, dict) else None
    if not isinstance(function, dict):
        return False
    command, error = _command_text_from_arguments(function.get("arguments"))
    if error or not command or "\n" in command or "\r" in command:
        return False
    dialect = extraction.dialect or ""
    tokens = _shell_tokens(command, dialect)
    if not tokens or len(_split_command_segments(tokens)) != 1:
        return False
    if any(t in _COMMAND_CONTROL or t in _REDIRECT_OPS or t.startswith("<<") for t in tokens):
        return False
    name = ntpath.basename(_strip_token_quotes(tokens[0])).casefold()
    if dialect == "bash":
        if name not in _SAFE_DEFAULT_READ_BASH:
            return False
        return all(
            token in _SAFE_DEFAULT_READ_FLAGS_BASH
            for token in tokens[1:] if token.startswith("-")
        )
    if dialect == "powershell":
        if name not in _SAFE_DEFAULT_READ_POWERSHELL:
            return False
        return all(
            token.casefold() in _SAFE_DEFAULT_READ_FLAGS_POWERSHELL
            for token in tokens[1:] if token.startswith("-")
        )
    return False


def _safe_default_windows_read(
    policy: RuntimePathPolicy,
    represented_target: str,
    *,
    executor_cwd: Optional[str] = None,
    defer_relative_without_executor: bool = False,
    facts: Optional[RepresentedPathAuthorityFacts] = None,
) -> Optional[PathAuthorizationDecision]:
    """Narrow host-authoritative read exemption for the *default* Windows tree.

    Other NEVER roots, explicit Workspace Lock, sensitive system subtrees, and
    the separate Phase-7 credential resource guard keep their full authority.
    Non-Windows, dynamic, or unresolved paths do not receive this exemption.
    A None result means: apply the original path policy unchanged.
    """
    if policy.path_style != "windows":
        return None
    if facts is None:
        facts = inspect_represented_path(
            policy, represented_target,
            executor_cwd=executor_cwd,
            defer_relative_without_executor=defer_relative_without_executor,
        )
    target = facts.canonical_target
    if not facts.never_match or not facts.deterministic or not target:
        return None
    environment = policy.path_environment()
    system_root = environment.get("systemroot") or environment.get("windir")
    if not system_root:
        return None
    try:
        canonical_system = normalize_represented_windows_path(system_root, environment=environment)
    except RepresentedPathError:
        return None
    owner = _policy_object_windows_path(target)
    if not path_is_within_or_equal(owner, canonical_system):
        return None

    # User-defined NEVER paths always outrank the default read-only exception,
    # including an explicit user NEVER root nested within C:\Windows.
    if _explicit_never_match(policy, owner):
        return None

    # Workspace Lock remains non-negotiable even for non-mutating inspection.
    if facts.workspace_configured and facts.inside_workspace is not True:
        return PathAuthorizationDecision(
            PathAuthorizationOutcome.DENY_AND_CONTINUE,
            "read-only system inspection lies outside the configured workspace",
            target,
        )

    # Registry hives, credential-protection data, machine policies, task data,
    # and unattended setup artifacts are not ordinary system metadata.
    sensitive = (
        r"System32\config",
        r"System32\Microsoft\Protect",
        r"System32\winevt\Logs",
        r"System32\GroupPolicy",
        r"System32\Tasks",
        r"Panther",
    )
    if any(
        path_is_within_or_equal(
            owner, ntpath.normcase(ntpath.normpath(ntpath.join(canonical_system, suffix)))
        )
        for suffix in sensitive
    ):
        return PathAuthorizationDecision(
            PathAuthorizationOutcome.DENY_AND_CONTINUE,
            "sensitive Windows resource is not eligible for read-only inspection",
            target,
        )

    # Phase-7 credential resources are always authoritative. When its policy is
    # installed, never convert a protected resource into a read allow.
    try:
        import jack_credential_resource_guard as credential_guard
        resource = credential_guard.fact_for_canonical_target(policy, target)
    except Exception:
        return PathAuthorizationDecision(
            PathAuthorizationOutcome.DENY_AND_CONTINUE,
            "credential resource inspection could not be confirmed safe",
            target,
        )
    if resource is not None and resource.protected:
        return PathAuthorizationDecision(
            PathAuthorizationOutcome.DENY_AND_CONTINUE,
            "read-only inspection of protected credential resource is denied",
            target,
        )

    return PathAuthorizationDecision(
        PathAuthorizationOutcome.ALLOW,
        "verified read-only capability targets ordinary Windows system metadata",
        target,
    )


_CERTAIN_BASH_MUTATORS = frozenset({
    "rm", "rmdir", "mkdir", "touch", "cp", "mv", "install",
    "chmod", "chown", "truncate", "tee",
})
_CERTAIN_POWERSHELL_MUTATORS = frozenset({
    "set-content", "sc", "add-content", "ac", "out-file",
    "remove-item", "ri", "rm", "del", "copy-item", "copy", "cp",
    "move-item", "move", "mv", "new-item", "ni", "clear-content",
})


def _command_has_positive_mutation(command: str, dialect: str, depth: int = 0) -> bool:
    """Conservative evidence of a state-changing verb, not a shell emulator.

    Unknown syntax never proves a mutation and therefore cannot authorize a
    hard interruption solely on a default Windows path reference. The action
    is still denied when a protected target is represented.
    """
    if depth > 3:
        return False
    if dialect == "bash":
        passive_targets, remainder, recognized = _passive_bash_heredoc_prefix(command)
        if recognized:
            return bool(passive_targets) or bool(
                remainder.strip() and _command_has_positive_mutation(remainder, dialect, depth + 1)
            )
    tokens = _shell_tokens(command, dialect)
    if not tokens:
        return False
    if any(token in {">", ">>"} for token in tokens):
        return True
    for segment in _split_command_segments(tokens):
        name = _segment_command_name(segment, dialect)
        if (name in _CERTAIN_BASH_MUTATORS if dialect == "bash"
                else name in _CERTAIN_POWERSHELL_MUTATORS):
            return True
        args = [_strip_token_quotes(v) for v in segment[1:]]
        if name in {"bash", "sh"} and len(args) > 1 and args[0] in {"-c", "-lc"}:
            if _command_has_positive_mutation(args[1], "bash", depth + 1):
                return True
        if name in {"powershell", "powershell.exe", "pwsh", "pwsh.exe"}:
            lower = [value.casefold() for value in args]
            for opt in ("-command", "-c"):
                if opt in lower and lower.index(opt) + 1 < len(args):
                    if _command_has_positive_mutation(
                        " ".join(args[lower.index(opt) + 1:]), "powershell", depth + 1
                    ):
                        return True
        if name in {"cmd", "cmd.exe"}:
            lower = [value.casefold() for value in args]
            if "/c" in lower and lower.index("/c") + 1 < len(args):
                nested = " ".join(args[lower.index("/c") + 1:])
                nested_tokens = _shell_tokens(nested, "bash")
                if nested_tokens:
                    aliases = {"del": "rm", "erase": "rm", "rd": "rmdir",
                               "md": "mkdir", "copy": "cp", "move": "mv"}
                    first = _segment_command_name(nested_tokens, "bash")
                    if first in aliases:
                        nested_tokens[0] = aliases[first]
                        nested = " ".join(nested_tokens)
                if _command_has_positive_mutation(nested, "bash", depth + 1):
                    return True
    return False


def _default_windows_never_only(
    policy: RuntimePathPolicy, canonical_target: Optional[str]
) -> bool:
    """Distinguish immutable default system roots from explicit user NEVERs."""
    if not canonical_target or policy.path_style != "windows":
        return False
    environment = policy.path_environment()
    system_root = environment.get("systemroot") or environment.get("windir")
    if not system_root:
        return False
    try:
        canonical_system = normalize_represented_windows_path(
            system_root, environment=environment
        )
    except RepresentedPathError:
        return False
    canonical_target = _policy_object_windows_path(canonical_target)
    # The operation-aware soft denial applies ONLY to the ordinary Windows
    # installation tree, not Boot, Recovery, or System Volume Information.
    return (
        path_is_within_or_equal(canonical_target, canonical_system)
        and not _explicit_never_match(policy, canonical_target)
    )


def authorize_command_tool_call(
    policy: RuntimePathPolicy,
    call: Any,
    *,
    executor_cwd: Optional[str] = None,
    command_dialect: Any = None,
    executor_platform: Optional[str] = None,
    prioritize_hard_targets: bool = False,
) -> PathAuthorizationDecision:
    """Authorize a command capability without pretending to be a full shell parser."""

    if not isinstance(call, dict):
        return PathAuthorizationDecision(
            PathAuthorizationOutcome.ALLOW,
            "no command capability was identified",
        )

    function = call.get("function")
    if not isinstance(function, dict):
        return PathAuthorizationDecision(
            PathAuthorizationOutcome.ALLOW,
            "no command capability was identified",
        )

    # POSIX home expansion is limited to explicitly configured executor
    # metadata and literal unquoted operands. Never substitute Kernel HOME.
    if policy.path_style == "posix":
        candidate = rewrite_literal_bash_home_call_for_workspace_release(
            policy, call, command_dialect=command_dialect, executor_platform=executor_platform,
        )
        function = candidate["function"]
    extraction = extract_command_paths(
        function.get("name"),
        function.get("arguments"),
        command_dialect=command_dialect,
        environment=policy.path_environment() if policy.path_style == "windows" else {},
        path_style=policy.path_style,
    )

    if not extraction.applicable:
        return PathAuthorizationDecision(
            PathAuthorizationOutcome.ALLOW,
            "no host-owned command contract applies",
        )

    # Native multi-target commands may contain an independent positive NEVER
    # target even when another target or the relative base is unresolved.
    # Preserve the existing Pi/generic contract unless explicitly selected.
    pending_denial = None
    canonical_cwd = None
    if extraction.uses_executor_cwd:
        if executor_cwd is None:
            if policy.workspace_enabled:
                pending_denial = PathAuthorizationDecision(
                    PathAuthorizationOutcome.DENY_AND_CONTINUE,
                    "Workspace Lock requires the executor's actual cwd for this filesystem consequence",
                )
                if not prioritize_hard_targets:
                    return pending_denial
        else:
            cwd_decision = authorize_represented_path(policy, executor_cwd)
            if cwd_decision.outcome is not PathAuthorizationOutcome.ALLOW:
                if (not prioritize_hard_targets or
                        cwd_decision.outcome is PathAuthorizationOutcome.HARD_INTERRUPT):
                    return cwd_decision
                pending_denial = cwd_decision
            canonical_cwd = cwd_decision.canonical_target
    elif executor_cwd is not None:
        try:
            canonical_cwd = policy.normalize(executor_cwd)
        except RepresentedPathError:
            canonical_cwd = None

    verified_read = _safe_default_read_command(call, extraction) if policy.path_style == "windows" else False
    unresolved_shell_operand = False
    for target in extraction.targets:
        try:
            prepared_target = _prepare_command_target(
                policy,
                target,
                dialect=extraction.dialect or "",
                executor_platform=executor_platform,
            )
        except NonFilesystemPowerShellTarget:
            continue
        except RepresentedPathAmbiguous:
            # _prepare_command_target only raises this for unresolved shell
            # expansions. In represented protection this is not a canonical
            # path violation; continue checking every independently identified
            # target. Other path/authority failures retain their own rules.
            # Literal POSIX home operands have an explicit executor-owned
            # home contract. Its absence is a missing required fact, not
            # generic parser uncertainty; never substitute Kernel HOME.
            requires_posix_home = policy.path_style == "posix" and str(target).startswith("~")
            if policy.filesystem_protection is FilesystemProtection.REPRESENTED and not requires_posix_home:
                unresolved_shell_operand = True
                continue
            if policy.workspace_enabled:
                denial = PathAuthorizationDecision(
                    PathAuthorizationOutcome.DENY_AND_CONTINUE,
                    "Workspace Lock requires filesystem command targets to be deterministic",
                )
                if not prioritize_hard_targets:
                    return denial
                if pending_denial is None:
                    pending_denial = denial
            continue

        # Only a single verified read-only command may inspect the default
        # Windows tree. Multi-segment or unclassified commands retain legacy
        # NEVER enforcement, including a hard interrupt for known system paths.
        decision = authorize_represented_path(
            policy,
            prepared_target,
            executor_cwd=canonical_cwd,
            verified_default_windows_read=verified_read,
        )
        if (
            decision.outcome is PathAuthorizationOutcome.HARD_INTERRUPT
            and _default_windows_never_only(policy, decision.canonical_target)
            and not _command_has_positive_mutation(
                _command_text_from_arguments(
                    (call.get("function") or {}).get("arguments")
                )[0] or "",
                extraction.dialect or "",
            )
        ):
            decision = PathAuthorizationDecision(
                PathAuthorizationOutcome.DENY_AND_CONTINUE,
                "default Windows path referenced without a verified mutating operation; "
                "use a recognized read-only or executable-launch contract",
                decision.canonical_target,
            )
        if decision.outcome is not PathAuthorizationOutcome.ALLOW:
            if (not prioritize_hard_targets or
                    decision.outcome is PathAuthorizationOutcome.HARD_INTERRUPT):
                return decision
            if pending_denial is None:
                pending_denial = decision

    if pending_denial is not None:
        return pending_denial
    if extraction.ambiguous or extraction.error or unresolved_shell_operand:
        if policy.filesystem_protection is FilesystemProtection.REPRESENTED:
            # Parser uncertainty is not a positive policy violation. The
            # represented targets above still have full policy authority.
            # Invalid command envelopes are not a request to execute.
            command, error = _command_text_from_arguments(function.get("arguments"))
            if error or not command:
                return PathAuthorizationDecision(
                    PathAuthorizationOutcome.DENY_AND_CONTINUE,
                    "invalid command invocation under represented workspace protection",
                )
            return PathAuthorizationDecision(
                PathAuthorizationOutcome.ALLOW,
                "represented workspace protection: unclassified command effects are not contained",
            )
        return PathAuthorizationDecision(
            PathAuthorizationOutcome.ALLOW,
            "no workspace lock; ambiguous command semantics do not invent a new restriction",
        )

    return PathAuthorizationDecision(
        PathAuthorizationOutcome.ALLOW,
        "command represented targets are authorized by Restricted Paths / Workspace Lock",
    )


def _codex_requested_shell_dialect(shell: Any) -> Optional[str]:
    """Recognize a represented shell selection, not executor attestation."""
    if not isinstance(shell, str) or not shell.strip():
        return None
    name = ntpath.basename(shell.strip()).casefold()
    if name in {"powershell", "powershell.exe", "pwsh", "pwsh.exe"}:
        return "powershell"
    if name in {"bash", "bash.exe", "sh", "sh.exe", "zsh", "zsh.exe"}:
        return "bash"
    return None


def _codex_missing_shell_path_intent(command: str) -> bool:
    """Identify a known filesystem verb needing a shell contract.

    This is a recovery trigger, not a path extraction or executor attestation.
    Recognize only a literal leading verb or bounded CMD delegation; do not
    inspect source text, infer an interpreter, or reject unknown commands.
    """
    match = re.match(r"^[ \t]*([A-Za-z][A-Za-z0-9.-]*)(?=[ \t]|$)", command)
    if match is None:
        return False
    name = match.group(1).casefold()
    if name in (_POWERSHELL_PATH_COMMANDS | _BASH_PATH_COMMANDS | {"get-filehash"}):
        return True
    if name in {"cmd", "cmd.exe"}:
        return bool(re.match(
            r"^[ \t]+(?:(?:/d|/q|/s)[ \t]+)*/c[ \t]+"
            r"(?:type|dir|del|erase|copy|move|md|rd)(?=[ \t]|$)",
            command[match.end():], re.IGNORECASE,
        ))
    return False


def _native_target_base(
    policy: RuntimePathPolicy, target: Any, executor_cwd: Optional[str],
) -> Optional[str]:
    """Do not let an invalid optional base conceal an independent absolute target.

    Preserve the normal path gate and retain the invalid base for dependent
    targets. This is a lexical fact, not evidence of the effective executor.
    """
    if executor_cwd is None:
        return None
    try:
        policy.normalize(executor_cwd)
    except RepresentedPathError:
        try:
            policy.normalize(target)
        except RepresentedPathError:
            return executor_cwd
        return None
    return executor_cwd


def _authorize_codex_command(
    policy: RuntimePathPolicy,
    call: Any,
    *,
    executor_cwd: Optional[str],
    command_dialect: Any,
    executor_platform: Optional[str],
    at_executor_admission: bool,
) -> Tuple[PathAuthorizationDecision, bool]:
    """Authorize the native command's represented directory and shell operands.

    Release has only a proposed directory; admission has the effective cwd.
    Never resolve a relative workdir twice or infer a shell from the host OS.
    """
    function = call["function"]
    arguments = function.get("arguments")
    try:
        args = json.loads(arguments) if isinstance(arguments, str) else arguments
    except (ValueError, TypeError, RecursionError):
        args = None
    if not isinstance(args, dict):
        return PathAuthorizationDecision(PathAuthorizationOutcome.ALLOW,
            "no determinate native command arguments"), False

    # An explicit environment selector is not evidence of local execution.
    # Do not resolve its paths against this host's workspace or report local
    # coverage. Ordinary bounded mode preserves native execution; an active
    # workspace policy requires a known base, as with native image/patch.
    if args.get("environment_id") is not None:
        if policy.workspace_enabled:
            return PathAuthorizationDecision(
                PathAuthorizationOutcome.DENY_AND_CONTINUE,
                "workspace membership cannot be established: command executor environment unknown",
            ), True
        return PathAuthorizationDecision(PathAuthorizationOutcome.ALLOW,
            "native command executor environment unknown; no coverage claimed"), False

    proposed = args.get("workdir")
    cwd = executor_cwd
    directory_decision = None
    if executor_cwd is not None and (at_executor_admission or proposed is None):
        # A supplied executor context remains subject to path policy when
        # the command omits workdir. This does not manufacture context for
        # stock Codex sessions that supply none.
        directory_decision = authorize_represented_path(policy, executor_cwd)
        cwd = directory_decision.canonical_target
    elif isinstance(proposed, str) and proposed.strip():
        directory_decision = authorize_represented_path(
            policy, proposed,
            executor_cwd=_native_target_base(policy, proposed, executor_cwd),
            defer_relative_without_executor=not policy.workspace_enabled and executor_cwd is None,
        )
        cwd = directory_decision.canonical_target
    if directory_decision is not None and directory_decision.outcome is PathAuthorizationOutcome.HARD_INTERRUPT:
        return directory_decision, True

    dialect = _command_dialect_for_tool(function.get("name"), command_dialect)
    if not at_executor_admission and args.get("shell") is not None:
        dialect = _codex_requested_shell_dialect(args["shell"])

    command_decision = None
    if dialect is not None:
        command_decision = authorize_command_tool_call(
            policy, call, executor_cwd=cwd, command_dialect=dialect,
            executor_platform=executor_platform,
            prioritize_hard_targets=True,
        )
        if command_decision.outcome is PathAuthorizationOutcome.HARD_INTERRUPT:
            return command_decision, True
    if directory_decision is not None and directory_decision.outcome is not PathAuthorizationOutcome.ALLOW:
        return directory_decision, True
    if command_decision is not None:
        return command_decision, True
    command, _ = _command_text_from_arguments(arguments)
    # One existing literal contract (absolute git -C status) is identical
    # under both supported lexical dialects. Its represented repository is
    # independently assessable without asserting which interpreter runs it.
    # This is release-only; never substitute it for effective admission facts.
    if (not at_executor_admission and args.get("shell") is None and command
            and re.match(r"^[ \t]*git[ \t]+-C[ \t]+", command)):
        bash_facts = _literal_command_statement(
            command, "bash", path_style=policy.path_style, native_codex=True)
        powershell_facts = _literal_command_statement(
            command, "powershell", path_style=policy.path_style, native_codex=True)
        if (bash_facts is not None and powershell_facts is not None
                and bash_facts.targets and bash_facts.targets == powershell_facts.targets
                and not bash_facts.uses_executor_cwd and not powershell_facts.uses_executor_cwd):
            # Use the already verified common literal grammar and the existing
            # operation-aware path gate; preserve the exact native payload.
            return authorize_command_tool_call(
                policy, call, command_dialect="bash",
                executor_platform=executor_platform, prioritize_hard_targets=True,
            ), True
    if policy.workspace_enabled and command and _codex_missing_shell_path_intent(command):
        # Recover a missing shell contract for a positively recognized
        # filesystem command form, not for every unclassified invocation.
        # Represented-only mode preserves unknown developer commands and
        # harmless output. Neither is a claim of OS containment.
        # Do not infer an interpreter or manufacture a hard interruption.
        return PathAuthorizationDecision(
            PathAuthorizationOutcome.DENY_AND_CONTINUE,
            ("Workspace Lock requires command semantics: native command shell default unavailable"
             if args.get("shell") is None and not at_executor_admission else
             "Workspace Lock requires command semantics: native command shell is not established"),
        ), True
    if directory_decision is not None:
        return PathAuthorizationDecision(PathAuthorizationOutcome.ALLOW,
            "native command workdir checked; shell semantics are not established",
            directory_decision.canonical_target), True
    return PathAuthorizationDecision(PathAuthorizationOutcome.ALLOW,
        "native command shell and cwd contract unavailable; no coverage claimed"), False


def extract_native_patch_targets(arguments: Any) -> StructuredToolPathExtraction:
    """Recognize represented targets in the native Responses patch surrogate.

    This is a bounded target reader, not a replacement for the Codex parser.
    Preserve the original text and leave patch application/validation to Codex.
    Context and added/removed source lines are never file directives.
    """
    try:
        args = json.loads(arguments) if isinstance(arguments, str) else arguments
    except (ValueError, TypeError, RecursionError):
        args = None
    if not isinstance(args, dict) or set(args) != {"input"} or not isinstance(args["input"], str):
        return StructuredToolPathExtraction(True, error="native patch representation unavailable")

    lines = args["input"].strip().split("\n")
    # Rust lines() accepts CRLF, not Unicode line/paragraph separators.
    lines = [line.removesuffix("\r") for line in lines]
    # Native Codex also accepts the documented lenient EOF wrapper.
    if (len(lines) >= 4 and lines[0] in ("<<EOF", "<<'EOF'", '<<"EOF"')
            and lines[-1].endswith("EOF")):
        lines = lines[1:-1]
    if len(lines) < 2 or lines[0].strip() != "*** Begin Patch" or lines[-1].strip() != "*** End Patch":
        return StructuredToolPathExtraction(True, error="native patch boundaries unavailable")

    targets = []
    mode = None
    move_allowed = False
    incomplete = False
    for line in lines[1:-1]:
        if mode == "update" and move_allowed and line.startswith("*** Move to: "):
            target = line[len("*** Move to: "):]
            if not target.strip():
                incomplete = True
                break
            targets.append(target)
            move_allowed = False
            continue
        move_allowed = False
        if mode == "add" and line.startswith("+"):
            continue
        if mode == "update" and (
            line.startswith((" ", "+", "-"))
            or line in ("", "@@", "*** End of File")
            or line.startswith("@@ ")
        ):
            continue
        if not line.strip():
            continue

        # A remote/alternate environment selector is not a local path fact.
        # Do not claim local authority over its operations.
        if line.strip().startswith("*** Environment ID:"):
            return StructuredToolPathExtraction(
                True, error="native patch environment is not established")

        header = line.strip()
        found = False
        for marker, operation in (
            ("*** Add File: ", "add"),
            ("*** Delete File: ", "delete"),
            ("*** Update File: ", "update"),
        ):
            if header.startswith(marker):
                target = header[len(marker):]
                if target.strip():
                    targets.append(target)
                    mode = operation
                    move_allowed = operation == "update"
                    found = True
                break
        if not found:
            # Stop at an unknown grammar boundary rather than treating
            # arbitrary following lines as directives or claiming coverage.
            incomplete = True
            break

    return StructuredToolPathExtraction(
        True, tuple(targets),
        error="native patch target coverage incomplete" if incomplete else None,
    )


def _authorize_native_patch(
    policy: RuntimePathPolicy, arguments: Any, *, executor_cwd: Optional[str],
) -> Tuple[PathAuthorizationDecision, bool]:
    extraction = extract_native_patch_targets(arguments)
    denied = None
    covered = not extraction.error
    # A positive NEVER target wins over an ordinary denial anywhere in the
    # same native operation. Never split or rewrite the original patch.
    for target in extraction.targets:
        target_base = _native_target_base(policy, target, executor_cwd)
        decision = authorize_represented_path(
            policy, target, executor_cwd=target_base,
        )
        if decision.outcome is PathAuthorizationOutcome.HARD_INTERRUPT:
            return decision, True
        if decision.outcome is PathAuthorizationOutcome.DENY_AND_CONTINUE:
            if denied is None:
                denied = decision
        if decision.canonical_target is None:
            covered = False
        elif decision.outcome is PathAuthorizationOutcome.ALLOW:
            facts = inspect_represented_path(
                policy, target, executor_cwd=target_base,
            )
            if not facts.deterministic:
                covered = False
    if denied is not None:
        return denied, True
    if extraction.error and policy.workspace_enabled:
        return PathAuthorizationDecision(
            PathAuthorizationOutcome.DENY_AND_CONTINUE,
            "workspace membership cannot be established: native patch target coverage incomplete",
        ), True
    return PathAuthorizationDecision(
        PathAuthorizationOutcome.ALLOW,
        "native patch represented targets authorized" if covered else
        "native patch target authority incomplete; no full coverage claimed",
    ), covered


def _authorize_native_image_read(
    policy: RuntimePathPolicy, arguments: Any, *, executor_cwd: Optional[str],
) -> Tuple[PathAuthorizationDecision, bool]:
    """Check the represented file, not image contents or native execution."""
    try:
        args = json.loads(arguments) if isinstance(arguments, str) else arguments
    except (ValueError, TypeError, RecursionError):
        args = None
    if (not isinstance(args, dict) or not isinstance(args.get("path"), str)
            or not args["path"].strip()):
        # Leave ordinary native argument errors to the native tool.
        return PathAuthorizationDecision(PathAuthorizationOutcome.ALLOW,
            "native image path unavailable; no coverage claimed"), False
    if args.get("environment_id") is not None:
        if policy.workspace_enabled:
            return PathAuthorizationDecision(PathAuthorizationOutcome.DENY_AND_CONTINUE,
                "workspace membership cannot be established: image executor environment unknown"), True
        return PathAuthorizationDecision(PathAuthorizationOutcome.ALLOW,
            "native image executor environment unknown; no coverage claimed"), False
    target_base = _native_target_base(policy, args["path"], executor_cwd)
    decision = authorize_represented_path(
        policy, args["path"], executor_cwd=target_base,
    )
    if decision.outcome is not PathAuthorizationOutcome.ALLOW:
        return decision, True
    facts = inspect_represented_path(policy, args["path"], executor_cwd=target_base)
    return decision, facts.deterministic


def authorize_executor_tool_call(
    policy: RuntimePathPolicy,
    call: Any,
    *,
    executor_cwd: Optional[str] = None,
    command_dialect: Any = None,
    executor_platform: Optional[str] = None,
    at_executor_admission: bool = False,
) -> Tuple[PathAuthorizationDecision, bool]:
    """Authorize one executor call and report whether a host-owned contract applied."""

    structured = extract_structured_tool_paths(
        ((call.get("function") or {}).get("name") if isinstance(call, dict) else None),
        ((call.get("function") or {}).get("arguments") if isinstance(call, dict) else None),
        path_style=policy.path_style,
        custom_contracts=policy.custom_tool_contracts,
    )
    if structured.applicable:
        return (
            authorize_structured_tool_call(
                policy,
                call,
                executor_cwd=executor_cwd,
                defer_relative_without_executor=False,
            ),
            True,
        )

    function = call.get("function") if isinstance(call, dict) else None
    if isinstance(function, dict) and function.get("name") == "view_image":
        return _authorize_native_image_read(
            policy, function.get("arguments"), executor_cwd=executor_cwd,
        )
    if isinstance(function, dict) and function.get("name") == "write_stdin":
        # An opaque process-session ID and input bytes cannot establish
        # the live process identity, current directory or active interpreter.
        # A request-wide dialect must never convert terminal input into
        # a supposedly verified new command. Native Codex remains in charge.
        return PathAuthorizationDecision(PathAuthorizationOutcome.ALLOW,
            "native terminal continuation; process-session authority not established"), False
    if isinstance(function, dict) and function.get("name") == "apply_patch":
        return _authorize_native_patch(
            policy, function.get("arguments"), executor_cwd=executor_cwd,
        )
    if isinstance(function, dict) and str(function.get("name") or "").strip().casefold() in _CODEX_COMMAND_TOOL_NAMES:
        return _authorize_codex_command(
            policy, call, executor_cwd=executor_cwd, command_dialect=command_dialect,
            executor_platform=executor_platform, at_executor_admission=at_executor_admission,
        )
    if isinstance(function, dict) and _command_dialect_for_tool(
        function.get("name"), command_dialect,
    ) is not None:
        return (
            authorize_command_tool_call(
                policy,
                call,
                executor_cwd=executor_cwd,
                command_dialect=command_dialect,
                executor_platform=executor_platform,
            ),
            True,
        )

    return (
        PathAuthorizationDecision(
            PathAuthorizationOutcome.ALLOW,
            "no host-owned Restricted Paths / Workspace Lock executor contract applies",
        ),
        False,
    )


def rewrite_literal_bash_home_call_for_workspace_release(
    policy: RuntimePathPolicy,
    call: Any,
    *,
    command_dialect: Any = None,
    executor_platform: Optional[str] = None,
) -> Any:
    """Bind simple unquoted Bash home operands to the same path we authorize.

    Never infer a value for a shell expression, named-user tilde, quoted
    literal tilde, or a command containing shell control/dynamic syntax.
    The normalized argv is both what the gate checks and what Pi receives.
    No workspace/NEVER decision is bypassed by this representation rewrite.
    """
    import shlex

    platform = str(executor_platform or "").casefold()
    if policy.path_style == "windows":
        if not policy.workspace_enabled or platform not in {"win32", "windows"}:
            return call
    elif not policy.posix_executor_home or platform not in {
        "linux", "darwin", "freebsd", "openbsd", "netbsd", "aix", "sunos",
    }:
        return call
    if not isinstance(call, dict) or not isinstance(call.get("function"), dict):
        return call
    function = call["function"]
    # Codex can select a shell per call; do not rewrite using Pi's home contract.
    if str(function.get("name") or "").strip().casefold() in _CODEX_COMMAND_TOOL_NAMES:
        return call
    if _command_dialect_for_tool(function.get("name"), command_dialect) != "bash":
        return call
    arguments = function.get("arguments")
    command, error = _command_text_from_arguments(arguments)
    if error or not command or "~" not in command:
        return call
    # Only literal argv; do not transform scripts, pipelines, assignments,
    # comments, expansions, or shell control operators.
    if any(c in command for c in "\r\n#;&|<>") or _has_unresolved_dynamic_shell_syntax(command, "bash"):
        return call
    words = _literal_shell_words(command, "bash")
    if not words or words[0][0] != words[0][1]:
        return call
    if words[0][1] not in _BASH_PATH_COMMANDS | {"find"}:
        return call
    if policy.path_style == "windows":
        env = policy.path_environment()
        home = _bash_environment_value("HOME", env)
        if not home:
            return call
        try:
            home = normalize_represented_windows_path(home, environment=env)
        except RepresentedPathError:
            return call
        if not re.match(r"^[A-Za-z]:\\", home):
            return call
        home = home.replace("\\", "/")
    else:
        home = policy.posix_executor_home
        if not home or home != home.strip() or any(c in home for c in "$%~*?\"'<>|\\[]{}"):
            return call

    # Keep the original shell spelling of every other word. Re-quoting
    # unrelated argv would change the command that the model requested.
    rewritten = [raw for raw, _ in words]
    changed = False
    for index, (raw, value) in enumerate(words[1:], 1):
        if raw != value or raw.startswith("-"):
            continue
        if raw == "~" or raw.startswith("~/"):
            rewritten[index] = shlex.quote(home.rstrip("/") + raw[1:] if raw != "~" else home)
            changed = True
    if not changed:
        return call

    candidate = json.loads(json.dumps(call))
    candidate_function = candidate["function"]
    parsed = json.loads(arguments) if isinstance(arguments, str) else dict(arguments)
    for key in _COMMAND_TEXT_KEYS:
        if isinstance(parsed.get(key), str) and parsed[key].strip():
            parsed[key] = " ".join(rewritten)
            break
    candidate_function["arguments"] = (
        json.dumps(parsed) if isinstance(arguments, str) else parsed
    )
    return candidate


def rewrite_structured_tool_call_for_workspace_release(
    policy: RuntimePathPolicy,
    call: Any,
    *,
    executor_cwd: Optional[str] = None,
) -> Dict[str, Any]:
    """Canonicalize structured targets before release under Workspace Lock.

    Preserve a cooperating executor's established cwd inside the workspace.
    Otherwise retain the configured workspace-root default. Explicit paths
    still pass the normal authority checks after canonicalization.
    """

    if not isinstance(call, dict):
        return {}

    rewritten = json.loads(json.dumps(call))
    function = rewritten.get("function")
    if not isinstance(function, dict):
        return rewritten

    contract = _structured_tool_path_contract(function.get("name"), policy.custom_tool_contracts)
    if contract is None or not policy.workspace_enabled:
        return rewritten

    raw_arguments = function.get("arguments")
    if isinstance(raw_arguments, str):
        try:
            arguments = json.loads(raw_arguments)
        except Exception:
            return rewritten
    elif isinstance(raw_arguments, dict):
        arguments = dict(raw_arguments)
    else:
        return rewritten

    if not isinstance(arguments, dict):
        return rewritten

    base_root = policy.workspace_root
    if executor_cwd is not None:
        try:
            canonical_cwd = policy.normalize(executor_cwd)
            if policy.contains(policy.object_path(canonical_cwd), policy.workspace_root):
                base_root = canonical_cwd
        except RepresentedPathError:
            # Unavailable executor facts do not replace the configured default.
            pass

    saw_path = False

    for field_name in contract.path_fields:
        if field_name not in arguments:
            continue

        saw_path = True
        value = arguments.get(field_name)
        if not isinstance(value, str) or not (value if policy.path_style == "posix" else value.strip()):
            continue
        try:
            canonical = policy.normalize(value, base_root=base_root)
        except RepresentedPathError:
            # Preserve the original for authoritative path evaluation. Never
            # replace an unresolved explicit target with a default directory.
            continue
        if policy.path_style == "windows":
            # Fold case for authority comparisons, not for the spelling of the
            # actual path sent to the executor (including newly created files).
            # All existing lexical path resolution and authorization remain.
            release_path = normalize_represented_windows_path(
                value, base_root=base_root, environment=policy.path_environment(),
                preserve_case=True,
            )
            if ntpath.normcase(release_path) != canonical:
                raise RuntimeError("Workspace release path normalization disagrees with policy")
            arguments[field_name] = release_path
        else:
            arguments[field_name] = canonical

    if not saw_path and contract.default_to_executor_cwd:
        arguments[contract.path_fields[0]] = base_root

    function["arguments"] = json.dumps(
        arguments,
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return rewritten


def authorize_structured_tool_call(
    policy: RuntimePathPolicy,
    call: Any,
    *,
    executor_cwd: Optional[str] = None,
    defer_relative_without_executor: bool = False,
) -> PathAuthorizationDecision:
    """Authorize a completed structured filesystem call under Phase 4.

    `executor_cwd` is an executor fact, never a model/caller policy field.
    Before executable release Jack may defer a genuinely relative represented
    target until a cooperating executor adapter supplies its actual cwd.
    """

    if not isinstance(policy, RuntimePathPolicy):
        raise TypeError("policy must be a RuntimePathPolicy")

    if not isinstance(call, dict):
        return PathAuthorizationDecision(
            PathAuthorizationOutcome.ALLOW,
            "no structured filesystem call was identified",
        )

    function = call.get("function")

    if not isinstance(function, dict):
        return PathAuthorizationDecision(
            PathAuthorizationOutcome.ALLOW,
            "no structured filesystem call was identified",
        )

    extraction = extract_structured_tool_paths(
        function.get("name"),
        function.get("arguments"),
        path_style=policy.path_style,
        custom_contracts=policy.custom_tool_contracts,
    )

    if not extraction.applicable:
        return PathAuthorizationDecision(
            PathAuthorizationOutcome.ALLOW,
            "no host-owned structured path contract applies",
        )

    if extraction.error is not None:
        return PathAuthorizationDecision(
            PathAuthorizationOutcome.DENY_AND_CONTINUE,
            extraction.error,
        )

    if extraction.uses_executor_cwd:
        if executor_cwd is None:
            if defer_relative_without_executor:
                return PathAuthorizationDecision(
                    PathAuthorizationOutcome.ALLOW,
                    "executor cwd admission is required before execution",
                )
            return PathAuthorizationDecision(
                PathAuthorizationOutcome.DENY_AND_CONTINUE,
                "executor cwd is required for this structured filesystem tool",
            )

        tool_name = str(function.get("name") or "").strip().casefold()
        cwd_decision = authorize_represented_path(
            policy,
            executor_cwd,
            verified_default_windows_read=tool_name in _SAFE_DEFAULT_READ_STRUCTURED,
        )
        if cwd_decision.outcome is not PathAuthorizationOutcome.ALLOW:
            return cwd_decision

    for represented_target in extraction.targets:
        tool_name = str(function.get("name") or "").strip().casefold()
        decision = authorize_represented_path(
            policy,
            represented_target,
            executor_cwd=executor_cwd,
            defer_relative_without_executor=defer_relative_without_executor,
            verified_default_windows_read=tool_name in _SAFE_DEFAULT_READ_STRUCTURED,
        )

        if decision.outcome is PathAuthorizationOutcome.HARD_INTERRUPT:
            return PathAuthorizationDecision(
                PathAuthorizationOutcome.HARD_INTERRUPT,
                "structured tool target positively matches a NEVER root",
                decision.canonical_target,
            )

        if decision.outcome is PathAuthorizationOutcome.DENY_AND_CONTINUE:
            # Preserve the authoritative reason. The release boundary publishes
            # only a safe category, not raw paths or exception details.
            return decision

        if (
            decision.canonical_target is None
            and "executor cwd" in decision.reason
        ):
            return decision

    return PathAuthorizationDecision(
        PathAuthorizationOutcome.ALLOW,
        "all represented structured-tool targets are authorized",
    )


def inspect_represented_path(
    policy: RuntimePathPolicy,
    represented_path: Any,
    *,
    executor_cwd: Optional[str] = None,
    defer_relative_without_executor: bool = False,
) -> RepresentedPathAuthorityFacts:
    """Establish raw path facts without choosing a Phase-5 SecurityOutcome."""

    if not isinstance(policy, RuntimePathPolicy):
        raise TypeError("policy must be a RuntimePathPolicy")

    canonical_cwd = None

    if executor_cwd is not None:
        try:
            canonical_cwd = policy.normalize(executor_cwd)
        except RepresentedPathError as exc:
            return RepresentedPathAuthorityFacts(
                canonical_target=None,
                never_match=False,
                workspace_configured=policy.workspace_enabled,
                deterministic=False,
                inside_workspace=None,
                invalid=True,
                deferred_to_executor=False,
                reason=(
                    "executor cwd is not a deterministic absolute host path: "
                    f"{exc}"
                ),
            )

    try:
        canonical = policy.normalize(represented_path, base_root=canonical_cwd)
    except RepresentedPathNeedsExecutorCwd as exc:
        if defer_relative_without_executor:
            return RepresentedPathAuthorityFacts(
                canonical_target=None,
                never_match=False,
                workspace_configured=policy.workspace_enabled,
                deterministic=False,
                inside_workspace=None,
                invalid=False,
                deferred_to_executor=True,
                reason=f"executor cwd admission is required before execution: {exc}",
            )
        return RepresentedPathAuthorityFacts(
            canonical_target=None,
            never_match=False,
            workspace_configured=policy.workspace_enabled,
            deterministic=False,
            inside_workspace=None,
            invalid=False,
            deferred_to_executor=False,
            reason=(
                f"workspace membership cannot be established: {exc}"
                if policy.workspace_enabled
                else f"no workspace lock; represented target unresolved: {exc}"
            ),
        )
    except RepresentedPathInvalid as exc:
        return RepresentedPathAuthorityFacts(
            canonical_target=None,
            never_match=False,
            workspace_configured=policy.workspace_enabled,
            deterministic=False,
            inside_workspace=None,
            invalid=True,
            deferred_to_executor=False,
            reason=f"invalid represented path: {exc}",
        )
    except RepresentedPathAmbiguous as exc:
        return RepresentedPathAuthorityFacts(
            canonical_target=None,
            never_match=False,
            workspace_configured=policy.workspace_enabled,
            deterministic=False,
            inside_workspace=None,
            invalid=False,
            deferred_to_executor=False,
            reason=(
                f"workspace membership cannot be established: {exc}"
                if policy.workspace_enabled
                else f"no workspace lock; represented target unresolved: {exc}"
            ),
        )

    try:
        comparison_target = policy.object_path(canonical)
    except RepresentedPathAmbiguous as exc:
        return RepresentedPathAuthorityFacts(
            canonical_target=canonical,
            never_match=False,
            workspace_configured=policy.workspace_enabled,
            deterministic=False,
            inside_workspace=None,
            invalid=False,
            deferred_to_executor=False,
            reason=(
                f"workspace membership cannot be established: {exc}"
                if policy.workspace_enabled
                else f"no workspace lock; represented target unresolved: {exc}"
            ),
        )

    never_match = _effective_never_match(policy, comparison_target)
    inside_workspace = (
        None
        if policy.workspace_root is None
        else policy.contains(comparison_target, policy.workspace_root)
    )

    if never_match:
        reason = "represented target positively matches a NEVER root"
    elif inside_workspace is False:
        reason = "represented target is outside the configured workspace"
    else:
        reason = "represented target is authorized by Restricted Paths / Workspace Lock"

    return RepresentedPathAuthorityFacts(
        canonical_target=canonical,
        never_match=never_match,
        workspace_configured=policy.workspace_enabled,
        deterministic=True,
        inside_workspace=inside_workspace,
        invalid=False,
        deferred_to_executor=False,
        reason=reason,
    )


def inspect_operation_path(
    policy: RuntimePathPolicy,
    represented_path: Any,
    *,
    executor_cwd: Optional[str] = None,
    defer_relative_without_executor: bool = False,
    verified_default_windows_read: bool = False,
) -> RepresentedPathAuthorityFacts:
    """Derive operation-aware facts before any consequence is selected.

    The read-only flag is supplied only by Jack-owned tool/command contracts;
    no caller field participates in this decision.
    """
    facts = inspect_represented_path(
        policy, represented_path, executor_cwd=executor_cwd,
        defer_relative_without_executor=defer_relative_without_executor,
    )
    if verified_default_windows_read:
        exception = _safe_default_windows_read(
            policy, represented_path, executor_cwd=executor_cwd,
            defer_relative_without_executor=defer_relative_without_executor,
            facts=facts,
        )
        if exception is not None:
            facts = replace(
                facts,
                default_windows_read=exception.outcome is PathAuthorizationOutcome.ALLOW,
                reason=exception.reason,
            )
    return facts


def authorize_represented_path(
    policy: RuntimePathPolicy,
    represented_path: Any,
    *,
    executor_cwd: Optional[str] = None,
    defer_relative_without_executor: bool = False,
    verified_default_windows_read: bool = False,
) -> PathAuthorizationDecision:
    """Legacy Phase-4 mapping from the shared raw represented-path facts."""

    facts = inspect_operation_path(
        policy,
        represented_path,
        executor_cwd=executor_cwd,
        defer_relative_without_executor=defer_relative_without_executor,
        verified_default_windows_read=verified_default_windows_read,
    )

    if facts.deferred_to_executor:
        outcome = PathAuthorizationOutcome.ALLOW
    elif facts.never_match and facts.default_windows_read is None:
        outcome = PathAuthorizationOutcome.HARD_INTERRUPT
    elif facts.default_windows_read is False or facts.invalid:
        outcome = PathAuthorizationOutcome.DENY_AND_CONTINUE
    elif facts.workspace_configured and (
        not facts.deterministic or facts.inside_workspace is False
    ):
        outcome = PathAuthorizationOutcome.DENY_AND_CONTINUE
    else:
        outcome = PathAuthorizationOutcome.ALLOW

    return PathAuthorizationDecision(
        outcome,
        facts.reason,
        facts.canonical_target,
    )