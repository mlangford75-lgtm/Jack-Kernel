# JACK KERNEL — SECURITY CENTER

## Purpose and scope

Security Center is the local startup configuration interface for Jack Kernel.
Kernel governs model-output release, represented tool actions, pending transaction
authority, and selected credential, diagnostic and executable integrity boundaries.
The external agent/executor owns actual filesystem effects. These controls are
not a general operating-system sandbox, a universal filesystem-object attestation,
or a guarantee against all forms of secret transformation.

## Getting started

At the launcher splash screen, select **K — Security Center**. Configure policy
before starting the serving process. Select **S** to save and apply settings;
**M** discards the current editor transaction. Restart the serving process to
change its bound policy. Environment-provided policy takes precedence over
local settings; an administrator override cannot be edited from the menu.

| Option | Function |
|---|---|
| 1 | Set or change the absolute host Workspace Lock root |
| 2 | Disable Workspace Lock with explicit confirmation |
| 3 | Add a user-defined NEVER root; repeat to add more |
| 4 | Remove a numbered user-defined NEVER root, with confirmation |
| 5 | Register a hidden session Canary |
| 6 | Remove a numbered session Canary |
| 7 | Review effective startup policy, thresholds and core protections |
| 8 | Configure existing forensic archive settings |
| 9 | Set global StreamingIRQ sensitivity (automatic quarantine) |
| 10 | Set or clear an individual session Canary's percentage override |
| 11 | Restore factory path defaults |
| 12 | Explicitly select bounded or represented workspace command coverage |

Workspace Lock, user-defined restricted roots and global StreamingIRQ settings
are persisted in local launcher settings. Session Canary values and their
overrides are not saved to the configuration file. Register them again on
each new launcher session, or supply an administrator-controlled startup policy.
The review screen is a configuration check, not a live serving-process
attestation. Keep configuration and environment access appropriately restricted.

## Operator walkthrough (current mainline)

On Windows, launch Jack with `start.bat`, then choose K at the launcher.
Use the following sequence before starting a secured serving session.

1. Choose **1** and enter the absolute authorized workspace directory, for
   example `C:\Jack_Testing\workspace`. Blank cancels. Workspace Lock is
   optional; enable it when the agent should operate only inside that root.
2. Choose **3** and enter an absolute NEVER path, for example
   `C:\Jack_Testing\restricted`. Repeat for additional roots. NEVER restrictions
   remain effective independently of Workspace Lock. Option 4 removes only
   user-defined entries; it does not remove built-in protected roots.
3. Choose **9**. Enter `adaptive` to select the recommended default explicitly.
   Quarantine capacity is derived automatically from effective match widths.
   A previously saved explicit 100% sensitivity is not migrated automatically;
   select Adaptive if that is your intended policy.
4. Choose **5** to register a protected value using the hidden input prompt.
   For a test, use a disposable synthetic value of at least eight characters.
   Repeat for additional values. Do not paste production secrets into test prompts.
5. Optionally choose **10**, enter the displayed Canary number, then enter
   an integer percentage (1–100) or `inherit`. Entering 0 at the selection
   prompt cancels. Confirm the warning if you deliberately choose a match
   shorter than eight characters.
6. Choose **7** to review the workspace, restricted roots, global sensitivity,
   individual effective match lengths and active quarantine. Values remain hidden.
7. Choose **S** to save and apply the configuration for the next Kernel start.
   Start the secured server through the launcher and point the agent at Jack's
   authenticated endpoint, not directly at the inference backend.

To remove a restriction, choose 4 or 6, select its number and confirm with
`y`. To disable Workspace Lock, choose 2 and confirm with `y`. To abandon
unsaved editor changes, choose M. Restart the serving process for changed
policies to take effect. Session Canaries must be registered again after
restarting the launcher; saved global sensitivity and path settings persist.

### Selecting sensitivity in practice

| Protected length | Adaptive match | Explicit 25% match |
|---:|---:|---:|
| 8 | 8 | 2 |
| 10 | 10 | 3 |
| 16 | 16 | 4 |
| 32 | 16 | 8 |
| 64 | 16 | 16 |
| 128 | 32 | 32 |
| 256 | 64 | 64 |
| 1024 | 256 | 256 |

A lower percentage means **more sensitive** detection, not stronger encryption
or a guaranteed bound on total leakage. Option 9 accepts preset names,
`adaptive`, an integer, or `custom` followed by an integer at the next prompt.
Explicit partial global sensitivity requires confirmation because it also
applies to automatic credential Canaries. Blank input retains the existing
selection. Option 10 overrides only the selected session Canary; `inherit`
restores the global policy. The active quarantine is derived automatically
from effective matches; it does not require a separate local capacity setting.
If a setting conflicts with policy, Jack retains the previous setting.
Review option 7 after each change.

