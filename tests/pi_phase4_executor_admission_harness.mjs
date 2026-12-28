import assert from "node:assert/strict";
import fs from "node:fs";
import http from "node:http";
import os from "node:os";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const source = path.join(root, "Pi", "jack-kernel.ts");
const tempHome = fs.mkdtempSync(path.join(os.tmpdir(), "jack-pi-phase4-admission-"));
const runtimeRegistry = path.join(tempHome, "runtimes");
fs.mkdirSync(path.join(tempHome, ".pi", "agent"), { recursive: true });
fs.mkdirSync(runtimeRegistry, { recursive: true });

process.env.HOME = tempHome;
process.env.USERPROFILE = tempHome;
process.env.JACK_PI_JACK_RUNTIME_REGISTRY_DIR = runtimeRegistry;
process.env.JACK_PI_JACK_RUNTIME_ID = "runtime-phase4-01";
delete process.env.JACK_PI_JACK_URL;
delete process.env.JACK_PI_JACK_TOKEN;

let outcome = "ALLOW";
let decisionOverride = {};
const admissionCalls = [];

const server = http.createServer(async (req, res) => {
  res.setHeader("Content-Type", "application/json");

  if (req.url === "/health") {
    res.end(JSON.stringify({ runtime_id: "runtime-phase4-01", lane_id: "lane-phase4-01" }));
    return;
  }

  if (req.url === "/api/v1/models") {
    res.end(JSON.stringify({
      models: [{
        key: "test-model",
        display_name: "Test Model",
        max_context_length: 32768,
        loaded_instances: [{ config: { context_length: 16384 } }],
      }],
    }));
    return;
  }

  if (req.url === "/jack/security/path-admission" && req.method === "POST") {
    const chunks = [];
    for await (const chunk of req) chunks.push(chunk);
    const body = JSON.parse(Buffer.concat(chunks).toString("utf8"));
    admissionCalls.push(body);
    res.end(JSON.stringify({
      protocol_version: 1,
      runtime_id: "runtime-phase4-01",
      lane_id: "lane-phase4-01",
      tool_call_id: body.tool_call_id,
      outcome,
      contract_applied: true,
      ...decisionOverride,
    }));
    return;
  }

  res.statusCode = 404;
  res.end(JSON.stringify({ error: "not found" }));
});

await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const actualPort = server.address().port;

fs.writeFileSync(
  path.join(runtimeRegistry, "runtime-phase4-01.json"),
  JSON.stringify({
    runtime_id: "runtime-phase4-01",
    status: "ready",
    endpoint: { actual_host: "127.0.0.1", actual_port: actualPort },
  }),
  "utf8"
);

const modulePath = path.join(tempHome, "jack-kernel.mjs");
fs.copyFileSync(source, modulePath);

const handlers = new Map();
const pi = {
  registerProvider() {},
  on(name, fn) {
    if (!handlers.has(name)) handlers.set(name, []);
    handlers.get(name).push(fn);
  },
};

const { default: installProvider, nativeOperationalNotice } = await import(
  pathToFileURL(modulePath).href + `?v=${Date.now()}`
);
await installProvider(pi);

const headerHandlers = handlers.get("before_provider_headers") || [];
assert.equal(headerHandlers.length, 1);
const headerEvent = { headers: {} };
headerHandlers[0](headerEvent, {
  cwd: "D:\\Projects\\Jack",
  model: { provider: "jack-kernel" },
});
assert.equal(headerEvent.headers["X-Jack-Executor-Admission-Version"], "1");
assert.equal(headerEvent.headers["X-Jack-Executor-Runtime-Id"], "runtime-phase4-01");
assert.equal(headerEvent.headers["X-Jack-Executor-Lane-Id"], "lane-phase4-01");
assert.equal(headerEvent.headers["X-Jack-Executor-Cwd"], "D:\\Projects\\Jack");
assert.equal(headerEvent.headers["X-Jack-Executor-Platform"], process.platform);
assert.equal(headerEvent.headers["X-Jack-Executor-Adapter"], "pi");
const missingCwd = { headers: {} };
await headerHandlers[0](missingCwd, { model: { provider: "jack-kernel" } });
assert.equal(Object.keys(missingCwd.headers).filter(key => key.startsWith("X-Jack-Executor-")).length, 0);

