import assert from "node:assert/strict";
import crypto from "node:crypto";
import fs from "node:fs";
import http from "node:http";
import { EventEmitter } from "node:events";
import os from "node:os";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const source = path.join(root, "Pi", "jack-kernel.ts");
const tempHome = fs.mkdtempSync(path.join(os.tmpdir(), "jack-pi-provider-binding-"));
const cfgDir = path.join(tempHome, ".pi", "agent");
const runtimeRegistry = path.join(tempHome, "runtimes");
fs.mkdirSync(cfgDir, { recursive: true });
fs.mkdirSync(runtimeRegistry, { recursive: true });

process.env.HOME = tempHome;
process.env.USERPROFILE = tempHome;
process.env.JACK_PI_JACK_RUNTIME_REGISTRY_DIR = runtimeRegistry;
process.env.JACK_PI_JACK_RUNTIME_ID = "runtime-agentic-01";
delete process.env.JACK_PI_JACK_URL;
delete process.env.JACK_PI_JACK_TOKEN;

fs.writeFileSync(
  path.join(cfgDir, "jack-kernel.json"),
  JSON.stringify({ url: "http://127.0.0.1:65530" }),
  "utf8"
);

let healthRuntimeId = "runtime-agentic-01";
let healthLaneId = "lane-agentic-01";
let activeThinking = true;
let activeMode = "agentic";
let activeEffort = "xhigh";
let flowOverride = null;
let controlsOverride = null;
let piSettings = {};
let mockLoadedContext = 16384;
let mockMaxContext = 32768;
let mockVision = false;
let identityStatus = 200;
let modelMetadataStatus = 200;
let standardContext = 0;
let configuredContext = 0;
let configuredSource = "unknown";
let virtualModel = "test-model";
let legacyHealthRequests = 0;
let managedMetadata = false;
let holdIdentity = null;
let managedRecall = false;
const metadataRequests = [];
const lifecycleReports = [];
const healthAuth = [];
const server = http.createServer(async (req, res) => {
  if (req.url === "/jack/tool-lifecycle/observe" && req.method === "POST") {
    const parts = [];
    for await (const part of req) parts.push(part);
    lifecycleReports.push(JSON.parse(Buffer.concat(parts).toString("utf8")));
    res.setHeader("Content-Type", "application/json");
    res.end(JSON.stringify({ accepted: true, state: "OBSERVED" }));
    return;
  }
  res.setHeader("Content-Type", "application/json");
  if (req.url === "/jack/inspector/mcp" && req.method === "POST") {
    const parts = [];
    for await (const part of req) parts.push(part);
    const body = JSON.parse(Buffer.concat(parts).toString("utf8"));
    metadataRequests.push({body, auth: req.headers.authorization});
    const result = body.method === "tools/list" ? {tools: [{name: "file_metadata", inputSchema: {type: "object", properties: {path: {type: "string"}}, required: ["path"], additionalProperties: false}}]} : {content: [{type: "text", text: JSON.stringify({size_bytes: 7699})}]};
    res.end(JSON.stringify({jsonrpc: "2.0", id: body.id, result}));
    return;
  }
  if (req.url === "/health" || req.url === "/jack/runtime-identity") {
    if (req.url === "/jack/runtime-identity" && holdIdentity) await holdIdentity;
    if (req.url === "/health") legacyHealthRequests++;
    if (req.url === "/jack/runtime-identity" && identityStatus !== 200) {
      res.statusCode = identityStatus;
      res.end(JSON.stringify({error: "identity unavailable"}));
      return;
    }
    healthAuth.push(req.headers.authorization);
    res.end(JSON.stringify({
      name: "Jack Kernel",
      runtime_id: healthRuntimeId,
      lane_id: healthLaneId,
      virtual_model: virtualModel,
      reasoning_level: activeMode === "agentic" ? "Agentic" : activeMode,
      runtime_identity: {
        mode: activeMode === "inspector" ? "agentic" : activeMode,
        reasoning_profile: activeMode,
        inspector_local_mcp: managedMetadata,
        historical_evidence_replay_recall: managedRecall,
        context_policy: {context_length: configuredContext, context_length_source: configuredSource},
        flow: flowOverride ?? (activeMode === "coder" ? ["coder_planner", "extended_initial"] :
          ["off", "medium", "x-high"].includes(activeMode) ? ["thesis"] : ["extended_initial"]),
        stage_controls: controlsOverride ?? {
          thesis: { thinking: activeThinking, reasoning_effort: activeEffort, allow_tools: true },
          extended_initial: { thinking: activeThinking, reasoning_effort: activeEffort, allow_tools: true },
          ...(activeMode === "coder" ? { coder_planner: { thinking: false, allow_tools: true } } : {}),
        },
      },
    }));
    return;
  }
  if (req.url === "/v1/models") {
    res.end(JSON.stringify({ data: [{ id: "test-model", context_length: standardContext }] }));
    return;
  }
  if (req.url === "/api/v1/models") {
    if (modelMetadataStatus !== 200) {
      res.statusCode = modelMetadataStatus;
      res.end(JSON.stringify({ error: "metadata unavailable" }));
      return;
    }
    res.end(JSON.stringify({
      models: [{
        key: "test-model",
        display_name: "Test Model",
        max_context_length: mockMaxContext,
        capabilities: {vision: mockVision},
        loaded_instances: [{ config: { context_length: mockLoadedContext } }],
      }],
    }));
    return;
  }
  res.statusCode = 404;
  res.end(JSON.stringify({ error: "not found" }));
});
await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const actualPort = server.address().port;

fs.writeFileSync(
  path.join(runtimeRegistry, "runtime-agentic-01.json"),
  JSON.stringify({
    runtime_id: "runtime-agentic-01",
    status: "stale",
    endpoint: {
      actual_host: "127.0.0.1",
      actual_port: actualPort,
    },
  }),
  "utf8"
);

