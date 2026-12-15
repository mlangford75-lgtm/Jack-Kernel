import assert from "node:assert/strict";
import fs from "node:fs";
import http from "node:http";
import os from "node:os";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const home = fs.mkdtempSync(path.join(os.tmpdir(), "jack-pi-edit-policy-"));
const registry = path.join(home, "registry");
fs.mkdirSync(path.join(home, ".pi", "agent"), { recursive: true });
fs.mkdirSync(registry, { recursive: true });
process.env.HOME = home;
process.env.USERPROFILE = home;
process.env.JACK_PI_JACK_RUNTIME_REGISTRY_DIR = registry;
process.env.JACK_PI_JACK_RUNTIME_ID = "runtime-edit-policy";
delete process.env.JACK_PI_JACK_URL;
delete process.env.JACK_PI_JACK_TOKEN;

process.env.JACK_PI_NATIVE_EDIT_EXPERIMENT = "0";
const admission = [];
let admissionOutcome = "ALLOW";
let admissionStatus = 200;
const server = http.createServer(async (req, res) => {
  res.setHeader("Content-Type", "application/json");
  if (req.url === "/health") {
    res.end(JSON.stringify({ runtime_id: "runtime-edit-policy", lane_id: "lane-edit-policy" }));
  } else if (req.url === "/api/v1/models") {
    res.end(JSON.stringify({ models: [{
      key: "test-model", display_name: "Test Model", max_context_length: 32768,
      loaded_instances: [{ config: { context_length: 16384 } }],
    }] }));
  } else if (req.url === "/jack/security/path-admission") {
    const chunks = [];
    for await (const chunk of req) chunks.push(chunk);
    const body = JSON.parse(Buffer.concat(chunks).toString("utf8"));
    admission.push(body);
    res.statusCode = admissionStatus;
    res.end(JSON.stringify({
      protocol_version: 1,
      runtime_id: "runtime-edit-policy",
      lane_id: "lane-edit-policy",
      tool_call_id: body.tool_call_id,
      outcome: admissionOutcome,
      contract_applied: true,
    }));
  } else { res.statusCode = 404; res.end("{}"); }
});
await new Promise(resolve => server.listen(0, "127.0.0.1", resolve));
fs.writeFileSync(path.join(registry, "runtime-edit-policy.json"),
  JSON.stringify({runtime_id:"runtime-edit-policy", endpoint: {
    actual_host:"127.0.0.1", actual_port:server.address().port}}));

const modulePath = path.join(home, "jack-kernel.mjs");
fs.copyFileSync(path.join(root, "Pi", "jack-kernel.ts"), modulePath);
const handlers = new Map();
let active = ["read", "edit", "write", "bash"];
let toolSource = "builtin";
let toolPath = "<builtin:edit>";
const pi = {
  registerProvider() {},
  on(name, handler) { const group = handlers.get(name) || []; group.push(handler); handlers.set(name, group); },
  getActiveTools() { return [...active]; },
  setActiveTools(tools) { active = [...tools]; },
  getAllTools() { return [{name:"edit", sourceInfo:{source:toolSource, path:toolPath}}]; },
};
const { default: install } = await import(pathToFileURL(modulePath).href);
await install(pi);
const start = handlers.get("before_agent_start")[0];
const call = handlers.get("tool_call")[0];
const jackCtx = {model:{provider:"jack-kernel"},cwd:"D:\\Projects",
  sessionManager:{getSessionId:()=>"edit-test-session"}};
const otherCtx = {model:{provider:"other"},cwd:"D:\\Projects"};
const editRequest = {toolName:"edit",toolCallId:"edit-1",input:{path:"file.py",oldText:"a",newText:"b"}};

const nativeStartEvent = {
  systemPrompt:"Original Pi system prompt",
  systemPromptOptions:{promptGuidelines:["Original guideline"]},
};
const nativePrompt = await start(nativeStartEvent,jackCtx);
assert.equal(active.includes("edit"),false,"native edit must be removed from active tools");
assert.equal(nativeStartEvent.systemPromptOptions.promptGuidelines.length,2,"native edit alternative must be in model prompt");
assert.match(nativeStartEvent.systemPromptOptions.promptGuidelines[1],/write tool/);
assert.match(nativePrompt?.systemPrompt || "",/built-in edit tool is disabled/);
assert.match(nativePrompt?.systemPrompt || "",/read the file back to verify/);
assert.equal((nativePrompt.systemPrompt.match(/built-in edit tool is disabled/g)||[]).length,1,
  "native restriction must be inserted exactly once");