const toolHandlers = handlers.get("tool_call") || [];
assert.equal(toolHandlers.length, 1);
const toolCall = toolHandlers[0];

let abortCount = 0;
const ctx = {
  cwd: "D:\\Projects\\Jack",
  model: { provider: "jack-kernel" },
  abort() { abortCount += 1; },
};

outcome = "ALLOW";
let result = await toolCall({
  toolCallId: "call-allow",
  toolName: "read",
  input: { path: "src\\engine.py" },
}, ctx);
assert.equal(result, undefined);
assert.equal(admissionCalls.length, 1);
assert.equal(admissionCalls[0].runtime_id, "runtime-phase4-01");
assert.equal(admissionCalls[0].lane_id, "lane-phase4-01");
assert.equal(admissionCalls[0].tool_name, "read");
assert.equal(admissionCalls[0].executor_cwd, "D:\\Projects\\Jack");
assert.equal(admissionCalls[0].executor_platform, process.platform);

// Neither a mismatched allow nor an unrelated hard interrupt owns the
// invocation. Preserve the valid decision path and other task activity.
for (const override of [
  { protocol_version: 2 },
  { runtime_id: "another-runtime" },
  { lane_id: "another-lane" },
  { tool_call_id: "another-call" },
  { tool_call_id: undefined },
]) {
  decisionOverride = override;
  for (const mismatchedOutcome of ["ALLOW", "HARD_INTERRUPT"]) {
    outcome = mismatchedOutcome;
    result = await toolCall({
      toolCallId: "call-mismatch",
      toolName: "read",
      input: { path: "src\\engine.py" },
    }, ctx);
    assert.equal(result?.block, true);
    assert.equal(result?.terminate, undefined);
    assert.match(result?.reason || "", /could not be matched/);
    assert.equal(abortCount, 0);
  }
}
decisionOverride = {};

outcome = "DENY_AND_CONTINUE";
result = await toolCall({
  toolCallId: "call-deny",
  toolName: "ls",
  input: {},
}, { ...ctx, cwd: "D:\\OtherProject" });
assert.equal(result?.block, true);
assert.equal(result?.terminate, undefined);
assert.match(result?.reason || "", /path admission did not authorize/);

outcome = "HARD_INTERRUPT";
result = await toolCall({
  toolCallId: "call-hard",
  toolName: "read",
  input: { path: "..\\Sensitive\\secret.txt" },
}, ctx);
assert.equal(result?.block, true);
assert.equal(result?.terminate, true);
assert.equal(abortCount, 1);

const callsBeforeBash = admissionCalls.length;
outcome = "ALLOW";
result = await toolCall({
  toolCallId: "call-bash",
  toolName: "bash",
  input: { command: "git status" },
}, ctx);
assert.equal(result, undefined);
assert.equal(admissionCalls.length, callsBeforeBash + 1);
assert.equal(admissionCalls.at(-1).command_dialect, "bash");

const callsBeforePowerShell = admissionCalls.length;
outcome = "DENY_AND_CONTINUE";
result = await toolCall({
  toolCallId: "call-powershell",
  toolName: "powershell",
  input: { command: "Get-Content ..\\Outside\\secret.txt" },
}, ctx);
assert.equal(result?.block, true);
assert.equal(admissionCalls.length, callsBeforePowerShell + 1);
assert.equal(admissionCalls.at(-1).command_dialect, "powershell");