const modulePath = path.join(tempHome, "jack-kernel.mjs");
fs.copyFileSync(source, modulePath);

const handlers = new Map();
const registrations = [];
const defaultPiTools = ["read", "bash", "edit", "write"];
let activeTools = [...defaultPiTools];
let toolRegistry = [...defaultPiTools, "ls", "find", "grep"].map(name => ({
  name, sourceInfo: {source: "builtin", path: "<builtin:" + name + ">"},
}));
const pi = {
  getSettings: () => piSettings,
  getActiveTools: () => [...activeTools],
  getAllTools: () => toolRegistry,
  setActiveTools: (names) => { activeTools = [...names]; },
  registerProvider(name, provider) {
    registrations.push({ name, provider });
  },
  on(name, fn) {
    if (!handlers.has(name)) handlers.set(name, []);
    handlers.get(name).push(fn);
  },
};

const { default: installProvider, restoreToolResultImages, indexReplayRecall, exactReplayRecall } = await import(pathToFileURL(modulePath).href + `?v=${Date.now()}`);
await installProvider(pi);
const exactText = "original historical result\n雪";
const exactSha = crypto.createHash("sha256").update(exactText, "utf8").digest("hex");
const recallArgs = {tool_call_id: "past", sha256: exactSha};
const replay = indexReplayRecall([
  {role: "tool", tool_call_id: "past", content: exactText},
  {role: "tool", tool_call_id: "media", content: [{type: "image_url"}]},
]);
assert.equal(exactReplayRecall(replay, recallArgs), exactText);
assert.equal(exactReplayRecall(replay, {...recallArgs, sha256: "0".repeat(64)}), null);
assert.equal(exactReplayRecall(replay, {...recallArgs, path: "/unrelated"}), null);
assert.equal(exactReplayRecall(indexReplayRecall([
  {role: "tool", tool_call_id: "past", content: exactText},
  {role: "tool", tool_call_id: "past", content: exactText},
]), recallArgs), null);
assert.equal(exactReplayRecall(indexReplayRecall([]), recallArgs), null);
console.log("Pi exact same-replay evidence recall: PASS");

assert.equal(registrations.length, 1);
assert.equal(registrations[0].name, "jack-kernel");
assert.equal(
  registrations[0].provider.baseUrl,
  `http://127.0.0.1:${actualPort}/v1/`
);
assert.equal(registrations[0].provider.models[0].contextWindow, 16384);
assert.equal(registrations[0].provider.models[0].maxTokens, 16384,
  "Output allowance must not inherit the theoretical 32768-token context maximum");
assert.equal(registrations[0].provider.models[0].reasoning, true,
  "Agentic must advertise native thinking to stock Pi");
assert.equal(registrations[0].provider.models[0].thinkingLevelMap.xhigh, "xhigh",
  "Agentic xhigh must appear in the stock Pi thinking selector");
assert.equal(registrations[0].provider.models[0].thinkingLevelMap.max, undefined,
  "Do not advertise a distinct max stage effort Jack does not support");
assert.equal(registrations[0].provider.models[0].compat.supportsDeveloperRole, false);
assert.equal(registrations[0].provider.models[0].compat.supportsReasoningEffort, false);

// Universal recovery receives explicit host-observed execution status, not
// guesses from tool-result prose. Bound statuses to the current Pi session.
const outcomeCtx = {
  model: {provider: "jack-kernel"},
  sessionManager: {getSessionId: () => "recovery-session"},
};
for (const outcome of [
  {id: "success-id", failed: false, expected: false},
  {id: "failed-id", failed: true, expected: true},
]) {
  for (const fn of handlers.get("tool_execution_end") || []) {
    fn({toolCallId: outcome.id, isError: outcome.failed}, outcomeCtx);
  }
}
const outgoing = {payload: {messages: [
  {role: "tool", tool_call_id: "success-id", content: "ok"},
  {role: "tool", tool_call_id: "failed-id", content: "error"},
  {role: "tool", tool_call_id: "unknown-id", content: "unknown"},
]}};
const proposals = (handlers.get("before_provider_request") || [])
  .map(fn => fn(outgoing, outcomeCtx)).filter(Boolean);
assert.equal(proposals.length, 1);
assert.equal(proposals[0].messages[0].is_error, false,
  "Authenticated tool success must reset repeated failure counters");
assert.equal(proposals[0].messages[1].is_error, true,
  "Real executor failure must count");
assert.equal(proposals[0].messages[2].is_error, undefined,
  "Unknown status must remain unknown");
const otherSession = { ...outcomeCtx,
  sessionManager: {getSessionId: () => "other-session"} };
assert.equal((handlers.get("before_provider_request") || [])
  .map(fn => fn(outgoing, otherSession)).filter(Boolean).length, 0,
  "No outcome status may leak across Pi sessions");
console.log("Pi explicit tool success/failure receipts: PASS");

// Executor lifecycle reports are asynchronous observation only. They cannot
// block tools or change the existing success/failure receipt behavior.
for (const fn of handlers.get("tool_execution_start") || []) {
  assert.equal(fn({toolCallId: "server-1"}, outcomeCtx), undefined);
}
for (const fn of handlers.get("tool_execution_update") || []) {
  assert.equal(fn({toolCallId: "server-1", content: "still-running"}, outcomeCtx), undefined);
}
for (const fn of handlers.get("tool_execution_end") || []) {
  assert.equal(fn({toolCallId: "server-1", isError: true}, outcomeCtx), undefined);
}
for (let i = 0; i < 100 && lifecycleReports.filter(r => r.call_id === "server-1").length < 3; i++) {
  await new Promise(resolve => setTimeout(resolve, 15));
}
const observed = lifecycleReports.filter(r => r.call_id === "server-1");
assert.deepEqual(observed.map(r => r.event).sort(), ["END", "PROGRESS", "START"],
  "Best-effort reports may arrive out of order; all events must be present");
