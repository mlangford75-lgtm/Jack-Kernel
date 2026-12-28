import crypto from "crypto";
import { execFile } from "child_process";
import fs from "fs";
import os from "os";
import path from "path";

const PROVIDER_NAME = "jack-kernel";
const MANAGED_LOCAL = process.env.JACK_PI_MANAGED_LOCAL === "1";
const MANAGED_LANE = String(process.env.JACK_PI_EXPECTED_LANE_ID || "").trim();
const DEFAULT_JACK_URL = "http://127.0.0.1:8001";
// Optional operator-authorized shadow preservation at Pi's actual pre-tool
// boundary. This is a byte snapshot, not a claim of shell containment or
// mutation success. Never derive the storage location from model arguments.
export async function preserveNativeFileBeforeMutation(recoveryRoot, cwd, target, invocation) {
  if (!path.isAbsolute(recoveryRoot) || !cwd || typeof target !== "string" ||
      !target || target.startsWith("~") || target.startsWith("@")) {
    throw new Error("Recovery requires an absolute operator root and a literal native file path");
  }
  const f = fs.promises;
  const within = (root, item) => {
    const r = path.relative(root, item);
    return r === "" || (!path.isAbsolute(r) && r !== ".." && !r.startsWith(".." + path.sep));
  };
  const workspace = await f.realpath(cwd);
  const resolved = path.resolve(cwd, target);
  if (!within(workspace, resolved) || resolved === workspace) {
    throw new Error("Recovery covers files within the executor workspace only");
  }
  const root = await f.realpath(recoveryRoot);
  if (path.relative(root, recoveryRoot) !== "" || within(workspace, root) || within(root, workspace)) {
    throw new Error("Recovery root must be an existing independent, non-linked directory");
  }
  const rootStat = await f.lstat(root);
  if (!rootStat.isDirectory() || rootStat.isSymbolicLink() ||
      (process.platform !== "win32" && (rootStat.mode & 0o077) !== 0)) {
    throw new Error("Recovery root must be operator-private");
  }
  const relative = path.relative(workspace, resolved);
  let candidate = workspace;
  for (const component of relative.split(path.sep)) {
    candidate = path.join(candidate, component);
    let st;
    try { st = await f.lstat(candidate); }
    catch (e) {
      if (e?.code === "ENOENT") return {status:"no_original"};
      throw e;
    }
    if (st.isSymbolicLink() || path.relative(candidate, await f.realpath(candidate)) !== "") {
      throw new Error("Recovery does not cover linked paths");
    }
    if (candidate !== resolved && !st.isDirectory()) throw new Error("Invalid file ancestry");
    if (candidate === resolved && !st.isFile()) throw new Error("Recovery covers regular files only");
  }
  const source = await f.open(resolved, fs.constants.O_RDONLY | (fs.constants.O_NOFOLLOW || 0));
  try {
    const before = await source.stat({bigint:true});
    const named = await f.lstat(resolved, {bigint:true});
    if (!before.isFile() || !named.isFile() || before.dev !== named.dev ||
        before.ino !== named.ino || path.relative(resolved, await f.realpath(resolved)) !== "") {
      throw new Error("File identity changed before capture");
    }
    const id = crypto.randomUUID();
    const entry = path.join(root, id);
    await f.mkdir(entry, {mode:0o700});
    const payload = await f.open(path.join(entry,"payload"), "wx", 0o600);
    const hash = crypto.createHash("sha256");
    let size = 0;
    try {
      const buffer = Buffer.alloc(1024*1024);
      for (;;) {
        const {bytesRead} = await source.read(buffer, 0, buffer.length, null);
        if (!bytesRead) break;
        const chunk = buffer.subarray(0,bytesRead);
        hash.update(chunk);
        await payload.writeFile(chunk);
        size += bytesRead;
      }
      await payload.sync();
    } finally { await payload.close(); }
    const after = await source.stat({bigint:true});
    const finalName = await f.lstat(resolved, {bigint:true});
    if (before.size !== BigInt(size) || before.size !== after.size ||
        before.mtimeNs !== after.mtimeNs || before.ctimeNs !== after.ctimeNs ||
        finalName.dev !== before.dev || finalName.ino !== before.ino ||
        finalName.mtimeNs !== after.mtimeNs || finalName.ctimeNs !== after.ctimeNs ||
        path.relative(resolved, await f.realpath(resolved)) !== "") {
      throw new Error("File changed during capture; partial record retained as unresolved");
    }
    const record = {version:1,id,workspace,path:relative.split(path.sep).join("/"),
      sha256:hash.digest("hex"),size,captured_unix:Math.floor(Date.now()/1000),
      coverage:"structured-file-bytes",capture_state:"pre_execution_snapshot",
      executor:"pi",call_id:invocation};
    const metadata = await f.open(path.join(entry,"record.json"),"wx",0o600);
    try { await metadata.writeFile(JSON.stringify(record)); await metadata.sync(); }
    finally { await metadata.close(); }
    return {status:"captured",id};
  } finally { await source.close(); }
}

// Pi's documented default output allowance. LM Studio's model-list API
// reports context capacity, not a separate generation-output ceiling.
const PI_DEFAULT_MAX_TOKENS = 16384;
// Match the Kernel's explicit control-configuration override. Portable
// sessions supply a Jack-owned path and never read the user's legacy file.
const explicitConfigPath = String(process.env.JACK_PI_CONTROL_CONFIG || "").trim();
const CONFIG_PATH = explicitConfigPath ? path.resolve(explicitConfigPath)
  : path.join(os.homedir(), ".pi", "agent", "jack-kernel.json");
const EXECUTOR_ADMISSION_PROTOCOL_VERSION = 1;
const STRUCTURED_PATH_TOOLS = new Set(["read", "edit", "write", "grep", "find", "ls"]);
const INSPECTOR_METADATA_TOOL = "mcp__jack_inspector__file_metadata";
const REPLAY_RECALL_TOOL = "jack_recall_evidence";
const COMMAND_DIALECT_BY_TOOL = new Map([
  ["bash", "bash"],
  ["powershell", "powershell"],
  ["pwsh", "powershell"],
]);

// Pi 1.7 exposes an owned, structured skill list in before_agent_start.
// Keep harness-independent auto-discovery out of the model-facing default
// without changing files, skill commands, executor access or user settings.
function scopeSharedSkillAdvertisement(event, pi, ctx) {
  if (!MANAGED_LOCAL || ctx?.model?.provider !== PROVIDER_NAME) return;
  const options = event?.systemPromptOptions;
  if (!Array.isArray(options?.skills) || typeof options.forceSystemPrompt === "string" ||
      typeof pi.getSettings !== "function") return;
  let settings;
  try { settings = pi.getSettings(); } catch { return; }
  if (!settings || typeof settings !== "object" ||
      (settings.skills !== undefined && !Array.isArray(settings.skills))) return;
  const within = (root, target) => {
    const rel = path.relative(root, target);
    return rel === "" || (rel !== ".." && !rel.startsWith(".." + path.sep) && !path.isAbsolute(rel));
  };
  const same = (a, b) => path.relative(a, b) === "";
  const explicit = (skill, base) => (settings.skills ?? []).some(entry => {
    if (typeof entry !== "string" || !entry || /^[!-]/.test(entry)) return false;
    const exact = entry.startsWith("+");
    const raw = exact ? entry.slice(1) : entry;
    if (!raw) return false;
    // Pi's exact inclusion overrides auto-discovery settings. Preserve an
    // explicitly named directory/file; do not infer intent from skill names.
    const expanded = /^~[\\/]/.test(raw) ? path.join(os.homedir(), raw.slice(2)) : raw;
    const selected = path.resolve(base, expanded);
    return same(selected, skill.filePath) ||
      (path.basename(skill.filePath) === "SKILL.md" && same(selected, path.dirname(skill.filePath))) ||
      (!exact && within(selected, skill.filePath));
  });
  const next = options.skills.filter(skill => {
    const info = skill?.sourceInfo;
    if (info?.source !== "auto" || info.origin !== "top-level" ||
        !["user", "project"].includes(info.scope) ||
        typeof info.baseDir !== "string" || !path.isAbsolute(info.baseDir) ||
        typeof info.path !== "string" || !path.isAbsolute(info.path) ||
        typeof skill.filePath !== "string" || !path.isAbsolute(skill.filePath) ||
        !same(info.path, skill.filePath)) return true;
    // Confirm Pi's actual .agents discovery provenance, not a filename or
    // description substring. Harness-native and explicitly supplied skills
    // (including packages and CLI resources) are not candidates for hiding.
    const baseName = path.basename(info.baseDir);
    if ((process.platform === "win32" ? baseName.toLowerCase() : baseName) !== ".agents" ||
        !within(path.join(info.baseDir, "skills"), skill.filePath)) return true;
    return explicit(skill, info.baseDir);
  });
  // The stock runner renders these options after the hook. Do not rebuild or
  // edit the opaque system prompt; leave older/custom interfaces untouched.
  if (next.length !== options.skills.length) options.skills = next;
}