// Opt-in recovery crosses the real extension pre-tool hook only after ALLOW.
const actualHome = fs.realpathSync(tempHome);
const recoveryWorkspace = path.join(actualHome, "workspace");
const recoveryStorage = path.join(actualHome, "private-recovery");
fs.mkdirSync(recoveryWorkspace);
fs.mkdirSync(recoveryStorage, {mode:0o700});
fs.writeFileSync(path.join(recoveryWorkspace,"original.txt"), "before");
process.env.JACK_PI_RECYCLE_ROOT = recoveryStorage;
let writeOrigin = {source:"builtin",path:"<builtin:write>"};
pi.getAllTools = () => [{name:"write",sourceInfo:writeOrigin}];
const recoveryCtx = {...ctx,cwd:recoveryWorkspace};
const recoverCall = {toolCallId:"recover-denied",toolName:"write",input:{path:"original.txt",content:"after"}};
outcome = "DENY_AND_CONTINUE";
result = await toolCall(recoverCall,recoveryCtx);
assert.equal(result?.block,true);
assert.equal(fs.readdirSync(recoveryStorage).length,0);
outcome = "ALLOW";
result = await toolCall({...recoverCall,toolCallId:"recover-allowed"},recoveryCtx);
assert.equal(result,undefined);
const entryNames = fs.readdirSync(recoveryStorage);
assert.equal(entryNames.length,1);
assert.equal(fs.readFileSync(path.join(recoveryStorage,entryNames[0],"payload"),"utf8"),"before");
assert.equal(fs.readFileSync(path.join(recoveryWorkspace,"original.txt"),"utf8"),"before");
writeOrigin = {source:"extension",path:"custom"};
result = await toolCall({...recoverCall,toolCallId:"recover-custom"},recoveryCtx);
assert.equal(result,undefined);
assert.equal(fs.readdirSync(recoveryStorage).length,1);
delete process.env.JACK_PI_RECYCLE_ROOT;
writeOrigin = {source:"builtin",path:"<builtin:write>"};
result = await toolCall({...recoverCall,toolCallId:"recover-disabled"},recoveryCtx);
assert.equal(result,undefined);
assert.equal(fs.readdirSync(recoveryStorage).length,1);
delete pi.getAllTools;

// Deterministic executor-observation fixtures. No Windows Store process,
// interpreter or arbitrary model command is executed by these tests.
function reparseDump(family, entry, target, tag = "8000001b") {
  const data = Buffer.concat([Buffer.from([3, 0, 0, 0]),
    Buffer.from([family, entry, target, "0", ""].join("\0"), "utf16le")]);
  let output = "Reparse Tag Value : 0x" + tag + "\nReparse Data Length: 0x" +
    data.length.toString(16) + "\nReparse Data:\n";
  for (let offset = 0; offset < data.length; offset += 16) {
    output += offset.toString(16).padStart(4, "0") + ":  " +
      [...data.subarray(offset, offset + 16)].map(byte => byte.toString(16).padStart(2, "0")).join(" ") + "\n";
  }
  return output;
}
const family = "Microsoft.DesktopAppInstaller_8wekyb3d8bbwe";
const redirector = reparseDump(family, family + "!PythonRedirector",
  "C:\\Program Files\\WindowsApps\\Microsoft.DesktopAppInstaller_1.29_x64__8wekyb3d8bbwe\\AppInstallerPythonRedirector.exe");
const genuineStorePython = reparseDump("PythonSoftwareFoundation.Python.3.14_qbz5n2kfra8p0",
  "PythonSoftwareFoundation.Python.3.14_qbz5n2kfra8p0!Python",
  "C:\\Program Files\\WindowsApps\\PythonSoftwareFoundation.Python.3.14_3.14.11_x64__qbz5n2kfra8p0\\python.exe");