assert.equal(observed[0].runtime_id, "runtime-agentic-01");
assert.equal(observed[0].lane_id, "lane-agentic-01");
assert.equal(observed[0].owner, "recovery-session");
assert.equal(observed[0].adapter, "pi");
assert.equal(observed.find(r => r.event === "START").capabilities.cancellation, false);
assert.equal(observed.find(r => r.event === "END").outcome, "ERROR_REPORTED");
assert.equal(JSON.stringify(observed).includes("still-running"), false,
  "No output or arguments may enter telemetry");
console.log("Pi universal tool lifecycle observation: PASS");

// Generalize the existing registered inspection catalog through actual
// stage capability, not agent names or thinking settings.
const runToolSelection = async (ctx = outcomeCtx) => {
  for (const fn of handlers.get("before_agent_start") || []) await fn({}, ctx);
};
const fullPiTools = [...defaultPiTools, "ls", "find", "grep"];
const otherProvider = {...outcomeCtx, model: {provider: "other"}};
for (const mode of ["off", "medium", "x-high", "agentic", "coder", "inspector"]) {
  activeMode = mode;
  activeThinking = mode !== "off";
  await runToolSelection();
  assert.deepEqual(activeTools, fullPiTools, mode + " must receive the genuine inspection catalog");
  await runToolSelection();
  assert.equal(new Set(activeTools).size, activeTools.length, "Repeated turns must not duplicate tools");
  await runToolSelection(otherProvider);
  assert.deepEqual(activeTools, defaultPiTools, "Restore the original catalog on leaving Jack");
}
// A tools-off flow must not gain tools merely because unused stage
// controls advertise tools or the runtime's label says Inspector.
activeMode = "inspector";
flowOverride = ["debug_summary"];
controlsOverride = {debug_summary: {allow_tools: false}, extended_initial: {allow_tools: true}};
await runToolSelection();
assert.deepEqual(activeTools, defaultPiTools);
flowOverride = ["future_tool_stage", "memory"];
controlsOverride = {future_tool_stage: {allow_tools: true}, memory: {allow_tools: false}};
await runToolSelection();
assert.deepEqual(activeTools, fullPiTools, "Future actual tool-enabled stages use the same path");
await runToolSelection(otherProvider);
flowOverride = controlsOverride = null;

// Honor Pi's explicit tool selection even when it equals its stock default.
// The existing tools are not removed or rewritten.
piSettings = {defaultTools: [...defaultPiTools]};
await runToolSelection();
assert.deepEqual(activeTools, defaultPiTools);
piSettings = {};
for (const args of [["--tools", defaultPiTools.join(",")], ["-t", "read,bash,edit,write"],
  ["--exclude-tools", "grep"], ["-xt", "grep"], ["--no-tools"], ["-nt"], ["--no-builtin-tools"], ["-nbt"]]) {
  process.argv.push(...args);
  try {
    await runToolSelection();
    assert.deepEqual(activeTools, defaultPiTools, "Respect explicit Pi selection: " + args[0]);
  } finally { process.argv.splice(-args.length); }
}
activeTools = ["read", "bash"];
await runToolSelection();
assert.deepEqual(activeTools, ["read", "bash"], "A non-default active selection is not expanded");
activeTools = [];
await runToolSelection();
assert.deepEqual(activeTools, [], "Tools-off selection remains empty");
activeTools = [...defaultPiTools];

toolRegistry = toolRegistry.map(tool => tool.name === "grep"
  ? {...tool, sourceInfo: {source: "extension", path: "/custom/grep.ts"}} : tool);
await runToolSelection();
assert.deepEqual(activeTools, [...defaultPiTools, "ls", "find"],
  "Do not auto-activate unknown or third-party tools by name");
await runToolSelection(otherProvider);
assert.deepEqual(activeTools, defaultPiTools);
// Preserve user removal of a tool previously added by Jack, including on
// later turns. Do this last because the removal is retained for this extension.
await runToolSelection();
activeTools = activeTools.filter(name => name !== "find");
await runToolSelection();
assert.deepEqual(activeTools, [...defaultPiTools, "ls"]);
await runToolSelection(otherProvider);
assert.deepEqual(activeTools, defaultPiTools);
activeMode = "agentic";
console.log("Pi universal native inspection availability and explicit tool selection: PASS");

// Provider refresh follows host-owned stage capability, not display label.
activeThinking = false;
activeMode = "off";
for (const fn of handlers.get("before_agent_start") || []) await fn({});
assert.equal(registrations.at(-1).provider.models[0].reasoning, false,
  "Off must not advertise thinking");
assert.equal(registrations.at(-1).provider.models[0].thinkingLevelMap.xhigh, undefined);

activeThinking = true;
activeMode = "x-high";
for (const fn of handlers.get("before_agent_start") || []) await fn({});
assert.equal(registrations.at(-1).provider.models[0].reasoning, true,
  "Native X-High must advertise thinking");
assert.equal(registrations.at(-1).provider.models[0].thinkingLevelMap.xhigh, "xhigh");

activeMode = "medium";
activeEffort = "medium";
for (const fn of handlers.get("before_agent_start") || []) await fn({});
assert.equal(registrations.at(-1).provider.models[0].reasoning, true);
assert.equal(registrations.at(-1).provider.models[0].thinkingLevelMap.xhigh, undefined,
  "Medium mode must not claim to support a host xhigh stage");

// A routine refresh preserves existing tool outcome ownership.
assert.equal((handlers.get("before_provider_request") || [])
  .map(fn => fn(outgoing, outcomeCtx)).filter(Boolean).length, 1);

// The matching model may not be registered if the runtime identity changes.