// Operational preflight is not a security decision. Only positively identified
// local executor obstacles may withhold a call; missing evidence is neutral.
function appInstallerPythonRedirector(output) {
  if (typeof output !== "string" || !/\b0x8000001b\b/i.test(output)) return false;
  const length = /Reparse Data Length:\s*0x([0-9a-f]+)/i.exec(output);
  if (!length) return false;
  const size = parseInt(length[1], 16);
  if (size < 8 || size > 16384 || size % 2) return false;
  const bytes = [];
  for (const line of output.split(/\r?\n/)) {
    const row = /^\s*([0-9a-f]{4,8}):\s+(.+)$/i.exec(line);
    if (!row) continue;
    if (parseInt(row[1], 16) !== bytes.length || bytes.length >= size) return false;
    const count = Math.min(16, size - bytes.length);
    const cells = row[2].trimStart().split(/\s+/).slice(0, count);
    if (cells.length !== count || cells.some(cell => !/^[0-9a-f]{2}$/i.test(cell))) return false;
    bytes.push(...cells.map(cell => parseInt(cell, 16)));
  }
  if (bytes.length !== size) return false;
  const data = Buffer.from(bytes);
  if (data.readUInt32LE(0) !== 3) return false;
  const [family, entry, executable] = data.subarray(4).toString("utf16le").split("\0");
  return /^Microsoft\.DesktopAppInstaller_8wekyb3d8bbwe$/i.test(family || "") &&
    /^Microsoft\.DesktopAppInstaller_8wekyb3d8bbwe!PythonRedirector$/i.test(entry || "") &&
    /\\WindowsApps\\Microsoft\.DesktopAppInstaller_[^\\]+\\AppInstallerPythonRedirector\.exe$/i.test(executable || "");
}

function readWindowsReparsePoint(aliasPath, env) {
  const systemRoot = env.SystemRoot || env.SYSTEMROOT;
  if (typeof systemRoot !== "string" || !/^[a-z]:[\\/]/i.test(systemRoot)) return Promise.resolve("");
  const executable = path.win32.join(systemRoot, "System32", "fsutil.exe");
  return new Promise(resolve => {
    // No model command, target launch, shell expansion, elevation or output
    // disclosure. Query only the already resolved Python alias's metadata.
    execFile(executable, ["reparsepoint", "query", aliasPath], {
      timeout: 1500, windowsHide: true, encoding: "utf8", maxBuffer: 65536,
    }, (error, stdout) => resolve(error ? "" : stdout));
  });
}

function resolvedWindowsPath(value) {
  const msys = /^\/(?:cygdrive\/)?([a-z])\/(.+)$/i.exec(value);
  const candidate = msys ? msys[1] + ":/" + msys[2] : value;
  if (!/^[a-z]:[\\/]/i.test(candidate)) return null;
  return path.win32.normalize(candidate);
}

// Public Pi shell operations are loaded lazily; older harnesses without them
// retain native behavior. Injected observations are used only by qualification.
export async function nativeOperationalNotice(pi, event, ctx, options = {}) {
  const platform = options.platform ?? process.platform;
  const env = options.env ?? process.env;
  if (platform !== "win32" || event?.toolName !== "bash") return undefined;
  const command = event?.input?.command;
  // A literal leading launcher only. Do not parse shell programs, quoted
  // data, assignments, functions, pipelines or embedded Python source.
  const match = typeof command === "string" &&
    /^\s*(python3?(?:\.exe)?)(?=[ \t\r\n]|$)/.exec(command);
  if (!match || !ctx?.cwd || env.BASH_ENV || env.ENV ||
      (ctx.sessionEnv && Object.keys(ctx.sessionEnv).length)) return undefined;
  try {
    const registered = pi.getAllTools?.();
    const matches = Array.isArray(registered) ? registered.filter(tool => tool?.name === "bash") : [];
    const info = matches[0]?.sourceInfo;
    if (matches.length !== 1 || info?.source !== "builtin" ||
        String(info?.path || "").replace(/^<|>$/g, "") !== "builtin:bash") return undefined;
    const settings = pi.getSettings?.();
    // A custom shell or setup can change resolution or run side effects.
    // Do not reproduce it as an extra diagnostic execution.
    if (!settings || typeof settings !== "object" || settings.shellPath ||
        settings.shellCommandPrefix) return undefined;
    const localAppData = env.LOCALAPPDATA;
    if (typeof localAppData !== "string" || !/^[a-z]:[\\/]/i.test(localAppData)) return undefined;
    const api = await (options.loadPi ?? (() => import("@earendil-works/pi-coding-agent")))();
    if (typeof api.getShellConfig !== "function" ||
        typeof api.createLocalBashOperations !== "function") return undefined;
    const shell = api.getShellConfig();
    if (typeof shell?.shell !== "string" || !/^[a-z]:[\\/]/i.test(shell.shell) ||
        !/\\bash\.exe$/i.test(path.win32.normalize(shell.shell)) ||
        shell.commandTransport === "stdin" ||
        /\\(?:windowsapps|system32|sysnative)\\/i.test(path.win32.normalize(shell.shell))) return undefined;
    const launcher = match[1];
    // Pi's own local shell backend uses the native shell environment and
    // working directory. Only shell builtins inspect resolution; no Python
    // process is started. The probe alone has a short native timeout.
    const ops = api.createLocalBashOperations({shellPath: shell.shell});
    const chunks = [];
    let size = 0;
    const result = await ops.exec("builtin type -t " + launcher +
      " && builtin command -v " + launcher, ctx.cwd, {
      timeout: 2,
      onData(data) {
        size += data.length;
        if (size <= 8192) chunks.push(Buffer.from(data));
      },
    });
    if (result?.exitCode !== 0 || size > 8192) return undefined;
    const lines = Buffer.concat(chunks).toString("utf8").trim().split(/\r?\n/);
    if (lines.length !== 2 || lines[0] !== "file") return undefined;
    const resolved = resolvedWindowsPath(lines[1]);
    if (!resolved) return undefined;
    const alias = path.win32.join(localAppData, "Microsoft", "WindowsApps",
      launcher.replace(/\.exe$/, "") + ".exe");
    const normalized = resolved.toLowerCase();
    if (normalized !== alias.toLowerCase()) {
      // MSYS may omit the implicit .exe suffix. A real extensionless file
      // takes precedence; inability to establish its absence is neutral.
      if (normalized !== alias.slice(0, -4).toLowerCase()) return undefined;
      try {
        (options.lstat ?? fs.lstatSync)(resolved);
        return undefined;
      } catch (error) {
        if (error?.code !== "ENOENT") return undefined;
      }
    }
    const metadata = await (options.readReparse ?? readWindowsReparsePoint)(alias, env);
    if (!appInstallerPythonRedirector(metadata)) return undefined;
    return "Jack Kernel Message: The executor's " + launcher +
      " resolves to the Windows App Installer Python redirector, not an installed interpreter. " +
      "This command was not executed. Check available Python launchers in the same shell " +
      "(for example command -v python and command -v py), verify the required version " +
      "with a bounded native tool timeout, and use a compatible authorized interpreter. " +
      "Do not repeat the redirector. Preserve independent work; split unrelated commands if needed.";
  } catch {
    // An unavailable probe is not evidence of a defective executable.
    return undefined;
  }
}

function resolveValue(value) {
  if (typeof value !== "string") return value;
  if (value.startsWith("$")) {
    const resolved = process.env[value.slice(1)];
    if (resolved === undefined || !resolved.trim()) {
      // An explicit environment reference is configuration, not a literal
      // bearer token or a request to silently disable authentication.
      throw new Error("Jack provider configuration has an unresolved environment reference");
    }
    return resolved;
  }
  return value;
}

function safeRuntimeId(value) {
  return String(value || "")
    .trim()
    .replace(/[^A-Za-z0-9._-]+/g, "-")
    .replace(/^[-._]+|[-._]+$/g, "")
    .slice(0, 96);
}

function defaultRuntimeRegistryDir() {
  const override = String(process.env.JACK_PI_JACK_RUNTIME_REGISTRY_DIR || "").trim();
  if (override) return path.resolve(override);
  if (process.platform === "win32" && process.env.APPDATA) {
    return path.join(process.env.APPDATA, "JackKernel", "runtimes");
  }
  return path.join(os.homedir(), ".jack-kernel", "runtimes");
}

function loadConfig() {
  let parsed = {};
  try {
    if (fs.existsSync(CONFIG_PATH)) {
      const raw = fs.readFileSync(CONFIG_PATH, "utf-8");
      parsed = JSON.parse(raw.charCodeAt(0) === 0xfeff ? raw.slice(1) : raw);
    }
  } catch (error) {
    console.error(`[jack-kernel] Failed to read ${CONFIG_PATH}:`, error);
    parsed = {};
  }

  const envUrl = String(process.env.JACK_PI_JACK_URL || "").trim();
  const envToken = process.env.JACK_PI_JACK_TOKEN;
  const runtimeId = String(process.env.JACK_PI_JACK_RUNTIME_ID || "").trim();

  return {
    url: runtimeId ? DEFAULT_JACK_URL : resolveValue(envUrl || parsed.url || DEFAULT_JACK_URL),
    token: envToken !== undefined
      ? resolveValue(String(envToken))
      : (parsed.token ? resolveValue(parsed.token) : undefined),
    runtimeId,
    runtimeRegistryDir: defaultRuntimeRegistryDir(),
  };
}