let settings = {};
let origin = {source: "builtin", path: "<builtin:bash>"};
let resolution = "file\n/c/Users/test/AppData/Local/Microsoft/WindowsApps/python3.exe\n";
let metadata = redirector;
let probes = 0;
let inspections = 0;
let probeExit = 0;
let probeThrows = false;
const operationalPi = {
  getAllTools: () => [{name: "bash", sourceInfo: origin}],
  getSettings: () => settings,
};
const operationalOptions = {
  platform: "win32",
  env: {LOCALAPPDATA: "C:\\Users\\test\\AppData\\Local"},
  loadPi: async () => ({
    getShellConfig: () => ({shell: "C:\\Program Files\\Git\\bin\\bash.exe", args: ["-c"]}),
    createLocalBashOperations: ({shellPath}) => ({
      async exec(command, cwd, options) {
        probes++;
        assert.equal(shellPath, "C:\\Program Files\\Git\\bin\\bash.exe");
        assert.equal(cwd, ctx.cwd);
        assert.match(command, /^builtin type -t python3?(?:\.exe)? && builtin command -v python3?(?:\.exe)?$/);
        assert.equal(options.timeout, 2);
        if (probeThrows) throw new Error("probe unavailable");
        options.onData(Buffer.from(resolution));
        return {exitCode: probeExit};
      },
    }),
  }),
  lstat: () => { throw Object.assign(new Error("not found"), {code: "ENOENT"}); },
  readReparse: async alias => {
    inspections++;
    assert.equal(alias, "C:\\Users\\test\\AppData\\Local\\Microsoft\\WindowsApps\\python3.exe");
    return metadata;
  },
};
const checkOperational = (command, overrides = {}, context = ctx) => nativeOperationalNotice(
  operationalPi, {toolName: "bash", input: {command}}, context,
  {...operationalOptions, ...overrides});
assert.match(await checkOperational('python3 -c "print(1)"'), /App Installer Python redirector/);
assert.equal(probes, 1);
assert.equal(inspections, 1);
resolution = "file\n/c/Users/test/AppData/Local/Microsoft/WindowsApps/python3\n";
assert.match(await checkOperational("python3 -m pytest"), /not executed/);
assert.equal(await checkOperational("python3 -m pytest", {lstat: () => ({})}), undefined);
resolution = "file\n/c/Users/test/AppData/Local/Microsoft/WindowsApps/python3.exe\n";
metadata = genuineStorePython;
assert.equal(await checkOperational("python3 -V"), undefined);
metadata = redirector.replace("8000001b", "a000000c");
assert.equal(await checkOperational("python3 -V"), undefined);
metadata = "";
assert.equal(await checkOperational("python3 -V"), undefined);
metadata = redirector;
resolution = "file\n/c/Python314/python3.exe\n";
assert.equal(await checkOperational("python3 -V"), undefined);
resolution = "function\npython3\n";
assert.equal(await checkOperational("python3 -V"), undefined);
resolution = "file\n/c/Users/test/AppData/Local/Microsoft/WindowsApps/python3.exe\n";
probeExit = 1;
assert.equal(await checkOperational("python3 -V"), undefined);
probeExit = 0;
probeThrows = true;
assert.equal(await checkOperational("python3 -V"), undefined);
probeThrows = false;
const beforeSkipped = probes;
origin = {source: "extension", path: "custom-bash.ts"};
assert.equal(await checkOperational("python3 -V"), undefined);
origin = {source: "builtin", path: "builtin:bash"};
settings = {shellCommandPrefix: "source environment.sh"};
assert.equal(await checkOperational("python3 -V"), undefined);
settings = {shellPath: "C:\\Custom\\bash.exe"};
assert.equal(await checkOperational("python3 -V"), undefined);
settings = {};
assert.equal(await checkOperational("python3 -V", {platform: "linux"}), undefined);
assert.equal(await checkOperational("python3 -V", {env: {...operationalOptions.env, BASH_ENV: "setup.sh"}}), undefined);
assert.equal(await checkOperational("python3 -V", {}, {...ctx, sessionEnv: {PATH: "custom"}}), undefined);
assert.equal(await checkOperational('echo "python3 -V"'), undefined);
assert.equal(await checkOperational("PATH=other python3 -V"), undefined);
assert.equal(await checkOperational("./.venv/Scripts/python.exe -V"), undefined);
assert.equal(probes, beforeSkipped);
assert.equal(abortCount, 1);

await new Promise((resolve) => server.close(resolve));
console.log("Pi Phase-4 executor admission and operational preflight harness: PASS");