const beforeWrongRuntime = registrations.length;
// Keep an actual in-flight observation under the old binding, rather
// than simulating a completion without provenance.
for (const fn of handlers.get("tool_execution_start") || []) {
  assert.equal(fn({toolCallId: "old-binding-in-flight"}, outcomeCtx), undefined);
}
for (let i = 0; i < 100 && !lifecycleReports.some(r => r.call_id === "old-binding-in-flight" && r.event === "START"); i++) {
  await new Promise(resolve => setTimeout(resolve, 15));
}
assert.equal(lifecycleReports.filter(r => r.call_id === "old-binding-in-flight" && r.event === "START").length, 1);
healthRuntimeId = "wrong-runtime";
for (const fn of handlers.get("before_agent_start") || []) {
  await fn({});
}
assert.equal(
  registrations.length,
  beforeWrongRuntime,
  "provider must not re-register when the resolved endpoint reports the wrong runtime identity"
);

// Context-size boundary tests. Restore the matching runtime after the
// intentionally rejected runtime-identity test above.
healthRuntimeId = "runtime-agentic-01";
activeThinking = true;
activeMode = "agentic";
activeEffort = "xhigh";

for (const scenario of [
  { loaded: 4096, theoretical: 32768, context: 4096, output: 4096 },
  { loaded: 8192, theoretical: 32768, context: 8192, output: 8192 },
  { loaded: 65536, theoretical: 131072, context: 65536, output: 16384 },
  { loaded: 0, theoretical: 32768, context: 32768, output: 16384 },
  { loaded: 0, theoretical: 4096, context: 4096, output: 4096 },
]) {
  mockLoadedContext = scenario.loaded;
  mockMaxContext = scenario.theoretical;

  const previousCount = registrations.length;
  for (const fn of handlers.get("before_agent_start") || []) {
    await fn({});
  }

  assert.equal(registrations.length, previousCount + 1,
    "Expected provider registration for valid context metadata");

  const model = registrations.at(-1).provider.models[0];

  assert.equal(model.contextWindow, scenario.context);
  assert.equal(model.maxTokens, scenario.output);
  assert.ok(model.maxTokens <= model.contextWindow);
}

// A temporary identity probe failure must not erase legitimate native
// outcome evidence after the exact same logical binding is reverified.
const retainedOutcomes = (handlers.get("before_provider_request") || [])
  .map(fn => fn(outgoing, outcomeCtx)).filter(Boolean);
assert.equal(retainedOutcomes.length, 1);
assert.equal(retainedOutcomes[0].messages[0].is_error, false);
assert.equal(retainedOutcomes[0].messages[1].is_error, true);
for (const fn of handlers.get("tool_execution_update") || []) {
  assert.equal(fn({toolCallId: "old-binding-in-flight"}, outcomeCtx), undefined);
}
for (const fn of handlers.get("tool_execution_end") || []) {
  assert.equal(fn({toolCallId: "old-binding-in-flight", isError: false}, outcomeCtx), undefined);
}
const oldResult = {payload: {messages: [
  {role: "tool", tool_call_id: "old-binding-in-flight", content: "native result"},
]}};
const taggedOld = (handlers.get("before_provider_request") || [])
  .map(fn => fn(oldResult, outcomeCtx)).filter(Boolean);
assert.equal(taggedOld.length, 1);
assert.equal(taggedOld[0].messages[0].content, "native result");
assert.equal(taggedOld[0].messages[0].is_error, false);
// A new positively observed invocation retains ordinary status and
// lifecycle reporting after the binding replacement.
for (const fn of handlers.get("tool_execution_start") || []) {
  assert.equal(fn({toolCallId: "new-binding-call"}, outcomeCtx), undefined);
}
for (const fn of handlers.get("tool_execution_end") || []) {
  assert.equal(fn({toolCallId: "new-binding-call", isError: false}, outcomeCtx), undefined);
}
const newResult = {payload: {messages: [
  {role: "tool", tool_call_id: "new-binding-call", content: "new native result"},
]}};
const taggedNew = (handlers.get("before_provider_request") || [])
  .map(fn => fn(newResult, outcomeCtx)).filter(Boolean);
assert.equal(taggedNew.length, 1);
assert.equal(taggedNew[0].messages[0].is_error, false);
for (let i = 0; i < 100 && !lifecycleReports.some(r => r.call_id === "new-binding-call" && r.event === "END"); i++) {
  await new Promise(resolve => setTimeout(resolve, 15));
}
assert.equal(lifecycleReports.filter(r => r.call_id === "new-binding-call" && r.event === "END").length, 1);
for (let i = 0; i < 100 && lifecycleReports.filter(r => r.call_id === "old-binding-in-flight").length < 3; i++) {
  await new Promise(resolve => setTimeout(resolve, 15));
}
assert.deepEqual(lifecycleReports.filter(r => r.call_id === "old-binding-in-flight").map(r => r.event).sort(), ["END", "PROGRESS", "START"]);

// A genuinely different lane must not acquire the old execution's flags.
for (const fn of handlers.get("tool_execution_start") || []) {
  fn({toolCallId: "different-lane-in-flight"}, outcomeCtx);
}
for (let i = 0; i < 100 && !lifecycleReports.some(r => r.call_id === "different-lane-in-flight"); i++) {
  await new Promise(resolve => setTimeout(resolve, 15));
}
healthLaneId = "lane-different";
for (const fn of handlers.get("before_agent_start") || []) await fn({});
for (const fn of handlers.get("tool_execution_end") || []) {
  fn({toolCallId: "different-lane-in-flight", isError: true}, outcomeCtx);
}
const otherLaneResult = {payload: {messages: [
  {role: "tool", tool_call_id: "different-lane-in-flight", content: "historical result"},
]}};
assert.equal((handlers.get("before_provider_request") || [])
  .map(fn => fn(otherLaneResult, outcomeCtx)).filter(Boolean).length, 0);