function runtimeUrlFromRegistry(runtimeId, registryDir) {
  const safeId = safeRuntimeId(runtimeId);
  if (!safeId) throw new Error("JACK_PI_JACK_RUNTIME_ID is invalid");

  const manifestPath = path.join(registryDir, `${safeId}.json`);
  if (!fs.existsSync(manifestPath)) {
    throw new Error(`Jack runtime manifest not found for ${runtimeId}: ${manifestPath}`);
  }

  const raw = fs.readFileSync(manifestPath, "utf-8");
  const manifest = JSON.parse(raw.charCodeAt(0) === 0xfeff ? raw.slice(1) : raw);
  if (String(manifest?.runtime_id || "") !== runtimeId) {
    throw new Error(`Jack runtime manifest identity mismatch for ${runtimeId}`);
  }

  const endpoint = manifest?.endpoint || {};
  let host = String(endpoint.actual_host || "").trim();
  const port = Number(endpoint.actual_port || 0);
  if (!host || !(Number.isInteger(port) && port > 0 && port <= 65535)) {
    throw new Error(`Jack runtime ${runtimeId} has no usable actual endpoint`);
  }
  if (MANAGED_LOCAL) {
    if (["0.0.0.0", "localhost"].includes(host.toLowerCase())) host = "127.0.0.1";
    if (["::", "[::]"].includes(host)) host = "::1";
    if (!["127.0.0.1", "::1", "[::1]"].includes(host)) {
      throw new Error("Managed Pi connection requires a loopback Jack endpoint");
    }
    if (MANAGED_LANE && String(manifest?.lane_id || "") !== MANAGED_LANE) {
      throw new Error("Managed Pi connection lane identity mismatch");
    }
  } else if (["0.0.0.0", "::", "[::]"].includes(host)) host = "127.0.0.1";
  if (host.includes(":") && !host.startsWith("[")) host = `[${host}]`;

  return `http://${host}:${port}`;
}

function resolveJackTarget() {
  const config = loadConfig();
  if (MANAGED_LOCAL && !config.runtimeId) {
    throw new Error("Managed Pi connection requires an explicit Jack runtime");
  }
  if (config.runtimeId) {
    return {
      url: runtimeUrlFromRegistry(config.runtimeId, config.runtimeRegistryDir),
      token: config.token,
      expectedRuntimeId: config.runtimeId,
    };
  }
  return {
    url: String(config.url || DEFAULT_JACK_URL),
    token: config.token,
    expectedRuntimeId: null,
  };
}

function authHeaders(token) {
  const headers = {};
  if (token) headers.Authorization = `Bearer ${token}`;
  return headers;
}

async function fetchJson(url, token, timeoutMs = 5000) {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const response = await fetch(url, {
      signal: controller.signal,
      headers: authHeaders(token),
      ...(MANAGED_LOCAL ? { redirect: "error" } : {}),
    });
    if (!response.ok) {
      const error = new Error(`Jack Kernel HTTP status ${response.status}: ${await response.text()}`);
      error.status = response.status;
      throw error;
    }
    return await response.json();
  } finally {
    clearTimeout(timeoutId);
  }
}

async function postJson(url, token, payload, timeoutMs = 5000) {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const response = await fetch(url, {
      method: "POST",
      signal: controller.signal,
      headers: {
        "Content-Type": "application/json",
        ...authHeaders(token),
      },
      body: JSON.stringify(payload),
      ...(MANAGED_LOCAL ? { redirect: "error" } : {}),
    });
    if (!response.ok) {
      throw new Error(`Jack Kernel HTTP status ${response.status}: ${await response.text()}`);
    }
    return await response.json();
  } finally {
    clearTimeout(timeoutId);
  }
}

async function verifyRuntimeIdentity(url, token, expectedRuntimeId) {
  const root = String(url || DEFAULT_JACK_URL).replace(/\/+$/, "").replace(/\/v1$/, "");
  let health;
  try {
    health = await fetchJson(`${root}/jack/runtime-identity`, token);
  } catch (error) {
    // Only an absent endpoint permits legacy compatibility. Authentication
    // failures and malformed identity responses must remain failures.
    if (error?.status !== 404) throw error;
    health = await fetchJson(`${root}/health`, token);
  }
  if (MANAGED_LOCAL && (health?.name !== "Jack Kernel" ||
      (MANAGED_LANE && String(health?.lane_id || "") !== MANAGED_LANE))) {
    throw new Error("Managed Pi connection received unexpected Jack identity");
  }
  const actualRuntimeId = String(health?.runtime_id || "");
  if (!actualRuntimeId) {
    throw new Error("Jack runtime did not report runtime_id");
  }
  if (expectedRuntimeId && actualRuntimeId !== expectedRuntimeId) {
    throw new Error(
      `Jack runtime identity mismatch: expected ${expectedRuntimeId}, got ${actualRuntimeId || "unknown"}`
    );
  }
  return health;
}

// Pi's reasoning capability describes whether the active Jack cognition program
// uses native thinking. It is NOT the user-selected Pi thinking level: Jack's
// host-owned stage profiles continue to control actual inference effort.
function runtimeSupportsNativeThinking(health) {
  const identity = health?.runtime_identity;
  const stages = identity?.stage_controls;
  const flow = identity?.flow;
  if (Array.isArray(flow) && flow.length > 0 && stages && typeof stages === "object") {
    return flow.some((key) => stages[key]?.thinking === true);
  }

  // Compatibility with earlier Jack runtimes that expose only the display
  // label. Do not mistake the Agentic or native Medium/X-High modes for Off.
  const level = String(health?.reasoning_level || "").trim().toLowerCase();
  return level !== "" && level !== "off" && level !== "no reasoning";
}

// Pi hides xhigh/max unless each level is explicitly advertised by the model.
// Advertise xhigh only when a Jack-owned active stage actually uses xhigh.
// Jack has no distinct per-stage "max" effort, so do not advertise max.
function runtimeThinkingLevelMap(health) {
  const identity = health?.runtime_identity;
  const stages = identity?.stage_controls;
  const flow = identity?.flow;
  if (!Array.isArray(flow) || !stages || typeof stages !== "object") return {};
  const xhigh = flow.some((key) => {
    const stage = stages[key];
    return stage?.thinking === true &&
      String(stage?.reasoning_effort || "").trim().toLowerCase() === "xhigh";
  });
  return xhigh ? { xhigh: "xhigh" } : {};
}

async function fetchJackModels(url, token, health) {
  const root = String(url || DEFAULT_JACK_URL).replace(/\/+$/, "").replace(/\/v1$/, "");
  let models;
  try {
    const payload = await fetchJson(`${root}/api/v1/models`, token);
    models = Array.isArray(payload?.models) ? payload.models : [];
  } catch (error) {
    if (![404, 503].includes(error?.status)) throw error;
    // Ordinary OpenAI-compatible discovery is valid independently of the
    // LM Studio-shaped metadata route. Never invent context capacity.
    const payload = await fetchJson(`${root}/v1/models`, token);
    models = (Array.isArray(payload?.data) ? payload.data : []).map(model => ({
      key: model.id,
      display_name: model.display_name || model.id,
      max_context_length: model.context_length || model.context_window ||
        model.contextWindow || model.max_context_length || model.max_model_len,
      capabilities: model.capabilities,
    }));
  }
  return models.map((model) => {
    const loadedContext = Number(model?.loaded_instances?.[0]?.config?.context_length || 0);
    const maxContext = Number(model?.max_context_length || 0);
    const policy = health?.runtime_identity?.context_policy;
    const configuredContext = policy?.context_length_source === "configured" &&
      typeof health?.virtual_model === "string" && model?.key === health.virtual_model &&
      Number.isSafeInteger(policy?.context_length) && policy.context_length > 0
      ? policy.context_length : 0;
    const contextWindow = loadedContext > 0 ? loadedContext
      : maxContext > 0 ? maxContext : configuredContext;
    if (!(Number.isSafeInteger(contextWindow) && contextWindow > 0)) {
      throw new Error(`Jack model ${model?.key || "unknown"} did not advertise a usable context length. Configure Backend context length in Jack or load a backend model with verified context metadata.`);
    }
    return {
      id: model.key,
      name: model.display_name || model.key,
      reasoning: runtimeSupportsNativeThinking(health),
      thinkingLevelMap: runtimeThinkingLevelMap(health),
      compat: { supportsDeveloperRole: false, supportsReasoningEffort: false },
      input: model?.capabilities?.vision === true ? ["text", "image"] : ["text"],
      cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 },
      contextWindow,
      // Pi maxTokens is an output allowance, not a context capacity.
      // Jack retains authority over actual stage generation limits.
      maxTokens: Math.min(contextWindow, PI_DEFAULT_MAX_TOKENS),
    };
  });
}

// Pi's Chat Completions adapter lifts the images from a contiguous tool-result
// batch into a synthetic user message. Recover the original tool ownership
// using the session's actual ToolResultMessage data, not the heading alone.
// Never consume a genuine user message or guess at an unmatched image.
export function restoreToolResultImages(messages, results) {
  if (!Array.isArray(messages) || !results || !results.size) return messages;
  let changed = false;
  const output = [];
  for (let i = 0; i < messages.length; i++) {
    const message = messages[i];
    if (message?.role !== "tool") {
      output.push(message);
      continue;
    }
    const batch = [message];
    while (messages[i + 1]?.role === "tool") batch.push(messages[++i]);
    const attachment = messages[i + 1];
    const content = attachment?.content;
    if (attachment?.role !== "user" || !Array.isArray(content) ||
        content.length < 2 || content[0]?.type !== "text" ||
        content[0]?.text !== "Attached image(s) from tool result:" ||
        !content.slice(1).every(block => block?.type === "image_url" &&
          typeof block.image_url?.url === "string")) {
      output.push(...batch);
      continue;
    }
    const expected = batch.map(tool => results.get(String(tool.tool_call_id || "")));
    // Every returned result must be accounted for, including text-only
    // siblings. One source image is one attachment block, in source order.
    if (expected.some(result => !Array.isArray(result)) ||
        batch.some(tool => typeof tool.content !== "string")) {
      output.push(...batch);
      continue;
    }
    const urls = expected.flatMap(parts => parts.filter(block => block?.type === "image")
      .map(block => typeof block.mimeType === "string" && typeof block.data === "string"
        ? `data:${block.mimeType};base64,${block.data}` : null));
    const images = content.slice(1);
    if (!urls.length || urls.length !== images.length ||
        urls.some((url, index) => url === null || url !== images[index].image_url.url)) {
      output.push(...batch);
      continue;
    }
    let offset = 0;
    for (let j = 0; j < batch.length; j++) {
      const count = expected[j].filter(block => block?.type === "image").length;
      output.push(count ? { ...batch[j], content: [
        { type: "text", text: batch[j].content },
        ...images.slice(offset, offset + count),
      ] } : batch[j]);
      offset += count;
    }
    i++; // consume only the verified synthetic attachment; later U stays U
    changed = true;
  }
  return changed ? output : messages;
}