let result=await call(editRequest,jackCtx);
assert.equal(result?.block,true);
assert.match(result.reason,/built-in edit tool is disabled/);
assert.equal(admission.length,0,"rejected builtin must not reach executor admission");

await start({},otherCtx);
assert.equal(active.includes("edit"),true,"non-Jack provider's original tool selection must be restored");

toolSource="extension";
toolPath="~/.pi/agent/extensions/alternative-editor.ts";
const extensionStartEvent = {systemPromptOptions:{promptGuidelines:["Original guideline"]}};
const extensionPrompt = await start(extensionStartEvent,jackCtx);
assert.equal(extensionPrompt,undefined,"replacement edit must not receive native-only prompt");
assert.equal(active.includes("edit"),true,"extension override must stay exposed");
assert.deepEqual(extensionStartEvent.systemPromptOptions.promptGuidelines,["Original guideline"],"extension must not be given native edit restriction");
result=await call(editRequest,jackCtx);
assert.equal(result,undefined,"extension override goes through normal admission");
assert.equal(admission.length,1);
assert.equal(admission[0].tool_name,"edit");

// Repeated starts must not accumulate duplicate native-only instructions.
toolSource="builtin";
toolPath="<builtin:edit>";
const alreadyGuidedEvent = {
  systemPrompt:"Original Pi system prompt\\n\\nPi's built-in edit tool is disabled by Jack. Read the existing file, use the available write tool to save the complete updated contents or another authorized patch/script tool, then read the file back to verify. Do not retry Pi's built-in edit. Third-party replacement edit tools are allowed.",
  systemPromptOptions:{promptGuidelines:[]},
};
const repeatedPrompt = await start(alreadyGuidedEvent,jackCtx);
assert.equal(repeatedPrompt,undefined,"native guidance must not duplicate on repeated starts");
toolSource="extension";
toolPath="~/.pi/agent/extensions/alternative-editor.ts";
await start({systemPrompt:"Other Pi prompt"},jackCtx);

toolSource="sdk";
toolPath="sdk:edit";
await start({},jackCtx);
assert.equal(active.includes("edit"),true,"SDK-registered edit must remain available");
result=await call(editRequest,jackCtx);
assert.equal(result,undefined,"SDK editor must not be blocked by native-only policy");
assert.equal(admission.length,2);

toolSource="unknown";
toolPath="";
await start({},jackCtx);
assert.equal(active.includes("edit"),true,"unknown-origin edit must remain available");
result=await call(editRequest,jackCtx);
assert.equal(result,undefined,"ambiguous origin cannot justify banning an editor");
assert.equal(admission.length,3);

toolSource="builtin";
toolPath="<builtin:other>";
await start({},jackCtx);
assert.equal(active.includes("edit"),true,"nonmatching builtin path must not be treated as native edit");
result=await call(editRequest,jackCtx);
assert.equal(result,undefined,"only exact builtin:edit can be blocked");
assert.equal(admission.length,4);

toolSource="extension";
toolPath="~/.pi/agent/extensions/alternative-editor.ts";
await start({},jackCtx);
assert.equal(active.includes("edit"),true,"third-party replacement remains available");
// Unset the explicit opt-out: native edit is now enabled by default.
// Previously hidden tools are restored; independently disabled tools are not added.
toolSource="builtin";
toolPath="<builtin:edit>";
await start({},jackCtx);
assert.equal(active.includes("edit"),false);
delete process.env.JACK_PI_NATIVE_EDIT_EXPERIMENT;
const experimentEvent = {systemPromptOptions:{promptGuidelines:["Original guideline"]}};
assert.equal(await start(experimentEvent,jackCtx),undefined);
assert.deepEqual(experimentEvent.systemPromptOptions.promptGuidelines,["Original guideline"]);
assert.equal(active.includes("edit"),true);
assert.equal(await call(editRequest,jackCtx),undefined);
assert.equal(await call({...editRequest,toolCallId:"edit-2"},jackCtx),undefined);
assert.equal(admission.length,6);
const endHandlers = handlers.get("tool_execution_end");
const beforeRequest = handlers.get("before_provider_request")[0];
const mismatch = {toolName:"edit",toolCallId:"edit-2",isError:true,
  result:{content:[{type:"text",text:"Could not find the exact text in file.py. The old text must match exactly including all whitespace and newlines."}]}};