assert.deepEqual(lifecycleReports.filter(r => r.call_id === "different-lane-in-flight").map(r => r.event), ["START"]);
healthLaneId = "lane-agentic-01";
for (const fn of handlers.get("before_agent_start") || []) await fn({});

// Missing both context measurements must fail closed.
mockLoadedContext = 0;
mockMaxContext = 0;
const previousCount = registrations.length;

for (const fn of handlers.get("before_agent_start") || []) {
  await fn({});
}

assert.equal(registrations.length, previousCount,
  "Missing context metadata must not register an invalid model");

// A verified, unchanged runtime binding survives optional metadata failure.
const headerEvent = {headers: {}};
for (const fn of handlers.get("before_provider_headers") || []) await fn(headerEvent, { ...outcomeCtx, cwd: tempHome });
assert.equal(headerEvent.headers["X-Jack-Executor-Runtime-Id"], "runtime-agentic-01");
assert.equal((handlers.get("before_provider_request") || [])
  .map(fn => fn(outgoing, outcomeCtx)).filter(Boolean).length, 0,
  "Outcomes from before a positively verified different lane must not be reused");
// Standard OpenAI model metadata may be available independently.
modelMetadataStatus = 503;
standardContext = 24576;
const beforeFallback = registrations.length;
for (const fn of handlers.get("before_agent_start") || []) await fn({});
assert.equal(registrations.length, beforeFallback + 1);
assert.equal(registrations.at(-1).provider.models[0].contextWindow, standardContext);
standardContext = 0;
for (const fn of handlers.get("before_agent_start") || []) await fn({});
assert.equal(registrations.length, beforeFallback + 1);
const fallbackHeaders = { headers: {} };
for (const fn of handlers.get("before_provider_headers") || []) await fn(fallbackHeaders, { ...outcomeCtx, cwd: tempHome });
assert.equal(fallbackHeaders.headers["X-Jack-Executor-Runtime-Id"], "runtime-agentic-01");
// Only an explicitly configured capacity tied to the same virtual model
// may recover registration when both model metadata endpoints lack capacity.
configuredContext = 48000;
configuredSource = "configured";
const beforeConfigured = registrations.length;
for (const fn of handlers.get("before_agent_start") || []) await fn({});
assert.equal(registrations.length, beforeConfigured + 1);
assert.equal(registrations.at(-1).provider.models[0].contextWindow, 48000);
virtualModel = "unrelated-model";
for (const fn of handlers.get("before_agent_start") || []) await fn({});
assert.equal(registrations.length, beforeConfigured + 1);
virtualModel = "test-model";
configuredSource = "unknown";
for (const fn of handlers.get("before_agent_start") || []) await fn({});
assert.equal(registrations.length, beforeConfigured + 1);
configuredContext = 0;
modelMetadataStatus = 200;
console.log("Pi context boundary tests: PASS");

// Explicit environment references must resolve before any network request.
// A missing token must not be forwarded as a literal or as no authentication.
mockLoadedContext = 8192;
mockMaxContext = 32768;
const envName = "JACK_TEST_PROVIDER_TOKEN_REFERENCE";
fs.writeFileSync(path.join(cfgDir, "jack-kernel.json"),
  JSON.stringify({url: "http://127.0.0.1:65530", token: "$" + envName}), "utf8");
delete process.env[envName];
const beforeUnresolved = registrations.length;
const beforeUnresolvedRequests = healthAuth.length;
for (const fn of handlers.get("before_agent_start") || []) await fn({});
assert.equal(registrations.length, beforeUnresolved);
assert.equal(healthAuth.length, beforeUnresolvedRequests);
process.env[envName] = "";
for (const fn of handlers.get("before_agent_start") || []) await fn({});
assert.equal(registrations.length, beforeUnresolved);
assert.equal(healthAuth.length, beforeUnresolvedRequests);
process.env[envName] = "synthetic-test-token";
for (const fn of handlers.get("before_agent_start") || []) await fn({});
assert.equal(registrations.length, beforeUnresolved + 1);
assert.equal(registrations.at(-1).provider.apiKey, "synthetic-test-token");
assert.equal(healthAuth.at(-1), "Bearer synthetic-test-token");
delete process.env[envName];
console.log("Pi explicit environment reference resolution: PASS");
// Vision is advertised only when the resolved provider reports support.
fs.writeFileSync(path.join(cfgDir, "jack-kernel.json"), JSON.stringify({}), "utf8");
mockVision = true;
for (const fn of handlers.get("before_agent_start") || []) await fn({});
assert.deepEqual(registrations.at(-1).provider.models[0].input, ["text", "image"]);
mockVision = "true";
for (const fn of handlers.get("before_agent_start") || []) await fn({});
assert.deepEqual(registrations.at(-1).provider.models[0].input, ["text"]);
// Authorization failures never fall back to the old health endpoint.
identityStatus = 401;
const priorLegacy = legacyHealthRequests;
const priorRegistrations = registrations.length;
for (const fn of handlers.get("before_agent_start") || []) await fn({});
assert.equal(legacyHealthRequests, priorLegacy);
assert.equal(registrations.length, priorRegistrations);
identityStatus = 404;
for (const fn of handlers.get("before_agent_start") || []) await fn({});
assert.equal(legacyHealthRequests, priorLegacy + 1);
assert.equal(registrations.length, priorRegistrations + 1);
// Exercise the separate image session after the existing runtime/outcome
// lifecycle assertions; a real session transition must clear old ownership.
// Multimodal tool envelopes must retain the original result identity, not
// become a new user task. Exercise the installed provider hook as well as
// the pure adapter, including negative and replay cases.
const nativeImage = {type: "image", mimeType: "image/png", data: "AA=="};
const nativeImage2 = {type: "image", mimeType: "image/png", data: "AQ=="};
const wireImage = {type: "image_url", image_url: {url: "data:image/png;base64,AA=="}};
const wireImage2 = {type: "image_url", image_url: {url: "data:image/png;base64,AQ=="}};
const newUser = {role: "user", content: [{type: "text", text: "Inspect this image too"}, wireImage]};
const attachment = {role: "user", content: [
  {type: "text", text: "Attached image(s) from tool result:"}, wireImage, wireImage2]};