// An exact caller-owned replay is the source, not a search of the user's
// session files. Keep existing string references only, without another copy.
// Ambiguous IDs remain unusable even when their payload happens to match.
export function indexReplayRecall(messages) {
  const index = new Map();
  if (!Array.isArray(messages)) return index;
  for (const message of messages) {
    if (message?.role !== "tool" || typeof message.tool_call_id !== "string" ||
        !message.tool_call_id || typeof message.content !== "string") continue;
    const id = message.tool_call_id;
    if (index.has(id)) index.set(id, null);
    else index.set(id, message.content);
  }
  return index;
}

export function exactReplayRecall(index, params) {
  if (!index || !params || typeof params !== "object" ||
      Object.keys(params).length !== 2 ||
      typeof params.tool_call_id !== "string" || !params.tool_call_id ||
      typeof params.sha256 !== "string" || !/^[0-9a-f]{64}$/.test(params.sha256)) return null;
  const content = index.get(params.tool_call_id);
  if (typeof content !== "string" ||
      crypto.createHash("sha256").update(content, "utf8").digest("hex") !== params.sha256) return null;
  return content;
}

export default async function (pi) {
  let activeRuntimeBinding = null;
  // Passive outcome ownership survives transient verification loss only.
  // A positively verified different binding rotates this identity; it is
  // never used to admit execution or restore active authority.
  let outcomeObservationBinding = null;
  let managedProviderReady = false;
  let nativeInspectionEnabled = false;
  let metadataRegistered = false;
  let metadataBinding = null;
  let recallRegistered = false;
  let recallBinding = null;
  let recallReplay = null;
  const clearRecallReplay = () => { recallReplay = null; };
  pi.on("agent_start", clearRecallReplay);
  pi.on("agent_end", clearRecallReplay);
  pi.on("session_shutdown", clearRecallReplay);
  const activatedInspectionTools = new Set();
  let nativeInspectionSelectionChanged = false;
  // Unshared, high-entropy capability; rotate on every Pi session change.
  let tasSessionId = null;
  let tasSessionCapability = null;

  let providerRefresh = null;
  function syncProvider() {
    if (!providerRefresh) {
      providerRefresh = refreshProvider().finally(() => { providerRefresh = null; });
    }
    return providerRefresh;
  }

  // Only a verified managed local Inspector may expose the existing guarded
  // metadata service. No second filesystem implementation or shell access.
  async function syncInspectorMetadata(identity, binding) {
    metadataBinding = null;
    if (!MANAGED_LOCAL || identity?.reasoning_profile !== "inspector" ||
        identity?.inspector_local_mcp !== true || !binding ||
        typeof pi.registerTool !== "function" || typeof pi.getAllTools !== "function") return;
    if (metadataRegistered) {
      metadataBinding = binding;
      return;
    }
    if ((pi.getAllTools() || []).some(entry => entry?.name === INSPECTOR_METADATA_TOOL)) return;
    const endpoint = binding.root + "/jack/inspector/mcp";
    const reply = await postJson(endpoint, binding.token, {
      jsonrpc: "2.0", id: 1, method: "tools/list",
    });
    const matches = (reply?.result?.tools || []).filter(tool => tool?.name === "file_metadata");
    if (matches.length !== 1) return;
    const definition = matches[0];
    const schema = definition.inputSchema;
    // Keep the server's exact fixed path-only contract, not a generic MCP proxy.
    if (schema?.type !== "object" || schema?.additionalProperties !== false ||
        JSON.stringify(schema.required) !== '["path"]' ||
        Object.keys(schema.properties || {}).length !== 1 ||
        schema.properties?.path?.type !== "string") return;
    pi.registerTool({
      name: INSPECTOR_METADATA_TOOL,
      label: "File metadata",
      description: "Inspect file or directory type, size, attributes and filesystem timestamps (creation time where supported). Does not read file contents.",
      parameters: schema,
      defaultActive: false,
      async execute(toolCallId, params, signal, onUpdate, ctx) {
        if (providerRefresh) await providerRefresh;
        const selected = metadataBinding;
        if (!selected || selected !== activeRuntimeBinding ||
            String(ctx?.model?.provider || "") !== PROVIDER_NAME || signal?.aborted ||
            typeof params?.path !== "string" || !params.path ||
            Object.keys(params).length !== 1) {
          throw new Error("Jack metadata inspection is unavailable for this session.");
        }
        let response;
        try {
          response = await postJson(selected.root + "/jack/inspector/mcp", selected.token, {
            jsonrpc: "2.0", id: String(toolCallId), method: "tools/call",
            params: {name: "file_metadata", arguments: {path: params.path}},
          });
        } catch {
          throw new Error("Jack metadata inspection failed; report the limitation or correct the authorized path.");
        }
        if (signal?.aborted || selected !== metadataBinding || selected !== activeRuntimeBinding ||
            response?.id !== String(toolCallId) || response?.result?.isError ||
            !Array.isArray(response?.result?.content) ||
            !response.result.content.every(block => block?.type === "text" && typeof block.text === "string")) {
          throw new Error("Jack metadata inspection was not authorized or could not be completed.");
        }
        return {content: response.result.content, details: {}};
      },
    });
    metadataRegistered = true;
    metadataBinding = binding;
  }

  function syncReplayRecall(identity, binding) {
    recallBinding = null;
    if (!MANAGED_LOCAL || identity?.historical_evidence_replay_recall !== true ||
        !binding?.token || typeof pi.registerTool !== "function" ||
        typeof pi.getAllTools !== "function") return;
    if (recallRegistered) {
      recallBinding = binding;
      return;
    }
    if ((pi.getAllTools() || []).some(entry => entry?.name === REPLAY_RECALL_TOOL)) return;
    pi.registerTool({
      name: REPLAY_RECALL_TOOL,
      label: "Recall exact historical tool result",
      description: "Retrieve exact text already supplied by this session, using tool_call_id and sha256 from a Jack historical evidence receipt. Historical evidence is not current filesystem state. Does not execute the original operation or access files.",
      parameters: {type: "object", additionalProperties: false,
        properties: {tool_call_id: {type: "string"}, sha256: {type: "string"}},
        required: ["tool_call_id", "sha256"]},
      defaultActive: false,
      async execute(_callId, params, signal, _onUpdate, ctx) {
        if (providerRefresh) await providerRefresh;
        const selected = recallBinding;
        const session = String(ctx?.sessionManager?.getSessionId?.() || "");
        const source = recallReplay;
        if (!selected || selected !== activeRuntimeBinding || !source ||
            source.binding !== outcomeObservationBinding || !session || source.session !== session ||
            String(ctx?.model?.provider || "") !== PROVIDER_NAME || signal?.aborted) {
          throw new Error("Historical evidence is unavailable for this session. Preserve uncertainty; do not repeat a completed effect.");
        }
        const content = exactReplayRecall(source.index, params);
        if (content === null) {
          throw new Error("No exact matching result remains in this session's replay. Do not substitute current file contents for historical evidence.");
        }
        return {content: [{type: "text", text: content}], details: {historicalEvidence: true}};
      },
    });
    recallRegistered = true;
    recallBinding = binding;
  }

  async function refreshProvider() {
    metadataBinding = null;
    recallBinding = null;
    let verifiedSameBinding = false;
    if (MANAGED_LOCAL) managedProviderReady = false;
    try {
      const { url, token, expectedRuntimeId } = resolveJackTarget();
      const root = String(url || DEFAULT_JACK_URL).replace(/\/+$/, "").replace(/\/v1$/, "");
      // A changed target or credential cannot inherit the old binding.
      if (activeRuntimeBinding && (activeRuntimeBinding.root !== root ||
          activeRuntimeBinding.token !== token ||
          (expectedRuntimeId && activeRuntimeBinding.runtimeId !== expectedRuntimeId))) {
        activeRuntimeBinding = null;
      }
      const health = await verifyRuntimeIdentity(url, token, expectedRuntimeId);
      const identity = health?.runtime_identity;
      // Use only the actual authenticated cognitive flow, never a profile
      // name or thinking setting. Jack still projects tools per stage.
      nativeInspectionEnabled = Array.isArray(identity?.flow) &&
        identity.flow.some(stage => typeof stage === "string" &&
          identity.stage_controls?.[stage]?.allow_tools === true);
      const runtimeId = String(health?.runtime_id || "");
      const laneId = String(health?.lane_id || "");
      if (!laneId) {
        throw new Error("Jack runtime did not report lane_id");
      }
      verifiedSameBinding = Boolean(activeRuntimeBinding &&
        activeRuntimeBinding.runtimeId === runtimeId && activeRuntimeBinding.laneId === laneId);
      if (!verifiedSameBinding) activeRuntimeBinding = { root, token, runtimeId, laneId };
      if (!sameObservedRuntime(outcomeObservationBinding, activeRuntimeBinding)) {
        clearRecallReplay();
        outcomeObservationBinding = activeRuntimeBinding;
      }
      // Optional model metadata must not retire independently reverified authority.
      verifiedSameBinding = true;
      try {
        await syncInspectorMetadata(identity, activeRuntimeBinding);
      } catch {
        metadataBinding = null;
        console.error("[jack-kernel] Guarded Inspector metadata capability unavailable.");
      }
      try {
        syncReplayRecall(identity, activeRuntimeBinding);
      } catch {
        recallBinding = null;
        console.error("[jack-kernel] Historical evidence recall capability unavailable.");
      }
      const models = await fetchJackModels(url, token, health);
      if (!models.length) return;
      const provider = {
        baseUrl: `${root}/v1/`,
        api: "openai-completions",
        apiKey: token || "jack-kernel",
        models,
      };
      pi.registerProvider(PROVIDER_NAME, provider);
      if (MANAGED_LOCAL) managedProviderReady = true;
    } catch (error) {
      if (!verifiedSameBinding) {
        activeRuntimeBinding = null;
        nativeInspectionEnabled = false;
      }
      if (MANAGED_LOCAL) {
        console.error("[jack-kernel] Managed runtime or model metadata unavailable.");
      } else {
        console.error("[jack-kernel] Context/model sync skipped:", error);
      }
    }
  }

  await syncProvider();

  // A clean managed session must never present a different provider as
  // Jack. The input hook handles a user prompt before starting cognition.
  // This is a cooperating-agent safeguard, not an OS sandbox or a claim
  // that arbitrary user commands or malicious extensions are contained.
  if (MANAGED_LOCAL) {
    // Pi chains input transforms and stops on "handled". The cooperating
    // control bridge must leave its exact wire marker intact until this
    // guard has decided, regardless of extension hook order.
    const unsubscribeGuard = pi.events?.on?.("jack:managed-input-guard-query", request => {
      request?.claim?.();
    });
    pi.on("session_shutdown", () => {
      if (typeof unsubscribeGuard === "function") unsubscribeGuard();
    });
    pi.on("input", async (event, ctx) => {
      let allowed = false;
      if (String(ctx?.model?.provider || "") === PROVIDER_NAME) {
        await syncProvider();
        allowed = Boolean(activeRuntimeBinding && managedProviderReady);
      }
      const message = "Managed Jack connection unavailable or a different provider is selected. Reconnect or select Jack before submitting a prompt.";
      let bridgeResult;
      if (event?.source === "extension") {
        // Local synchronous host-to-host notification, not a model message.
        // The bridge alone matches and consumes its privately owned dispatch.
        pi.events?.emit?.("jack:managed-input-decision", {
          event, ctx, allowed, reason: allowed ? undefined : message,
          respond(result) { bridgeResult = result; },
        });
      }
      if (allowed) return bridgeResult ?? { action: "continue" };
      if (ctx?.hasUI) ctx.ui.notify(message, "warning");
      else console.error("[jack-kernel] " + message);
      return { action: "handled" };
    });
  }

  // Pi extensions may override built-in "edit" under the same name.
  // Never block by tool name alone: only a POSITIVE, exact Pi-origin match
  // to the native implementation authorizes hiding or denying it.
  const NATIVE_EDIT_ALTERNATIVE =
    "Pi's built-in edit tool is disabled by Jack. Read the existing file, use " +
    "the available write tool to save the complete updated contents or another " +
    "authorized patch/script tool, then read the file back to verify. Do not " +
    "retry Pi's built-in edit. Third-party replacement edit tools are allowed.";
  let editHiddenByJack = false;
  // Native edit is available by default when selected by Pi. Retain the
  // previous operator switch as an explicit opt-out, not an authority grant.
  const nativeEditEnabled = () => process.env.JACK_PI_NATIVE_EDIT_EXPERIMENT !== "0";
  function nativeToolOrigin(name) {
    if (typeof pi.getAllTools !== "function") return "unknown";
    try {
      const registered = pi.getAllTools();
      if (!Array.isArray(registered)) return "unknown";
      const matches = registered.filter((entry) => entry?.name === name);
      if (matches.length === 0) return "absent";
      // Ambiguous registrations or unknown sources must NOT cause false
      // blocking of a custom/SDK edit override.
      if (matches.length !== 1) return "unknown";
      const source = matches[0]?.sourceInfo?.source;
      const rawPath = matches[0]?.sourceInfo?.path;
      const sourcePath = String(rawPath || "").replace(/^<|>$/g, "");
      return source === "builtin" && sourcePath === "builtin:" + name
        ? "builtin"
        : "other";
    } catch {
      // Failed introspection must never be used to ban third-party tools.
    }
    return "unknown";
  }

  const editToolOrigin = () => nativeToolOrigin("edit");

  function syncNativeEditGuidance(event, ctx) {
    // Native-only: never impose this instruction on third-party/SDK editors.
    const shouldGuide =
      String(ctx?.model?.provider || "") === PROVIDER_NAME &&
      editToolOrigin() === "builtin" && !nativeEditEnabled();
    const guidelines = event?.systemPromptOptions?.promptGuidelines;
    if (Array.isArray(guidelines)) {
      const next = guidelines.filter((line) => line !== NATIVE_EDIT_ALTERNATIVE);
      if (shouldGuide) next.push(NATIVE_EDIT_ALTERNATIVE);
      guidelines.splice(0, guidelines.length, ...next);
    }
    // Pi's before_agent_start prompt is already constructed when this event
    // fires. Mutating promptGuidelines alone may not change its actual text.
    // Return the explicit replacement prompt through Pi's documented hook.
    if (shouldGuide && typeof event?.systemPrompt === "string" &&
        !event.systemPrompt.includes(NATIVE_EDIT_ALTERNATIVE)) {
      return { systemPrompt: event.systemPrompt + "\n\n" + NATIVE_EDIT_ALTERNATIVE };
    }
    return undefined;
  }

  function reconcileEditToolAvailability(ctx) {
    const provider = String(ctx?.model?.provider || "");
    if (!provider || typeof pi.getActiveTools !== "function" ||
        typeof pi.setActiveTools !== "function") return;
    const active = pi.getActiveTools();
    if (!Array.isArray(active)) return;
    const origin = editToolOrigin();
    if (provider === PROVIDER_NAME && !nativeEditEnabled()) {
      if (origin === "builtin" && active.includes("edit")) {
        pi.setActiveTools(active.filter((name) => name !== "edit"));
        editHiddenByJack = true;
      } else if (origin !== "builtin" && editHiddenByJack) {
        // Restore only the availability Jack previously suppressed.
        // SDK, extension and unknown-origin editors must not be blocked.
        if (origin !== "absent" && !active.includes("edit")) {
          pi.setActiveTools([...active, "edit"]);
        }
        editHiddenByJack = false;
      }
    } else if (editHiddenByJack) {
      // Do not change other providers' tool selection permanently.
      if (origin !== "absent" && !active.includes("edit")) {
        pi.setActiveTools([...active, "edit"]);
      }
      editHiddenByJack = false;
    }
  }

  // Live out-of-band host telemetry appears in Pi's existing footer only.
  // It does not enter the conversation, add a model request or open a window.
  // Polling errors have no effect on model generation or execution.
  const TELEMETRY_STATUS_KEY = "jack-live";
  let telemetryTimer = null;
  let telemetryGeneration = 0;
  let telemetryBusy = false;
  let telemetryLastLine = null;

  function formatJackLive(snapshot) {
    const active = Array.isArray(snapshot?.requests) ? snapshot.requests : [];
    const request = active.find((item) => item?.backend_request_active) || active[0];
    const valid = (value) => Number.isSafeInteger(value) && value >= 0;
    const positive = (value) => valid(value) && value > 0 ? value : null;
    const live = request?.backend_request_active === true;
    const measurement = live ? request?.context_measurement : null;
    const previous = request || snapshot?.last_request;
    const historical = previous?.last_context_measurement || (!live ? previous?.context_measurement : null);
    const currentCapacity = measurement?.route_bound === true
      ? positive(measurement.capacity)
      : positive(snapshot?.working_context_length) || positive(snapshot?.context_length);
    const occupied = measurement?.occupied;
    const verifiedOccupancy = valid(occupied?.tokens)
      && ["native_active_sequence", "verified_no_eviction"].includes(occupied.source)
      && !(measurement.capacity_verified === true && currentCapacity !== null && occupied.tokens > currentCapacity);
    const formatCount = (label, n, cap) => `${label} ${n.toLocaleString()}/${cap === null ? "?" : cap.toLocaleString()}`;
    let ctx = "ctx unknown";
    if (snapshot?.telemetry_status !== "degraded") {
      if (verifiedOccupancy) {
        ctx = formatCount("ctx occupied", occupied.tokens, currentCapacity);
      } else if (live && valid(measurement?.total?.tokens ?? request?.backend_total_tokens)) {
        ctx = formatCount("tokens", measurement?.total?.tokens ?? request.backend_total_tokens, currentCapacity);
      } else if (live && valid(measurement?.input?.tokens ?? request?.backend_prompt_tokens)) {
        ctx = formatCount("input", measurement?.input?.tokens ?? request.backend_prompt_tokens, currentCapacity);
      } else if (valid(historical?.total?.tokens)) {
        ctx = formatCount("last tokens", historical.total.tokens, positive(historical.capacity));
      } else if (valid(historical?.input?.tokens)) {
        ctx = formatCount("last input", historical.input.tokens, positive(historical.capacity));
      } else if (valid(previous?.last_backend_total_tokens ?? (!live ? previous?.backend_total_tokens : null))) {
        ctx = formatCount("last tokens", previous.last_backend_total_tokens ?? previous.backend_total_tokens, null);
      } else if (valid(previous?.last_backend_prompt_tokens ?? (!live ? previous?.backend_prompt_tokens : null))) {
        ctx = formatCount("last input", previous.last_backend_prompt_tokens ?? previous.backend_prompt_tokens, null);
      } else {
        ctx = `ctx —/${currentCapacity === null ? "?" : currentCapacity.toLocaleString()}`;
      }
    }
    const phase = String(request?.backend_stream_phase || (request ? "waiting_backend" : "idle"));
    const phaseLabel = ({
      reasoning: "reasoning", content: "answer",
      tool_arguments: "tool args buffered", waiting_backend: "waiting on model",
      unrecognized_chunk: "unrecognized stream", idle: "idle",
    })[phase] || phase;
    const bytes = request?.backend_stream_bytes || {};
    const observed = ["reasoning", "content", "tool_arguments"]
      .map((key) => Number(bytes[key]) || 0);
    const totalBytes = observed.reduce((a, b) => a + b, 0);
    const silence = Number(request?.seconds_since_recognized_output);
    const silenceLabel = request && Number.isFinite(silence) && silence > 3
      ? ` · ${Math.floor(silence)}s without recognized output` : "";
    const stage = request?.stage || "Jack";
    const lifecycle = snapshot?.tool_lifecycle;
    const count = Number(lifecycle?.active_unconfirmed);
    const age = Number(lifecycle?.longest_unconfirmed_seconds);
    const observedTools = Number.isInteger(count) && count > 0
      ? ` · ${count} tool execution${count === 1 ? "" : "s"} unconfirmed${Number.isFinite(age) && age >= 0 ? ` (${Math.floor(age)}s longest)` : ""}`
      : "";
    return `Jack ${stage} · ${phaseLabel} · ${ctx} · ${totalBytes.toLocaleString()} stream bytes${silenceLabel}${observedTools}`;
  }

  async function updateJackTelemetry(ctx, generation) {
    if (generation !== telemetryGeneration || telemetryBusy || !ctx?.hasUI) return;
    const binding = activeRuntimeBinding;
    if (!binding) return;
    telemetryBusy = true;
    try {
      const snapshot = await fetchJson(`${binding.root}/jack/runtime/status`, binding.token, 1200);
      if (generation !== telemetryGeneration || binding !== activeRuntimeBinding) return;
      if (snapshot?.runtime_id !== binding.runtimeId) return;
      const line = formatJackLive(snapshot);
      if (line !== telemetryLastLine) {
        ctx.ui.setStatus(TELEMETRY_STATUS_KEY, line);
        telemetryLastLine = line;
      }
    } catch {
      // The dashboard is observational. No retries, exceptions or control
      // side effects are introduced into the agent's execution.
    } finally {
      telemetryBusy = false;
    }
  }

  function startJackTelemetry(ctx) {
    stopJackTelemetry(ctx);
    if (!ctx?.hasUI || String(ctx?.model?.provider || "") !== PROVIDER_NAME) return;
    const generation = telemetryGeneration;
    telemetryLastLine = "Jack · waiting on backend telemetry";
    ctx.ui.setStatus(TELEMETRY_STATUS_KEY, telemetryLastLine);
    void updateJackTelemetry(ctx, generation);
    telemetryTimer = setInterval(() => {
      void updateJackTelemetry(ctx, generation);
    }, 1500);
    telemetryTimer.unref?.();
  }

  function stopJackTelemetry(ctx) {
    telemetryGeneration += 1;
    if (telemetryTimer !== null) {
      clearInterval(telemetryTimer);
      telemetryTimer = null;
    }
    telemetryLastLine = null;
    if (ctx?.hasUI) ctx.ui.setStatus(TELEMETRY_STATUS_KEY, undefined);
  }

  pi.on("agent_start", (_event, ctx) => startJackTelemetry(ctx));
  pi.on("agent_end", (_event, ctx) => stopJackTelemetry(ctx));
  pi.on("session_shutdown", (_event, ctx) => stopJackTelemetry(ctx));

  // Universal Jack lifecycle protocol; Pi is one best-effort reporting adapter.
  // Never delay tool execution, alter its outcome, or infer failure from silence.
  // Retain positive START ownership in the existing bounded observation
  // cache, including after END, so late/duplicate reports cannot be
  // relabeled under a replacement runtime binding.
  const lifecycleCallObservations = new Map();
  const lifecycleInFlight = new Set();
  const LIFECYCLE_MAX_IN_FLIGHT_REPORTS = 24;
  function lifecycleCallKey(owner, callId) {
    return JSON.stringify([owner, callId]);
  }
  function sameObservedRuntime(previous, current) {
    // Passive observations follow the exact reverified logical binding,
    // not object identity after a transient health failure. Not admission.
    return !!previous && !!current &&
      previous.root === current.root && previous.token === current.token &&
      previous.runtimeId === current.runtimeId && previous.laneId === current.laneId;
  }
  function reportToolLifecycle(event, ctx, kind) {
    const binding = activeRuntimeBinding;
    if (!binding || String(ctx?.model?.provider || "") !== PROVIDER_NAME) return;
    const owner = String(ctx?.sessionManager?.getSessionId?.() || "");
    const callId = String(event?.toolCallId || "");
    if (!owner || !callId) return;
    const key = lifecycleCallKey(owner, callId);
    const now = Date.now();
    let observation = lifecycleCallObservations.get(key);
    if (kind === "START") {
      observation = { binding, progressAt: 0 };
      lifecycleCallObservations.delete(key);
      lifecycleCallObservations.set(key, observation);
    } else {
      // Do not send old execution telemetry to a replacement runtime or
      // reuse the old runtime's credentials. Native result delivery is
      // independent and remains available to the harness.
      if (observation?.binding && !sameObservedRuntime(observation.binding, binding)) return;
      if (kind === "PROGRESS") {
        if (now - (observation?.progressAt || 0) < 5000) return;
        if (!observation) {
          // Progress alone does not prove START ownership.
          observation = { binding: null, progressAt: 0 };
          lifecycleCallObservations.set(key, observation);
        }
        observation.progressAt = now;
      } else if (kind === "END" && observation) {
        if (observation.binding) observation.progressAt = 0;
        else lifecycleCallObservations.delete(key);
      }
    }
    if (lifecycleCallObservations.size > 512) {
      lifecycleCallObservations.delete(lifecycleCallObservations.keys().next().value);
    }
    if (lifecycleInFlight.size >= LIFECYCLE_MAX_IN_FLIGHT_REPORTS) return;
    const observed = kind === "END"
      ? (event?.isError === true ? "ERROR_REPORTED"
          : event?.isError === false ? "SUCCESS_REPORTED" : "UNKNOWN")
      : undefined;
    const body = {
      runtime_id: binding.runtimeId,
      lane_id: binding.laneId,
      adapter: "pi",
      owner,
      call_id: callId,
      event: kind,
      ...(kind === "END" ? { outcome: observed } : {}),
      ...(kind === "START" ? { capabilities: {
        start_end: true, progress: true,
        bounded_return: false, cancellation: false, detached_jobs: false,
      } } : {}),
    };
    const pending = postJson(`${binding.root}/jack/tool-lifecycle/observe`, binding.token, body, 1200);
    lifecycleInFlight.add(pending);
    void pending.catch(() => {
      // Telemetry loss must never alter executor behavior or tool outcomes.
    }).finally(() => lifecycleInFlight.delete(pending));
  }
  pi.on("tool_execution_start", (event, ctx) => reportToolLifecycle(event, ctx, "START"));
  pi.on("tool_execution_update", (event, ctx) => reportToolLifecycle(event, ctx, "PROGRESS"));
  pi.on("tool_execution_end", (event, ctx) => reportToolLifecycle(event, ctx, "END"));

  // Pi's executor knows both FAILED and SUCCESS. Preserve the existing
  // failure contract and send explicit successful receipts as well, so the
  // universal 25-failure ceiling resets only on actual executor success.
  // Both are observational and bound to tool-call ID and Pi session.
  const failedToolCalls = new Map();
  const successfulToolCalls = new Map();
  // Current live results complement persisted session history (which may not
  // yet have flushed when Pi starts the next provider request).
  const liveToolResultContent = new Map();
  pi.on("agent_start", () => liveToolResultContent.clear());
  pi.on("agent_end", () => liveToolResultContent.clear());
  pi.on("session_shutdown", () => liveToolResultContent.clear());
  // Exact, admitted native-origin invocations only. Classifications are
  // advisory executor reports, never security authority or success evidence.
  const nativeEditAdmissions = new Map();
  const nativeEditMatchFailures = new Map();
  function clearNativeEditReports() {
    nativeEditAdmissions.clear();
    nativeEditMatchFailures.clear();
  }
  pi.on("agent_start", clearNativeEditReports);
  pi.on("agent_end", clearNativeEditReports);
  pi.on("session_shutdown", clearNativeEditReports);
  function nativeEditMismatch(event, admission) {
    if (event?.isError !== true || event?.toolName !== "edit") return false;
    const content = event?.result?.content;
    if (!Array.isArray(content) || content.length !== 1 ||
        content[0]?.type !== "text" || typeof content[0]?.text !== "string") return false;
    const text = content[0].text;
    const target = admission.path;
    if (text === "Could not find the exact text in " + target +
        ". The old text must match exactly including all whitespace and newlines.") return true;
    const multi = /^Could not find edits\[(\d+)\] in /.exec(text);
    return !!multi && text === multi[0] + target +
        ". The oldText must match exactly including all whitespace and newlines.";
  }
  let outcomeSessionId = null;
  let outcomeRuntimeBinding = null;
  pi.on("tool_execution_end", (event, ctx) => {
    if (!activeRuntimeBinding || String(ctx?.model?.provider || "") !== PROVIDER_NAME) return;
    const callId = String(event?.toolCallId || "");
    const sessionId = String(ctx?.sessionManager?.getSessionId?.() || "");
    if (!callId || !sessionId) return;
    const observedStart = lifecycleCallObservations.get(lifecycleCallKey(sessionId, callId));
    if (observedStart?.binding && !sameObservedRuntime(observedStart.binding, activeRuntimeBinding)) {
      // An observed old START is not an outcome for the new binding.
      // Do not enrich the next provider request with stale outcome flags
      // or live media. The native result itself is not suppressed.
      return;
    }
    if (outcomeSessionId !== sessionId || outcomeRuntimeBinding !== outcomeObservationBinding) {
      failedToolCalls.clear();
      successfulToolCalls.clear();
      liveToolResultContent.clear();
      outcomeSessionId = sessionId;
      outcomeRuntimeBinding = outcomeObservationBinding;
    }
    if (Array.isArray(event?.result?.content)) {
      // Keep only the image blocks needed for provenance, not another copy of
      // large text evidence. An empty array still accounts for a text-only sibling.
      liveToolResultContent.set(callId, event.result.content.filter(block => block?.type === "image"));
    }
    const admittedEdit = nativeEditAdmissions.get(callId);
    nativeEditAdmissions.delete(callId);
    nativeEditMatchFailures.delete(callId);
    if (admittedEdit && admittedEdit.binding === activeRuntimeBinding &&
        admittedEdit.session === sessionId && nativeEditEnabled() &&
        editToolOrigin() === "builtin" && nativeEditMismatch(event, admittedEdit)) {
      nativeEditMatchFailures.set(callId, admittedEdit);
      while (nativeEditMatchFailures.size > 128) {
        nativeEditMatchFailures.delete(nativeEditMatchFailures.keys().next().value);
      }
    }
    if (event?.isError === true) {
      successfulToolCalls.delete(callId);
      failedToolCalls.delete(callId);
      failedToolCalls.set(callId, sessionId);
    } else if (event?.isError === false) {
      failedToolCalls.delete(callId);
      successfulToolCalls.delete(callId);
      successfulToolCalls.set(callId, sessionId);
    } else {
      failedToolCalls.delete(callId);
      successfulToolCalls.delete(callId);
    }
    while (failedToolCalls.size > 128) {
      failedToolCalls.delete(failedToolCalls.keys().next().value);
    }
    while (successfulToolCalls.size > 128) {
      successfulToolCalls.delete(successfulToolCalls.keys().next().value);
    }
  });

  pi.on("before_provider_request", (event, ctx) => {
    if (String(ctx?.model?.provider || "") !== PROVIDER_NAME) return;
    const sessionId = String(ctx?.sessionManager?.getSessionId?.() || "");
    if (!sessionId || !activeRuntimeBinding) return;
    const payload = event?.payload;
    if (!payload || typeof payload !== "object" || !Array.isArray(payload.messages)) return;
    const sameOutcomeOwner = sessionId === outcomeSessionId &&
      outcomeRuntimeBinding === outcomeObservationBinding;
    let sourceMessages = payload.messages;
    // Only inspect native session provenance for a potential split media
    // envelope. No full-history processing on the normal text-only path.
    if (sourceMessages.some(message => message?.role === "user" &&
        Array.isArray(message.content) && message.content[0]?.text === "Attached image(s) from tool result:")) {
      const results = new Map();
      try {
        for (const entry of ctx.sessionManager?.getBranch?.() || []) {
          const message = entry?.message;
          if (message?.role === "toolResult" && Array.isArray(message.content)) {
            results.set(String(message.toolCallId || ""), message.content);
          }
        }
      } catch {
        // Live events can still establish exact image provenance.
      }
      if (sameOutcomeOwner) {
        for (const [id, content] of liveToolResultContent) results.set(id, content);
      }
      sourceMessages = restoreToolResultImages(sourceMessages, results);
    }
    let tagged = sourceMessages !== payload.messages;
    const messages = sourceMessages.map((message) => {
      if (!sameOutcomeOwner || message?.role !== "tool") return message;
      const id = String(message.tool_call_id || "");
      if (!id) return message;
      if (failedToolCalls.get(id) === sessionId) {
        tagged = true;
        const nativeFailure = nativeEditMatchFailures.get(id);
        return { ...message, is_error: true,
          ...(nativeFailure?.session === sessionId && nativeFailure.binding === activeRuntimeBinding &&
              nativeEditEnabled() && editToolOrigin() === "builtin"
              ? { jack_native_edit_match_failure: true } : {}) };
      }
      if (successfulToolCalls.get(id) === sessionId) {
        tagged = true;
        return { ...message, is_error: false };
      }
      return message;
    });
    if (recallRegistered && recallBinding && recallBinding === activeRuntimeBinding) {
      const incoming = indexReplayRecall(messages);
      if (!recallReplay || recallReplay.binding !== outcomeObservationBinding || recallReplay.session !== sessionId) {
        recallReplay = {binding: outcomeObservationBinding, session: sessionId, index: incoming};
      } else {
        // A tool continuation can omit earlier replay. Retain this active
        // task's originally supplied evidence, but never accept substitution.
        for (const [id, content] of incoming) {
          if (!recallReplay.index.has(id)) recallReplay.index.set(id, content);
          else if (recallReplay.index.get(id) !== content) recallReplay.index.set(id, null);
        }
      }
    }
    // A transient verification failure must not erase active-task evidence.
    // Actual recall still requires current verified authority, and a positively
    // different binding or task/session termination clears these references.
    if (tagged) return { ...payload, messages };
    return undefined;
  });

  pi.on("before_provider_headers", async (event, ctx) => {
    if (providerRefresh) await providerRefresh;
    const binding = activeRuntimeBinding;
    if (!binding || String(ctx?.model?.provider || "") !== PROVIDER_NAME) {
      return;
    }

    // An absent executor cwd must not be advertised as an empty or guessed
    // path. Omit the entire optional admission metadata group in that case.
    const cwd = typeof ctx?.cwd === "string" ? ctx.cwd : "";
    if (cwd.trim()) {
      event.headers["X-Jack-Executor-Admission-Version"] =
        String(EXECUTOR_ADMISSION_PROTOCOL_VERSION);
      event.headers["X-Jack-Executor-Runtime-Id"] = binding.runtimeId;
      event.headers["X-Jack-Executor-Lane-Id"] = binding.laneId;
      event.headers["X-Jack-Executor-Cwd"] = cwd;
      event.headers["X-Jack-Executor-Platform"] = process.platform;
      event.headers["X-Jack-Executor-Adapter"] = "pi";
    }

    const currentSessionId = String(ctx?.sessionManager?.getSessionId?.() || "");
    if (currentSessionId) {
      if (currentSessionId !== tasSessionId || !tasSessionCapability) {
        tasSessionId = currentSessionId;
        tasSessionCapability = crypto.randomBytes(32).toString("hex");
      }
      event.headers["X-Jack-TAS-Session-Capability"] = tasSessionCapability;
    } else {
      // Never reuse a capability when Pi cannot establish its current session.
      tasSessionId = null;
      tasSessionCapability = null;
    }
  });

  pi.on("tool_call", async (event, ctx) => {
    if (String(ctx?.model?.provider || "") !== PROVIDER_NAME) {
      return MANAGED_LOCAL ? { block: true, reason: "This managed session is not connected to Jack." } : undefined;
    }

    const toolName = String(event?.toolName || "");
    if (toolName === REPLAY_RECALL_TOOL && recallRegistered) {
      if (providerRefresh) await providerRefresh;
      if (!recallBinding || recallBinding !== activeRuntimeBinding) {
        return {block: true, reason: "Historical evidence recall is unavailable for this session."};
      }
    }
    if (toolName === INSPECTOR_METADATA_TOOL && metadataRegistered) {
      if (providerRefresh) await providerRefresh;
      if (!metadataBinding || metadataBinding !== activeRuntimeBinding) {
        return { block: true, reason: "Jack metadata inspection is unavailable for this session." };
      }
    }
    const nativeAtProposal = toolName === "edit" && nativeEditEnabled() &&
      editToolOrigin() === "builtin";
    if (toolName === "edit" && editToolOrigin() === "builtin" && !nativeEditEnabled()) {
      // Guard stale native calls even if a model still has an old declaration.
      // Never deny SDK, third-party or unidentifiable editors by name alone.
      return { block: true, reason: NATIVE_EDIT_ALTERNATIVE };
    }
    const commandDialect = COMMAND_DIALECT_BY_TOOL.get(toolName) || null;
    if (!STRUCTURED_PATH_TOOLS.has(toolName) && !commandDialect) {
      return undefined;
    }

    if (providerRefresh) await providerRefresh;
    const binding = activeRuntimeBinding;
    if (!binding) {
      return {
        block: true,
        reason: "Jack Restricted Paths / Workspace Lock executor admission is unavailable.",
      };
    }

    const callId = String(event?.toolCallId || "");
    try {
      const decision = await postJson(
        `${binding.root}/jack/security/path-admission`,
        binding.token,
        {
          protocol_version: EXECUTOR_ADMISSION_PROTOCOL_VERSION,
          runtime_id: binding.runtimeId,
          lane_id: binding.laneId,
          tool_call_id: callId,
          tool_name: toolName,
          arguments: event?.input && typeof event.input === "object" ? event.input : {},
          executor_cwd: String(ctx?.cwd || ""),
          executor_platform: process.platform,
          ...(commandDialect ? { command_dialect: commandDialect } : {}),
        },
      );

      // Only the exact active runtime/lane and released invocation can
      // supply this admission decision. A stale or mismatched response
      // cannot authorize execution or interrupt a different task.
      if (binding !== activeRuntimeBinding ||
          decision?.protocol_version !== EXECUTOR_ADMISSION_PROTOCOL_VERSION ||
          decision?.runtime_id !== binding.runtimeId ||
          decision?.lane_id !== binding.laneId ||
          !callId || decision?.tool_call_id !== callId) {
        return {
          block: true,
          reason: "Jack executor admission decision could not be matched to this invocation. No execution authorized; continue independent authorized work.",
        };
      }
      const outcome = String(decision?.outcome || "");
      if (decision?.contract_applied !== true) {
        return {
          block: true,
          reason: "Jack Restricted Paths / Workspace Lock executor admission found no matching host-owned contract.",
        };
      }
      if (outcome === "ALLOW") {
        const operationalNotice = await nativeOperationalNotice(pi, event, ctx);
        if (binding !== activeRuntimeBinding) {
          return { block: true, reason: "Jack executor admission binding changed before execution." };
        }
        if (operationalNotice) return { block: true, reason: operationalNotice };
        // Explicit operator opt-in grants preservation of already-admitted
        // workspace originals. Custom tools and arbitrary shell are not covered.
        const recycleRoot = String(process.env.JACK_PI_RECYCLE_ROOT || "").trim();
        if (recycleRoot && (toolName === "write" || toolName === "edit") &&
            nativeToolOrigin(toolName) === "builtin") {
          try {
            const captured = await preserveNativeFileBeforeMutation(
              recycleRoot, String(ctx?.cwd || ""), event?.input?.path, callId);
            if (captured.status === "captured") {
              // Operator/recovery record is a snapshot, never a tool success receipt.
              if (ctx?.hasUI) ctx.ui.notify("Recycle Bin preserved original " + captured.id, "info");
            }
          } catch (error) {
            console.error("[jack-kernel] Recycle Bin capture failed:", error);
            return {block:true,reason:"Opt-in Recycle Bin could not preserve the original; native mutation not executed. Check operator recovery configuration or continue independent work."};
          }
          if (binding !== activeRuntimeBinding || nativeToolOrigin(toolName) !== "builtin") {
            return {block:true,reason:"Executor binding changed during preservation; mutation not executed."};
          }
        }
        const session = String(ctx?.sessionManager?.getSessionId?.() || "");
        const id = callId;
        const target = event?.input?.path;
        if (nativeAtProposal && nativeEditEnabled() && editToolOrigin() === "builtin" &&
            binding === activeRuntimeBinding && session && id &&
            typeof target === "string" && target.length > 0) {
          nativeEditAdmissions.set(id, { session, binding, path: target });
          while (nativeEditAdmissions.size > 128) {
            nativeEditAdmissions.delete(nativeEditAdmissions.keys().next().value);
          }
        }
        return undefined;
      }
      if (outcome === "HARD_INTERRUPT") {
        if (typeof ctx?.abort === "function") ctx.abort();
        return {
          block: true,
          reason: "Blocked by Jack Restricted Paths policy.",
          terminate: true,
        };
      }
      if (outcome === "DENY_AND_CONTINUE") {
        const safeReasons = {
          OUTSIDE_WORKSPACE: "Blocked by Jack Workspace Lock: the target is outside the configured workspace. Correct the destination if the task belongs inside it.",
          PROTECTED_CREDENTIAL_RESOURCE: "Blocked by Jack credential-resource protection. Do not retry or seek alternate access.",
          INVALID_REPRESENTED_PATH: "Jack could not authorize the invalid path. Correct the invocation using an explicit authorized path.",
          WINDOWS_SYSTEM_CONTRACT: "Jack requires a recognized read-only or executable-launch contract for this Windows resource.",
          WINDOWS_SYSTEM_RESOURCE: "Blocked by Jack Windows system-resource protection.",
        };
        return {
          block: true,
          reason: Object.hasOwn(safeReasons, decision?.reason_code)
            ? safeReasons[decision.reason_code]
            : "Jack path admission did not authorize this action. It was not executed; correct the invocation if appropriate or continue independent authorized work.",
        };
      }
      return {
        block: true,
        reason: "Jack Restricted Paths / Workspace Lock executor admission returned an unknown outcome.",
      };
    } catch (error) {
      console.error("[jack-kernel] Restricted Paths / Workspace Lock executor admission failed:", error);
      return {
        block: true,
        reason: "Jack Restricted Paths / Workspace Lock executor admission failed closed for this filesystem action.",
      };
    }
  });

  // Pi's selection options are authoritative, including when the chosen
  // set happens to equal the stock default. Use the resolved settings API
  // when available; never read or reinterpret untrusted project settings.
  function hasExplicitPiToolSelection() {
    for (const arg of process.argv.slice(2)) {
      if (arg === "--") break;
      if (/^(?:--tools|-t|--exclude-tools|-xt|--no-tools|-nt|--no-builtin-tools|-nbt)(?:=|$)/.test(arg)) return true;
    }
    if (typeof pi.getSettings === "function") {
      try {
        const settings = pi.getSettings();
        if (!settings || typeof settings !== "object" || settings.defaultTools !== undefined) return true;
      } catch {
        return true;
      }
    }
    return false;
  }

  // Use only Pi's positively identified registered native inspection tools.
  // Expand its ordinary read/bash/edit/write selection for every tool-enabled
  // Jack flow. Do not restore an operator's later removal of a Jack-added
  // tool. Explicit settings or a different active selection remain intact.
  // The existing Jack stage projection and executor admission are unchanged.
  function reconcileNativeInspectionTools(ctx) {
    if (typeof pi.getAllTools !== "function" ||
        typeof pi.getActiveTools !== "function" ||
        typeof pi.setActiveTools !== "function") return;
    const provider = String(ctx?.model?.provider || "");
    if (!provider) return;
    const active = pi.getActiveTools();
    const registered = pi.getAllTools();
    if (!Array.isArray(active) || !Array.isArray(registered)) return;
    const next = new Set(active);
    if (provider === PROVIDER_NAME && nativeInspectionEnabled) {
      if ([...activatedInspectionTools].some(name => !next.has(name))) {
        nativeInspectionSelectionChanged = true;
      }
      const ordinarySelection = ["read", "bash", "edit", "write"].every(
        name => next.has(name) || (name === "edit" && editHiddenByJack));
      if (!hasExplicitPiToolSelection() && ordinarySelection && !nativeInspectionSelectionChanged) {
        for (const name of ["read", "ls", "find", "grep"]) {
          const matches = registered.filter((entry) => entry?.name === name);
          if (matches.length !== 1) continue;
          const info = matches[0]?.sourceInfo;
          if (info?.source !== "builtin" ||
              String(info?.path || "").replace(/^<|>$/g, "") !== "builtin:" + name) continue;
          if (!next.has(name)) {
            next.add(name);
            activatedInspectionTools.add(name);
          }
        }
      }
    } else {
      for (const name of activatedInspectionTools) next.delete(name);
      activatedInspectionTools.clear();
    }
    if (provider === PROVIDER_NAME && metadataRegistered && metadataBinding &&
        metadataBinding === activeRuntimeBinding &&
        registered.filter(entry => entry?.name === INSPECTOR_METADATA_TOOL).length === 1) {
      next.add(INSPECTOR_METADATA_TOOL);
    } else if (metadataRegistered) {
      next.delete(INSPECTOR_METADATA_TOOL);
    }
    if (provider === PROVIDER_NAME && recallRegistered && recallBinding &&
        recallBinding === activeRuntimeBinding &&
        registered.filter(entry => entry?.name === REPLAY_RECALL_TOOL).length === 1) {
      next.add(REPLAY_RECALL_TOOL);
    } else if (recallRegistered) {
      next.delete(REPLAY_RECALL_TOOL);
    }
    if (next.size !== active.length || active.some((name) => !next.has(name))) {
      pi.setActiveTools([...next]);
    }
  }

  let refreshedThisTurn = false;
  pi.on("before_agent_start", async (event, ctx) => {
    scopeSharedSkillAdvertisement(event, pi, ctx);
    reconcileEditToolAvailability(ctx);
    const nativeEditPrompt = syncNativeEditGuidance(event, ctx);
    refreshedThisTurn = false;
    await syncProvider();
    reconcileNativeInspectionTools(ctx);
    return nativeEditPrompt;
  });
  pi.on("message_end", async (event) => {
    if (event?.message?.role === "assistant" && !refreshedThisTurn) {
      refreshedThisTurn = true;
      await syncProvider();
    }
  });
}