// Exercise only the outcome handler; lifecycle telemetry is tested separately.
endHandlers[endHandlers.length-1](mismatch,jackCtx);
const payload = {messages:[{role:"tool",tool_call_id:"edit-2",content:"unchanged result"}]};
assert.equal(beforeRequest({payload},jackCtx).messages[0].jack_native_edit_match_failure,true);
assert.equal(beforeRequest({payload},jackCtx).messages[0].content,"unchanged result");
assert.deepEqual(beforeRequest({payload},jackCtx).messages[0],{
  ...payload.messages[0],is_error:true,jack_native_edit_match_failure:true
});
const ordinaryPayload = {messages:[
  {role:"tool",tool_call_id:"plain-failure",content:"all done"},
  {role:"tool",tool_call_id:"plain-success",content:"ERROR in documentation"},
  {role:"tool",tool_call_id:"plain-unknown",content:"error"},
]};
const outcomeHandler = endHandlers[endHandlers.length-1];
outcomeHandler({toolName:"read",toolCallId:"plain-failure",isError:true},jackCtx);
outcomeHandler({toolName:"read",toolCallId:"plain-success",isError:false},jackCtx);
outcomeHandler({toolName:"read",toolCallId:"plain-unknown"},jackCtx);
assert.deepEqual(beforeRequest({payload:ordinaryPayload},jackCtx).messages,[
  {...ordinaryPayload.messages[0],is_error:true},
  {...ordinaryPayload.messages[1],is_error:false},
  ordinaryPayload.messages[2],
],"explicit host outcomes must survive unchanged, irrespective of result text");
assert.equal(beforeRequest({payload:ordinaryPayload},otherCtx),undefined);
assert.equal(beforeRequest({payload:ordinaryPayload},{...jackCtx,
  sessionManager:{getSessionId:()=>"different-session"}}),undefined);

assert.equal(beforeRequest({payload:{messages:[{role:"tool",tool_call_id:"edit-1"}]}},jackCtx),undefined);
endHandlers[endHandlers.length-1]({...mismatch,toolCallId:"unadmitted"},jackCtx);
const unadmitted = beforeRequest({payload:{messages:[{role:"tool",tool_call_id:"unadmitted"}]}},jackCtx);
assert.equal(unadmitted.messages[0].jack_native_edit_match_failure,undefined);
admissionStatus=409;
assert.equal((await call({...editRequest,toolCallId:"stale-edit"},jackCtx))?.block,true);
admissionStatus=200;
admissionOutcome="HARD_INTERRUPT";
let aborted=0;
const forbidden=await call({...editRequest,toolCallId:"forbidden-edit"},{...jackCtx,abort:()=>aborted++});
assert.equal(forbidden?.block,true);
assert.equal(aborted,1);
admissionOutcome="ALLOW";
active=active.filter(name=>name!=="edit");
await start({},jackCtx);
assert.equal(active.includes("edit"),false,"experiment must not grant independently disabled edit");
process.env.JACK_PI_NATIVE_EDIT_EXPERIMENT = "0";
active.push("edit");
await start({},jackCtx);
assert.equal(active.includes("edit"),false);
const count=admission.length;
assert.equal((await call(editRequest,jackCtx))?.block,true);
assert.equal(admission.length,count,"explicit opt-out restores native suppression");
process.env.JACK_PI_NATIVE_EDIT_EXPERIMENT = "1";
await start({},jackCtx);
assert.equal(active.includes("edit"),true,"legacy explicit enable remains supported");
delete process.env.JACK_PI_NATIVE_EDIT_EXPERIMENT;
await new Promise(resolve=>server.close(resolve));
console.log("Pi edit source policy harness: PASS");