const batch = [
  {role: "user", content: "Verify the rendering"},
  {role: "assistant", tool_calls: [{id: "image-a"}, {id: "text-b"}, {id: "image-c"}]},
  {role: "tool", tool_call_id: "image-a", content: "first"},
  {role: "tool", tool_call_id: "text-b", content: "second"},
  {role: "tool", tool_call_id: "image-c", content: "third"},
  attachment,
];
const resultMap = new Map([["image-a", [nativeImage]], ["text-b", []], ["image-c", [nativeImage2]]]);
const beforeImages = JSON.stringify(batch);
const normalized = restoreToolResultImages(batch, resultMap);
assert.equal(normalized.length, 5);
assert.deepEqual(normalized[2].content, [{type: "text", text: "first"}, wireImage]);
assert.deepEqual(normalized[3], batch[3]);
assert.deepEqual(normalized[4].content, [{type: "text", text: "third"}, wireImage2]);
assert.equal(JSON.stringify(batch), beforeImages);
assert.equal(restoreToolResultImages(normalized, resultMap), normalized);
assert.deepEqual(restoreToolResultImages([...batch, newUser], resultMap).at(-1), newUser);
assert.deepEqual(restoreToolResultImages([...batch, attachment], resultMap).at(-1), attachment,
  "A second identical user image must survive normalization");
const incomplete = new Map(resultMap); incomplete.delete("text-b");
assert.equal(restoreToolResultImages(batch, incomplete), batch);
const mismatched = new Map(resultMap); mismatched.set("image-c", [nativeImage]);
assert.equal(restoreToolResultImages(batch, mismatched), batch);
const bareUser = [batch[0], newUser];
assert.equal(restoreToolResultImages(bareUser, resultMap), bareUser);
const unfamiliar = [...batch.slice(0, -1), newUser];
assert.equal(restoreToolResultImages(unfamiliar, resultMap), unfamiliar);
const imageCtx = {...outcomeCtx, sessionManager: {getSessionId: () => "image-session", getBranch: () => []}};
for (const [id, content] of resultMap) {
  for (const fn of handlers.get("tool_execution_end") || []) {
    fn({toolCallId: id, isError: false, result: {content}}, imageCtx);
  }
}
const normalizedProposals = (handlers.get("before_provider_request") || [])
  .map(fn => fn({payload: {messages: batch}}, imageCtx)).filter(Boolean);
assert.equal(normalizedProposals.length, 1);
assert.equal(normalizedProposals[0].messages.at(-1).role, "tool");
assert.deepEqual(normalizedProposals[0].messages[2].content, normalized[2].content);
assert.deepEqual(normalizedProposals[0].messages[4].content, normalized[4].content);
assert.equal(normalizedProposals[0].messages[4].is_error, false);
assert.equal((handlers.get("before_provider_request") || [])
  .map(fn => fn({payload: {messages: batch}}, otherSession)).filter(Boolean).length, 0,
  "Another session cannot borrow live image provenance");
console.log("Pi multimodal tool result ownership: PASS");

// Independently load a managed provider instance and use the real extension
// registration/activation and authenticated MCP dispatch hooks.
identityStatus = 200;
activeMode = "inspector";
managedMetadata = true;
process.env.JACK_PI_MANAGED_LOCAL = "1";
process.env.JACK_PI_EXPECTED_LANE_ID = "lane-agentic-01";
process.env.JACK_PI_JACK_TOKEN = "metadata-test-token";
fs.writeFileSync(path.join(runtimeRegistry, "runtime-agentic-01.json"), JSON.stringify({
  runtime_id: "runtime-agentic-01", lane_id: "lane-agentic-01",
  endpoint: {actual_host: "127.0.0.1", actual_port: actualPort},
}));
healthRuntimeId = "runtime-agentic-01";
const managedHandlers = new Map();
const managedBus = new EventEmitter();
const managedTools = new Map();
let selectedTools = [...defaultPiTools];
const metadataName = "mcp__jack_inspector__file_metadata";
const managedPi = {
  getSettings: () => piSettings,
  events: {
    on(name, fn) {
      managedBus.on(name, fn);
      return () => managedBus.off(name, fn);
    },
    emit(name, payload) { managedBus.emit(name, payload); },
  },
  getActiveTools: () => [...selectedTools],
  getAllTools: () => [...[...defaultPiTools, "ls", "find", "grep"].map(name => ({
    name, sourceInfo: {source: "builtin", path: "<builtin:" + name + ">"},
  })), ...managedTools.values()],
  setActiveTools(names) { selectedTools = [...names]; },
  registerTool(definition) { assert(!managedTools.has(definition.name)); managedTools.set(definition.name, definition); },
  registerProvider() {},
  on(name, handler) {
    if (!managedHandlers.has(name)) managedHandlers.set(name, []);
    managedHandlers.get(name).push(handler);
  },
};
const {default: managedInstall} = await import(pathToFileURL(modulePath).href + "?managed-metadata");
await managedInstall(managedPi);
const managedCtx = {...outcomeCtx, model: {provider: "jack-kernel", id: "test-model"}};
// Stock Pi's structured system-prompt options distinguish automatic shared
// discovery from native, package and explicitly supplied resources.
const sharedBase = path.join(tempHome, ".agents");
const projectSharedBase = path.join(tempHome, "project", ".agents");
const makeSkill = (name, baseDir, scope = "user", source = "auto", origin = "top-level") => {
  const filePath = path.join(baseDir, "skills", name, "SKILL.md");
  return {name, filePath, description: "fixture", disableModelInvocation: false,
    sourceInfo: {path: filePath, baseDir, scope, source, origin}};
};
const sharedCanvas = makeSkill("canvas", sharedBase);
const sharedProject = makeSkill("project-skill", projectSharedBase, "project");
const nativeSkill = makeSkill("canvas", cfgDir);
const explicitSkill = makeSkill("explicit-shared", sharedBase, "user", "local");
const optInSkill = makeSkill("opt-in", sharedBase);
const packageSkill = makeSkill("package-skill", sharedBase, "user", "package-name", "package");
const unknownSkill = {...sharedCanvas, name: "unknown", sourceInfo: undefined};
const originalSkills = [sharedCanvas, sharedProject, nativeSkill, explicitSkill, optInSkill, packageSkill, unknownSkill];
piSettings = {skills: ["+" + optInSkill.filePath]};
const startWithSkills = async (ctx, extra = {}) => {
  // Pi normalizes fresh prompt options for each run, retaining its own skill
  // registry and explicit /skill commands separately from advertisement.
  const event = {systemPromptOptions: {skills: [...originalSkills], ...extra}};
  for (const fn of managedHandlers.get("before_agent_start") || []) await fn(event, ctx);
  return event.systemPromptOptions.skills;
};
assert.deepEqual(await startWithSkills(managedCtx), [nativeSkill, explicitSkill, optInSkill, packageSkill, unknownSkill]);
assert.deepEqual(await startWithSkills({...managedCtx, model: {provider: "other"}}), originalSkills);
assert.deepEqual(await startWithSkills(managedCtx, {forceSystemPrompt: "user supplied override"}), originalSkills);
assert.equal(originalSkills.length, 7, "Pi's original catalog must not be mutated");
const renderSkill = skill => "<skill>\n  <name>" + skill.name + "</name>\n  <description>" +
  skill.description + "</description>\n  <location>" + skill.filePath + "</location>\n</skill>";
