import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const bridgeTs = path.join(root, "Pi", "pi-control-bridge.ts");
const tempHome = fs.mkdtempSync(path.join(os.tmpdir(), "jack-pi-retry-recovery-"));
const port = 19000 + (process.pid % 1000);
const token = "retry-recovery-test-token";
const cfgDir = path.join(tempHome, ".pi", "agent");
fs.mkdirSync(cfgDir, { recursive: true });
fs.writeFileSync(
  path.join(cfgDir, "jack-kernel.json"),
  JSON.stringify({ controlPort: port, controlToken: token }),
);
process.env.HOME = tempHome;
process.env.USERPROFILE = tempHome;

const bridgeMjs = path.join(tempHome, "pi-control-bridge.mjs");
fs.copyFileSync(bridgeTs, bridgeMjs);

const handlers = new Map();
const sent = [];
let idle = true;

function on(name, fn) {
  if (!handlers.has(name)) handlers.set(name, []);
  handlers.get(name).push(fn);
}

const context = {
  isIdle: () => idle,
  abort: () => {},
  newSession: async () => {},
};

async function emit(name, event = {}, ctx = context) {
  let result;
  for (const fn of handlers.get(name) || []) {
    const next = await fn(event, ctx);
    if (next !== undefined) result = next;
  }
  return result;
}

const pi = {
  on,
  registerCommand: () => {},
  sendUserMessage: (content, options) => sent.push({ content, options }),
};

const { default: installBridge } = await import(
  pathToFileURL(bridgeMjs).href + `?v=${Date.now()}`
);
await installBridge(pi);
await emit("session_start", { reason: "startup" });

const headers = {
  Authorization: `Bearer ${token}`,
  "Content-Type": "application/json",
};

async function waitForServer() {
  for (let i = 0; i < 100; i++) {
    try {
      const response = await fetch(`http://127.0.0.1:${port}/v1/status`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (response.status === 200) return;
    } catch {}
    await new Promise((resolve) => setTimeout(resolve, 10));
  }
  throw new Error("bridge server did not start");
}

await waitForServer();

try {
  const prompt = "Retry recovery should finish completed.";
  const submit = await fetch(`http://127.0.0.1:${port}/v1/tasks`, {
    method: "POST",
    headers,
    body: JSON.stringify({ prompt }),
  });
  assert.equal(submit.status, 202);
  const queued = await submit.json();
  assert.equal(queued.status, "queued");
  assert.equal(sent.length, 1);

  const input = await emit("input", {
    text: sent[0].content,
    source: "extension",
    streamingBehavior: "followUp",
  });
  assert.equal(input.action, "transform");
  assert.equal(input.text, prompt);

  idle = false;
  await emit("before_agent_start", { prompt: input.text });
  await emit("agent_start", {});

  // Epoch 1 ends with a transient assistant transport failure. Pi is allowed to
  // retry the same controlled operation before agent_settled.
  await emit("message_end", {
    message: {
      role: "assistant",
      content: [],
      stopReason: "error",
      errorMessage: "Connection error.",
    },
  });
  await emit("agent_end", { messages: [], willRetry: true });

  // The automatic retry opens epoch 2 under the same immutable run id and
  // succeeds. The recovered final assistant outcome must supersede the transient
  // epoch-1 assistant error for terminal task disposition.
  await emit("agent_start", {});
  await emit("message_end", {
    message: {
      role: "assistant",
      content: "retry recovered",
      stopReason: "stop",
    },
  });
  await emit("agent_end", { messages: [], willRetry: false });

  idle = true;
  await emit("agent_settled", {});

  const statusResponse = await fetch(`http://127.0.0.1:${port}/v1/status`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  assert.equal(statusResponse.status, 200);
  const status = await statusResponse.json();

  assert.equal(status.status, "completed");
  assert.equal(status.runOpen, false);
  assert.equal(status.runEpoch, 2);
  assert.ok(status.settledAt);
  assert.equal(status.error, undefined);
  assert.equal(status.final?.content, "retry recovered");
  assert.equal(status.finalRunEpoch, 2);

  // Physical settlement and answer completion are separate. A known
  // incomplete response must not become success, but useful partial
  // content remains accessible and the settled worker can accept new work.
  for (const scenario of [
    {message: {role: "assistant", content: "partial answer", stopReason: "length"},
     settlement: {}, error: /incomplete: length/},
    {message: {role: "assistant", content: "useful incomplete handoff", stopReason: "operational_incomplete"},
     settlement: {}, error: /incomplete: operational_incomplete/},
    {message: {role: "assistant", content: "partial", stopReason: "aborted"},
     settlement: {}, error: /incomplete: aborted/},
    {message: {role: "assistant", content: "tool proposal", stopReason: "toolUse"},
     settlement: {}, error: /unfinished tool continuation/},
    {message: {role: "assistant", content: "prior answer", stopReason: "stop"},
     settlement: {aborted: true}, error: /controlled run was aborted/},
    {message: null, settlement: {}, error: /without an observed assistant result/},
    {message: {role: "assistant", content: "earlier useful answer", stopReason: "stop"},
     nextEpoch: true, settlement: {}, error: /later run epoch without an observed assistant result/},
    {message: {role: "assistant", content: "new independent task done", stopReason: "stop"},
     settlement: {}, error: null},
  ]) {
    const reply = await fetch(`http://127.0.0.1:${port}/v1/tasks`, {
      method: "POST", headers, body: JSON.stringify({prompt: "Exercise terminal settlement"}),
    });
    assert.equal(reply.status, 202);
    const task = await reply.json();
    const nextInput = await emit("input", {text: sent.at(-1).content, source: "extension"});
    assert.equal(nextInput.action, "transform");
    idle = false;
    await emit("before_agent_start", {prompt: nextInput.text});
    await emit("agent_start", {});
    if (scenario.message) await emit("message_end", {message: scenario.message});
    await emit("agent_end", {messages: [], willRetry: Boolean(scenario.nextEpoch)});
    if (scenario.nextEpoch) {
      await emit("agent_start", {});
      // The previous answer is useful, but this is now a distinct observed
      // continuation epoch and no new assistant result was observed.
      const duringRetry = await (await fetch(`http://127.0.0.1:${port}/v1/status`, {headers})).json();
      assert.equal(duringRetry.runEpoch, 2);
      assert.equal(duringRetry.finalRunEpoch, 1);
      assert.deepEqual(duringRetry.final, scenario.message);
      await emit("agent_end", {messages: [], willRetry: false});
    }
    idle = true;
    await emit("agent_settled", scenario.settlement);
    const terminal = await (await fetch(`http://127.0.0.1:${port}/v1/status`, {headers})).json();
    assert.equal(terminal.id, task.id);
    assert.equal(terminal.status, scenario.error ? "failed" : "completed");
    assert.equal(terminal.runOpen, false);
    assert.ok(terminal.settledAt);
    assert.deepEqual(terminal.final, scenario.message);
    assert.equal(terminal.runEpoch, scenario.nextEpoch ? 2 : 1);
    assert.equal(terminal.finalRunEpoch, scenario.message ? 1 : undefined);
    if (scenario.error) assert.match(terminal.error, scenario.error);
    else assert.equal(terminal.error, undefined);
  }

  console.log("PI CONTROL BRIDGE RETRY RECOVERY: PASS");
} finally {
  await emit("session_shutdown", { reason: "test-complete" });
}