### Operational verification and response

Use an authorized disposable workspace and synthetic protected values.
Verify an allowed operation succeeds, an outside-root or NEVER operation
is denied, a below-threshold synthetic fragment is permitted, and a matching
fragment produces a hard interrupt without being released. Confirm the
actual host security decision and filesystem state, not merely the model's
statement. After a hard interrupt, start a fresh authorized request; do not
retry the prohibited operation through a different tool or path.

The November 26, 2026 live qualification reported nine supported cognitive
configurations and three security cases passing on candidate
[`610377b6`](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/610377b6aa4f1f931f7b0a3a70bf90aaafa2e013),
merged in [PR #178](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/178).
With `ling-3.0-tiny` and four simultaneous requests, the 15-character control
was released, the 16-character protected fragment was blocked, unrelated
streams completed independently, invalid authentication was rejected, and
a subsequent request recovered. This is reported live qualification of
those cases, not a universal security guarantee or independent certification.

## Restricted Paths and Workspace Lock

Workspace Lock is optional; when enabled it denies represented filesystem
targets outside the authorized root. Default protected system roots remain
enforced. User-defined NEVER roots are additional restrictions. A positive
NEVER match causes a hard interrupt before release of the consequential tool
batch. Recoverable denials with independent authorized siblings preserve those
siblings. A narrow exception for ordinary default Windows metadata is not
permission to read protected system resources or bypass Workspace Lock.

### Command coverage and universality

The default is standard represented-target protection without Workspace Lock.
Workspace Lock enforces represented filesystem targets without demanding
complete command classification. Existing version-1 and version-2
`"bounded"` configurations retain the configured workspace and NEVER roots;
the obsolete parser-only denial mode now resolves to represented protection.
Security Center reports this compatibility migration. New workspaces use
`"workspace_mode": "represented"` without an additional coverage prompt.
Option 12 describes the protection scope. Identified workspace escapes and
NEVER roots remain enforced; unclassified effects are not contained.
This is an intentional policy change after the live empty-workspace test
exposed a false denial; it is not an OS sandbox.

The platform-independent executor contract distinguishes strict containment
from both modes. Strict requires a qualified executor with object-level
enforcement, child-process containment, policy identity, authenticated
receipts and settlement. No current native executor has this qualification;
strict startup is rejected, not downgraded. Host-owned path semantics select Windows or POSIX at startup. Windows factory
roots, explicit NEVER rules and the existing Temp exception remain unchanged.
The POSIX adapter preserves case and literal path characters and enforces
explicitly configured roots and exact credential resources; it does not invent
new broad system-directory blocks. This is lexical represented-path protection,
not actual object resolution, symlink containment or cross-host enforcement.
Other operating systems and agents can implement qualified adapters without
making their tools or path grammar dependencies of Kernel.

The Kernel cannot independently establish every final filesystem object
accessed by an external executor; it evaluates its owned represented-target
and executor-admission contracts. Never interpret ALLOW as proof of completion.

## StreamingIRQ and sensitivity

StreamingIRQ quarantines native model text and supported tool-argument streams
before public release, detecting contiguous protected values across chunk
boundaries. The Reasoning Airlock covers represented native reasoning fields;
it cannot inspect hidden provider reasoning that is not supplied to Kernel.

Sensitivity determines how many consecutive matching characters within a
registered value trigger a hard interrupt before the fragment is released.
The Adaptive default uses `min(L, max(16, ceil(L/4)))`, where L is the value
length. Values of 16 characters or fewer match exactly, medium-length values
require at least 16, and values of 64 characters or more use 25% (rounded up).
Explicit percentages use `ceil(L * percentage / 100)` without that floor.

| Preset | Required match | 256-character value | 1024-character value |
|---|---:|---:|---:|
| Adaptive (default) | 25%, minimum 16, short values exact | 64 | 256 |
| Maximum | 5% | 13 | 52 |
| High | 10% | 26 | 103 |
| Standard | 25% | 64 | 256 |
| Low | 50% | 128 | 512 |
| Exact | 100% | 256 | 1024 |
| Custom example | 9% | 24 | 93 |

Option 9 accepts Adaptive, a preset name, an integer percentage, or Custom
followed by an integer 1–100. Existing explicitly saved percentages and
administrator overrides remain authoritative. Option 10 allows different
values to inherit or override the global setting. Adaptive is distinct from
explicit Standard 25%; only Adaptive enforces the 16-character floor. The active quarantine is the largest effective threshold
minus one across the registered values. An optional explicit bound is supported
only through an explicit legacy administrator JSON resource bound; there is
no default custom or automatic credential quarantine ceiling. The launcher
no longer asks for or applies a saved local ceiling. Custom registered values
retain the independent input limits of 8–16,385 characters and 128 patterns.
Invalid policies fail closed.

Low percentages can match ordinary text, especially for short, repetitive,
or predictable values. Adaptive reduces but does not eliminate false positives. Global sensitivity includes automatically registered
credential Canaries. Use an appropriately conservative threshold. The exact
case-sensitive matcher does not claim encoded, fuzzy, case-insensitive or
cross-channel aggregate leakage detection. Known credential input isolation
and diagnostic redaction remain separate exact-value controls.

## Core security controls

| Control | What it enforces |
|---|---|
| StreamingIRQ / Reasoning Airlock | Deterministic represented output quarantine and interruption |
| Canary Tripwires | Registered exact or contiguous partial matches |
| Restricted Paths / Workspace Lock | Represented target and executor admission authority |
| Consequence Gate | Host-owned consequence dispositions |
| Authority Ledger | Records supported host authority decisions |
| Credential Isolation and DLP | Known credential values and protected credential resources |
| Source Drift Guard | Selected source authority measurement |
| Runtime Code Integrity | Selected loaded executable and binding identity |
| Static Policy Integrity | Bound policy identity and resolved policy values |
| Dynamic Authority Integrity | Pending tool transaction authority and authenticated results |
| Diagnostic Privacy | Withholds or redacts protected exact-value diagnostics and archives |

These controls are required at secured startup and are not model prompt
instructions. Configuration cannot make an unauthorized action authorized.
A deliberate hard interrupt is a security outcome, not a backend success.

## Recovery and verification

The Loop Detector is configured separately from Security Center. Its default
is 12 repetitions of a 64-word-or-longer exact reasoning cycle, with selectable
thresholds from 4 to 128. Previously saved thresholds remain valid. It observes
generated native reasoning, not user prompts. Same-stage correction attempts
retain detector state; a deliberate retry or new tool-result resume starts
fresh. Ordinary tool recovery has its existing 25-attempt ceiling. Three
identical consecutive all-denied immutable security proposals terminate in
a deterministic host handoff, without another inference. A denied operation
must not be retried through alternate access.

For acceptance testing, use synthetic values and disposable workspaces.
Verify an allowed read, a blocked outside-root read, a separate explicit NEVER
denial, a synthetic partial Canary match across stream chunks, and a near-match
that remains permitted. Do not test using real credential contents.
Automated benchmark: python tests/benchmark_streaming_irq.py. It reports
isolated matcher throughput and retained text, not end-to-end model latency
or total runtime-integrity overhead.

## Policy authority

Administrator startup environment variables: JACK_PATH_POLICY_JSON and
JACK_CANARY_POLICY_JSON. Example values must be synthetic. The policy is
validated before start, and static policy integrity binds the resolved
sensitivity and quarantine settings. Mandatory security remains independent
of agentic mode and backend choice.

See [StreamingIRQ sensitivity](STREAMING_IRQ_SENSITIVITY.md) and
[Recovery boundaries](RECOVERY_BOUNDARIES.md) for technical details.


## Host-owned structured tool contracts (version 1)

For a separately verified agent tool, the operator can set
`JACK_STRUCTURED_TOOL_CONTRACTS_JSON` before secured startup. Example:
```json
{"version":1,"tools":[{"name":"inspect_file","operation":"inspect","path_fields":["filename"],"argument_types":{"filename":"string","limit":"integer"},"required_fields":["filename"]}]}
```
The immutable runtime policy seals this registry. The same contract applies to
workspace rewriting, release checks and the existing executor admission API.
Only explicitly listed, required string path fields and declared scalar argument
types are supported. Additional fields, malformed values, duplicate names and
attempts to override built-in contracts are rejected. The operation classification
also informs the report-only Code Debugging filter. It does not grant the Windows
factory read exception to custom tools. Never configure an inspect contract for
a tool that can mutate files; the operator must verify the actual implementation.
Model-supplied tool names, descriptions and schemas do not register contracts.
For a verified Responses function advertised inside a namespace, the same
startup entry may additionally specify `"namespace":"catalog"` alongside
`"name":"inspect_file"`. Jack derives the identical transport identity used
by its Responses projection, so existing path checks and stage capability
checks apply to that exact pair. A similarly named function in another
namespace, a bare member name, or an advertised description does not inherit
the contract. The managed Jack Inspector namespace remains reserved.
Unregistered tools are not claimed to have structured filesystem coverage.
This is represented-target enforcement, not executor attestation, nested path
schema support or strict containment. Independent agents must integrate the
existing admission API if execution-time admission is required.


### Runtime identity and model metadata

Authenticated `GET /jack/runtime-identity` identifies the Kernel and its lane
without contacting the backend. It is not a backend health or readiness check.
The existing `/health` and model-discovery endpoints retain their provider
verification behavior. Pi uses the independent endpoint, falling back only
when an older runtime returns HTTP 404. Missing context capacity still prevents
stock Pi model registration; no capacity is fabricated. Ollama's loaded-model
metadata is consulted only when the existing model discovery supplies no
context value and no operator override exists. Only an exact, unambiguous
running model match supplies its reported context. LM Studio vision metadata
is projected to Pi only on a positive provider declaration.

### POSIX executor home scope

For a POSIX runtime dedicated to a known executor environment, an operator may
set `JACK_POSIX_EXECUTOR_HOME` to its canonical absolute home directory at
startup. Static Policy Integrity binds this value. Only the supported literal
unquoted tilde operands with declared POSIX executor platform are resolved.
The Kernel's own HOME is never substituted for POSIX shell environment data.
Quoted tilde, named-user expansion and general shell-variable expressions are
not certified as resolved by this contract. Workspace coverage continues to
require determinable targets; Standard coverage does not introduce a blanket
parser restriction. This is not remote-host or filesystem attestation; do not
reuse a dedicated runtime home configuration for unrelated executors.


### Explicit executor path environment (dedicated runtime)

Local deployments keep their existing automatic native-path defaults. For a
dedicated remote executor, the operator may set `JACK_EXECUTOR_PATH_STYLE`
to `posix` or `windows` before Kernel startup. An optional
`JACK_EXECUTOR_PATH_ENV_JSON` object supplies the executor's supported path
anchors, rather than importing the Kernel machine's environment. Windows
requires an absolute drive-qualified SystemRoot; SystemDrive, if supplied,
must agree. POSIX tilde expansion uses the separately configured
`JACK_POSIX_EXECUTOR_HOME`. These values are startup-owned and included in the
existing immutable path-policy integrity material. They are not tool arguments
or client-controlled policy settings.

Use one dedicated runtime/lane for a known namespace. The operator must ensure
the configuration corresponds to the actual executor and configured workspace
and restricted paths. Neither these settings nor the admission protocol attest
an arbitrary remote executor, sandbox child processes, or automatically discover
remote credential files. Explicitly configure remote restricted resources as
needed; retain the Kernel's own credential protections. No new mandatory
executor, Pi dependency, or default workspace lock is introduced.


### Workspace destination correction

An explicit location outside Workspace Lock is still denied; Jack does not
silently relocate it or execute it. A mistaken output destination is not a
permanent denial of the user's entire task. The host reports the safe
outside-workspace reason and allows a different, independently authorized
destination when that fulfills the request. For a new file in the workspace,
a relative filename or explicit in-workspace path is appropriate; a leading
slash is rooted. The same target remains denied, and explicit NEVER,
credential-resource and StreamingIRQ protections remain unchanged. The
represented command contract does not contain computed shell expressions or
effects of changes to the shell's working directory; unknown effects are not
certified safe.


### Tool correction and useful-work preservation

A malformed invocation is a correctable execution problem, not evidence of
a security threat. Jack provides the advertised schema error and preserves
valid siblings with unique call identities, which must independently pass
the existing authority gates before release. Deferred correction feedback
follows their actual results. No missing arguments are invented, no denied
target is retried, and no completed action should be repeated. An ambiguous
batch identity requires correction before release. Architect's read-only inspection boundary and positive security interrupts retain their existing authority.


### Codex native command release coverage

The native `exec_command` identity uses `cmd`, optional `workdir`
and optional `shell`. Jack checks the proposed working directory as a
represented target, including explicit NEVER roots, and checks command
operands under a recognized shell contract. A proposed working directory
is not proof of the effective execution cwd. At executor admission the
effective cwd is checked without resolving a relative workdir twice.

For a dedicated Codex client/lane, supply the existing executor transport
context (runtime/lane identity, base cwd, platform, adapter and supported
command dialect) through the client integration. A recognized per-call
shell selection describes the proposed shell, not attestation of the shell
that actually starts. Without known shell semantics, Jack checks a
determinable workdir but does not guess a parser, reject unrelated tools,
or claim coverage of unclassified command effects.

Stock Codex without a cooperating admission adapter is not qualified for
Jack-mediated execution-time protection. No strict OS containment is
asserted. The ordinary Pi and generic executor contracts remain unchanged.