const renderedPrompt = "Keep caller instructions exactly.\n<available_skills>\n" +
  originalSkills.map(renderSkill).join("\n") + "\n</available_skills>\nKeep the footer.";
const renderedEvent = {systemPrompt: renderedPrompt, systemPromptOptions: {skills: [...originalSkills]}};
let replacement;
for (const fn of managedHandlers.get("before_agent_start") || []) replacement = await fn(renderedEvent, managedCtx);
assert.equal(replacement.systemPrompt, renderedPrompt.replace(renderSkill(sharedCanvas), "").replace(renderSkill(sharedProject), ""));
for (const skill of [nativeSkill, explicitSkill, optInSkill, packageSkill, unknownSkill]) {
  assert(replacement.systemPrompt.includes(renderSkill(skill)));
}
const ambiguousPrompt = renderedPrompt + "\n<available_skills></available_skills>";
for (const prompt of [ambiguousPrompt, "Explicit caller text: " + sharedCanvas.filePath]) {
  const e = {systemPrompt: prompt, systemPromptOptions: {skills: [...originalSkills]}};
  for (const fn of managedHandlers.get("before_agent_start") || []) assert.equal(await fn(e, managedCtx), undefined);
}

piSettings = {};
for (const fn of managedHandlers.get("before_agent_start") || []) await fn({}, managedCtx);
assert(selectedTools.includes(metadataName));
assert(["read", "ls", "find", "grep"].every(name => selectedTools.includes(name)));
assert.equal(managedTools.size, 1);
const definition = managedTools.get(metadataName);
assert.deepEqual(definition.parameters.required, ["path"]);
const result = await definition.execute("metadata-call", {path: "clock.html"}, undefined, undefined, managedCtx);
assert.equal(JSON.parse(result.content[0].text).size_bytes, 7699);
assert.equal(metadataRequests.at(-1).body.params.name, "file_metadata");
assert.equal(metadataRequests.at(-1).auth, "Bearer metadata-test-token");
assert.equal(metadataRequests.filter(r => r.body.method === "tools/list").length, 1);
// While identity is being revalidated, metadata admission and execution must
// wait without restoring stale authority or issuing a premature read.
let releaseIdentity;
holdIdentity = new Promise(resolve => { releaseIdentity = resolve; });
const refresh = Promise.all((managedHandlers.get("message_end") || []).map(fn =>
  fn({message: {role: "assistant"}}, managedCtx)));
const pendingHook = Promise.all((managedHandlers.get("tool_call") || []).map(fn =>
  fn({toolName: metadataName, input: {path: "clock.html"}}, managedCtx)));
const pendingRead = definition.execute("metadata-refresh-call", {path: "clock.html"}, undefined, undefined, managedCtx);
releaseIdentity();
holdIdentity = null;
await refresh;
assert(!(await pendingHook).some(outcome => outcome?.block));
assert.equal((await pendingRead).content[0].type, "text");

await assert.rejects(() => definition.execute("wrong-provider", {path: "clock.html"}, undefined, undefined, {...managedCtx, model: {provider: "other"}}));
await assert.rejects(() => definition.execute("bad-args", {path: "clock.html", command: "write"}, undefined, undefined, managedCtx));
managedMetadata = false;
for (const fn of managedHandlers.get("before_agent_start") || []) await fn({}, managedCtx);
assert(!selectedTools.includes(metadataName));
await assert.rejects(() => definition.execute("stale", {path: "clock.html"}, undefined, undefined, managedCtx));
// Exercise the actual managed recall registration, execution and refresh path.
managedRecall = true;
for (const fn of managedHandlers.get("before_agent_start") || []) await fn({}, managedCtx);
const recall = managedTools.get("jack_recall_evidence");
assert(recall && selectedTools.includes(recall.name));
for (const fn of managedHandlers.get("agent_start") || []) await fn({}, managedCtx);
for (const fn of managedHandlers.get("before_provider_request") || []) {
  fn({payload: {messages: [{role: "tool", tool_call_id: "past", content: exactText}]}}, managedCtx);
}
const invokeRecall = ctx => recall.execute("recall-call", recallArgs, undefined, undefined, ctx);
assert.equal((await invokeRecall(managedCtx)).content[0].text, exactText);
identityStatus = 503;
for (const fn of managedHandlers.get("before_agent_start") || []) await fn({}, managedCtx);
await assert.rejects(() => invokeRecall(managedCtx));
identityStatus = 200;
for (const fn of managedHandlers.get("before_agent_start") || []) await fn({}, managedCtx);
assert.equal((await invokeRecall(managedCtx)).content[0].text, exactText);
await assert.rejects(() => invokeRecall({...managedCtx, sessionManager: {getSessionId: () => "different-session"}}));
for (const fn of managedHandlers.get("agent_end") || []) await fn({}, managedCtx);
await assert.rejects(() => invokeRecall(managedCtx));
managedRecall = false;
for (const fn of managedHandlers.get("before_agent_start") || []) await fn({}, managedCtx);
// Integrate the actual two Jack extensions and exercise Pi's documented
// transform chaining/handled short-circuit in both input hook orders.
const bridgeModule = path.join(tempHome, "pi-control-bridge.mjs");
fs.copyFileSync(path.join(root, "Pi", "pi-control-bridge.ts"), bridgeModule);
const bridgeRegistry = path.join(tempHome, "managed-bridge-registry");
process.env.JACK_PI_CONTROL_PORT = "0";
process.env.JACK_PI_CONTROL_TOKEN = "managed-settlement-test";
process.env.JACK_PI_CONTROL_REGISTRY_DIR = bridgeRegistry;
const sent = [];
managedPi.registerCommand = () => {};
managedPi.sendUserMessage = content => sent.push(content);
const { default: installBridge } = await import(pathToFileURL(bridgeModule).href);
await installBridge(managedPi);
async function emitManaged(name, event, ctx = managedCtx) {
  for (const fn of managedHandlers.get(name) || []) await fn(event, ctx);
}
async function inputManaged(event, ctx, reversed) {
  let current = event;
  let transformed;
  const hooks = [...managedHandlers.get("input")];
  if (reversed) hooks.reverse();
  for (const fn of hooks) {
    const result = await fn(current, ctx);
    if (result?.action === "handled") return result;
    if (result?.action === "transform") {
      transformed = result;
      current = {...current, text: result.text};
    }
  }
  return transformed ?? {action: "continue"};
}
const idleCtx = {...managedCtx, isIdle: () => true};
await emitManaged("session_start", {}, idleCtx);
const manifestFile = fs.readdirSync(bridgeRegistry).find(name => name.endsWith(".json"));
const manifest = JSON.parse(fs.readFileSync(path.join(bridgeRegistry, manifestFile), "utf8"));
const bridgeRoot = "http://127.0.0.1:" + manifest.actual_port;
const bridgeHeaders = {Authorization: "Bearer managed-settlement-test", "Content-Type": "application/json"};
async function submit(prompt) {
  const reply = await fetch(bridgeRoot + "/v1/tasks", {
    method: "POST", headers: bridgeHeaders, body: JSON.stringify({prompt})
  });
  assert.equal(reply.status, 202);
  return reply.json();
}
async function bridgeStatus() {
  return (await fetch(bridgeRoot + "/v1/status", {headers: bridgeHeaders})).json();
}
try {
  for (const reversed of [false, true]) {
    const task = await submit("reject managed dispatch");
    const wire = sent.at(-1);
    const wrong = {...idleCtx, model: {provider: "other"}};
    // A different input is not the bridge's dispatch.
    assert.equal((await inputManaged({source: "interactive", text: "reject managed dispatch"}, wrong, reversed)).action, "handled");
    assert.equal((await bridgeStatus()).status, "queued");
    assert.equal((await inputManaged({source: "extension", text: wire}, wrong, reversed)).action, "handled");
    const rejected = await bridgeStatus();
    assert.equal(rejected.id, task.id);
    assert.equal(rejected.status, "failed");
    assert.equal(rejected.runOpen, false);
    assert.equal(rejected.runEpoch, null);
    assert.ok(rejected.runId && rejected.settledAt);
    assert.match(rejected.error, /Managed Jack connection unavailable/);

    const next = await submit("continue independent work");
    const accepted = await inputManaged({source: "extension", text: sent.at(-1)}, idleCtx, reversed);
    assert.deepEqual(accepted, {action: "transform", text: "continue independent work"});
    await emitManaged("before_agent_start", {prompt: accepted.text}, managedCtx);
    await emitManaged("agent_start", {}, managedCtx);
    await emitManaged("message_end", {message: {role: "assistant", content: "done", stopReason: "stop"}}, managedCtx);
    await emitManaged("agent_end", {}, managedCtx);
    await emitManaged("agent_settled", {}, idleCtx);
    const completed = await bridgeStatus();
    assert.equal(completed.id, next.id);
    assert.equal(completed.status, "completed");
    assert.ok(completed.settledAt);
  }
} finally {
  await emitManaged("session_shutdown", {}, idleCtx);
  delete process.env.JACK_PI_CONTROL_PORT;
  delete process.env.JACK_PI_CONTROL_TOKEN;
  delete process.env.JACK_PI_CONTROL_REGISTRY_DIR;
}
delete process.env.JACK_PI_MANAGED_LOCAL;
delete process.env.JACK_PI_EXPECTED_LANE_ID;
delete process.env.JACK_PI_JACK_TOKEN;
console.log("Managed Pi Inspector guarded metadata routing: PASS");

await new Promise((resolve) => server.close(resolve));
console.log("Pi provider runtime binding harness: PASS");
