import fs from "fs";
import http from "http";
import os from "os";
import path from "path";
import { randomUUID, timingSafeEqual } from "crypto";

const HOST = "127.0.0.1";
const DEFAULT_CONTROL_PORT = 8013;
const AGENT_DIR = path.join(os.homedir(), ".pi", "agent");
// Match the Kernel's explicit control-configuration override. Portable
// sessions supply a Jack-owned path and never read the user's legacy file.
const explicitConfigPath = String(process.env.JACK_PI_CONTROL_CONFIG || "").trim();
const CONFIG_PATH = explicitConfigPath ? path.resolve(explicitConfigPath)
  : path.join(AGENT_DIR, "jack-kernel.json");
const DEFAULT_REGISTRY_DIR = path.join(AGENT_DIR, "jack-kernel-bridges");
const CONTROL_MARKER_PREFIX = "\u2063JACK_CONTROL_RUN:";
const CONTROL_MARKER_SUFFIX = "\u2063";

function envBool(name, fallback) {
  const raw = process.env[name];
  if (raw === undefined || raw === null || String(raw).trim() === "") return fallback;
  return !["0", "false", "no", "off"].includes(String(raw).trim().toLowerCase());
}

function validPort(value, fallback = DEFAULT_CONTROL_PORT) {
  const port = Number(value);
  return Number.isInteger(port) && port >= 0 && port <= 65535 ? port : fallback;
}

function loadControlConfig() {
  let parsed = {};
  try {
    if (fs.existsSync(CONFIG_PATH)) {
      const raw = fs.readFileSync(CONFIG_PATH, "utf-8");
      parsed = JSON.parse(raw.charCodeAt(0) === 0xfeff ? raw.slice(1) : raw);
    }
  } catch (error) {
    console.error(`[pi-control] Failed to read ${CONFIG_PATH}:`, error);
    parsed = {};
  }

  const envPort = process.env.JACK_PI_CONTROL_PORT;
  const port = validPort(
    envPort !== undefined && String(envPort).trim() !== "" ? envPort : parsed?.controlPort,
    DEFAULT_CONTROL_PORT,
  );
  const envToken = process.env.JACK_PI_CONTROL_TOKEN;
  let token = envToken !== undefined
    ? String(envToken)
    : (typeof parsed?.controlToken === "string" ? parsed.controlToken : "");
  if (token.startsWith("$")) {
    const resolved = process.env[token.slice(1)];
    if (resolved === undefined || !resolved.trim()) {
      // Never authenticate against a literal unresolved reference.
      console.error("[pi-control] Unresolved control-token environment reference; authentication unavailable.");
      token = "";
    } else {
      token = resolved;
    }
  }
  const fallbackDefault = parsed?.controlPortFallback === undefined
    ? true
    : Boolean(parsed.controlPortFallback);
  const fallback = envBool("JACK_PI_CONTROL_PORT_FALLBACK", fallbackDefault);
  const bridgeId = String(
    process.env.JACK_PI_CONTROL_BRIDGE_ID || parsed?.controlBridgeId || "primary"
  ).trim() || "primary";
  const registryDir = String(
    process.env.JACK_PI_CONTROL_REGISTRY_DIR || DEFAULT_REGISTRY_DIR
  ).trim() || DEFAULT_REGISTRY_DIR;

  return { port, token, fallback, bridgeId, registryDir };
}

function json(res, statusCode, payload) {
  const body = JSON.stringify(payload);
  res.writeHead(statusCode, {
    "Content-Type": "application/json; charset=utf-8",
    "Content-Length": Buffer.byteLength(body),
    "Cache-Control": "no-store",
  });
  res.end(body);
}

function parseJsonBody(req, limit = 1024 * 1024) {
  return new Promise((resolve, reject) => {
    let size = 0;
    const chunks = [];
    req.on("data", (chunk) => {
      size += chunk.length;
      if (size > limit) {
        reject(new Error("request body too large"));
        req.destroy();
        return;
      }
      chunks.push(chunk);
    });
    req.on("end", () => {
      try {
        const raw = Buffer.concat(chunks).toString("utf8");
        resolve(raw ? JSON.parse(raw) : {});
      } catch (error) {
        reject(error);
      }
    });
    req.on("error", reject);
  });
}

function taskIsActive(task) {
  return Boolean(task && ["queued", "running", "settling"].includes(task.status));
}

function taskCanCancel(task) {
  return Boolean(task && ["queued", "running"].includes(task.status));
}

function makeWirePrompt(runId, prompt) {
  return `${CONTROL_MARKER_PREFIX}${runId}${CONTROL_MARKER_SUFFIX}${prompt}`;
}

function decodeWirePrompt(text) {
  if (typeof text !== "string" || !text.startsWith(CONTROL_MARKER_PREFIX)) return null;
  const end = text.indexOf(CONTROL_MARKER_SUFFIX, CONTROL_MARKER_PREFIX.length);
  if (end < 0) return null;
  const runId = text.slice(CONTROL_MARKER_PREFIX.length, end);
  if (!runId) return null;
  return {
    runId,
    prompt: text.slice(end + CONTROL_MARKER_SUFFIX.length),
  };
}

function cloneBinding(binding) {
  if (!binding) return null;
  return {
    taskId: String(binding.taskId),
    runId: String(binding.runId),
    runEpoch: Number(binding.runEpoch || 1),
  };
}

function taskSnapshot(task, controlRun = null, activeRun = null) {
  if (!task) return { status: "idle" };
  const snapshot = {
    id: task.id,
    status: task.status,
    createdAt: task.createdAt,
    toolErrors: Array.isArray(task.toolErrors) ? [...task.toolErrors] : [],
    final: task.final ?? null,
    ...(task.finalRunEpoch != null ? { finalRunEpoch: task.finalRunEpoch } : {}),
    runId: controlRun?.runId ?? task.runId ?? null,
    runEpoch: activeRun?.runEpoch ?? controlRun?.lastEpoch ?? task.runEpoch ?? null,
    runOpen: Boolean(controlRun),
  };
  if (task.endedAt) snapshot.endedAt = task.endedAt;
  if (task.settledAt) snapshot.settledAt = task.settledAt;
  if (task.error) {
    const errorEpoch = Number(task.errorRunEpoch || 0);
    const activeEpoch = Number(activeRun?.runEpoch || 0);
    if (task.status === "running" &&
        activeEpoch > 0 &&
        errorEpoch > 0 &&
        errorEpoch < activeEpoch) {
      snapshot.priorError = task.error;
      snapshot.priorErrorRunEpoch = errorEpoch;
    } else {
      snapshot.error = task.error;
    }
  }
  return snapshot;
}

function assistantFailure(message) {
  if (!message || message.role !== "assistant") return null;
  if (message.errorMessage) return String(message.errorMessage);
  if (message.error) return typeof message.error === "string" ? message.error : JSON.stringify(message.error);
  if (message.stopReason === "error") return "assistant generation failed";
  if (["length", "max_tokens", "max_output_tokens", "content_filter",
       "operational_incomplete", "aborted"].includes(message.stopReason)) {
    return "assistant generation incomplete: " + message.stopReason;
  }
  return null;
}

function settledAssistantFailure(task, event, settledRun) {
  // Settlement proves the controlled run is closed, not that its last
  // assistant response completed. Retain any observed answer/proposal in
  // task.final for the supervisor; never invent successful completion.
  if (task.error) return task.error;
  if (event?.aborted === true) return "Pi reported that the controlled run was aborted";
  if (!task.final) return "Pi settled without an observed assistant result";
  if (task.finalRunEpoch !== settledRun.runEpoch) {
    return "Pi settled a later run epoch without an observed assistant result; the earlier result is retained";
  }
  if (["toolUse", "tool_calls", "function_call"].includes(task.final.stopReason)) {
    return "Pi settled with an unfinished tool continuation";
  }
  return assistantFailure(task.final);
}

export default async function (pi) {
  const {
    port: preferredPort,
    token,
    fallback: portFallback,
    bridgeId,
    registryDir,
  } = loadControlConfig();
  let controlledTask = null;
  let activeCtx = null;
  let latestCtx = null;
  let shuttingDown = false;
  const sessionInstanceId = randomUUID();
  let sessionReady = false;
  let sessionTransitioning = false;
  let server = null;
  let serverListening = false;
  let actualPort = 0;
  let fallbackUsed = false;
  let fallbackReason = null;
  let bridgeManifestPath = null;

  function bridgeManifestPayload(status) {
    return {
      bridge_id: bridgeId,
      session_instance_id: sessionInstanceId,
      pid: process.pid,
      status,
      host: HOST,
      preferred_port: preferredPort,
      actual_port: actualPort,
      fallback_enabled: Boolean(portFallback),
      fallback_used: Boolean(fallbackUsed),
      fallback_reason: fallbackReason,
      started_at: new Date().toISOString(),
    };
  }

  function writeBridgeManifest(status = "ready") {
    if (!actualPort) return;
    fs.mkdirSync(registryDir, { recursive: true });
    bridgeManifestPath = path.join(registryDir, `${sessionInstanceId}.json`);
    const temp = `${bridgeManifestPath}.${process.pid}.${randomUUID()}.tmp`;
    fs.writeFileSync(temp, JSON.stringify(bridgeManifestPayload(status), null, 2) + "\n", "utf8");
    fs.renameSync(temp, bridgeManifestPath);
  }

  function removeBridgeManifest() {
    if (!bridgeManifestPath) return;
    try {
      if (fs.existsSync(bridgeManifestPath)) fs.unlinkSync(bridgeManifestPath);
    } catch {}
  }

  // Correlation state is deliberately separate from controlledTask. A task UUID
  // does not become event authority merely because it is the current task.
  //
  // pendingDispatch: POST /tasks accepted a controlled task. While unrelated Pi
  // work is still physically open, the bridge owns that queued prompt and does
  // not inject it into Pi. Once Pi is settled, the bridge sends the private wire
  // prompt exactly once. `dispatched` distinguishes bridge-owned queue state from
  // a wire prompt already handed to Pi but not yet consumed by the `input` event.
  //
  // awaitingAgentStart: the marked Pi input has been positively identified.
  // armedAgentStart: before_agent_start for that exact prompt flow has occurred.
  // controlRun: immutable controlled task/run binding lasting until agent_settled.
  // activeRun: one low-level Pi agent_start..agent_end epoch within controlRun.
  let pendingDispatch = null;
  let awaitingAgentStart = null;
  let armedAgentStart = null;
  // The context is captured only at the owned before_agent_start boundary.
  // Cancellation may request an abort there but never infer settlement from it.
  let armedStartContext = null;
  let armedStartAbortRequested = false;
  let controlRun = null;
  let activeRun = null;

  const sseClients = new Set();

  function controlPlaneBusy() {
    return Boolean(
      sessionTransitioning ||
      taskIsActive(controlledTask) ||
      pendingDispatch ||
      awaitingAgentStart ||
      armedAgentStart ||
      controlRun ||
      activeRun
    );
  }

  function eventBinding() {
    return cloneBinding(activeRun);
  }

  function broadcast(eventName, payload, options = {}) {
    const at = new Date().toISOString();
    const binding = options.binding === undefined ? null : cloneBinding(options.binding);
    const taskId = options.taskId !== undefined
      ? options.taskId
      : binding?.taskId ?? null;
    const runId = options.runId !== undefined
      ? options.runId
      : binding?.runId ?? null;
    const runEpoch = options.runEpoch !== undefined
      ? options.runEpoch
      : binding?.runEpoch ?? null;
    const attribution = options.attribution || (binding ? "pi_run_bound" : "none");

    const wrapper = {
      type: eventName,
      task_id: taskId ?? null,
      run_id: runId ?? null,
      run_epoch: runEpoch ?? null,
      attribution,
      data: payload,
      at,
    };
    const frame = `event: ${eventName}\ndata: ${JSON.stringify(wrapper)}\n\n`;
    for (const res of [...sseClients]) {
      try {
        res.write(frame);
      } catch {
        sseClients.delete(res);
      }
    }
  }

  function emitTask(bindingOverride = undefined) {
    if (!controlledTask) return;
    const binding = bindingOverride === undefined
      ? (activeRun || (controlRun ? {
          taskId: controlRun.taskId,
          runId: controlRun.runId,
          runEpoch: controlRun.lastEpoch || 1,
        } : null))
      : bindingOverride;
    const snapshot = taskSnapshot(controlledTask, controlRun, activeRun);
    broadcast("task", snapshot, {
      taskId: controlledTask.id,
      runId: binding?.runId ?? snapshot.runId ?? null,
      runEpoch: binding?.runEpoch ?? snapshot.runEpoch ?? null,
      attribution: "task_state",
    });
  }

  function finishTask(status, error = undefined) {
    if (!controlledTask || ["completed", "failed", "cancelled"].includes(controlledTask.status)) return;
    controlledTask.status = status;
    controlledTask.endedAt = new Date().toISOString();
    if (error) controlledTask.error = String(error);
    emitTask();
  }

  function failCorrelation(reason) {
    if (controlledTask && !["completed", "failed", "cancelled"].includes(controlledTask.status)) {
      finishTask("failed", reason);
    }
    pendingDispatch = null;
    awaitingAgentStart = null;
    armedAgentStart = null;
    armedStartContext = null;
    armedStartAbortRequested = false;
  }

  function abortOwnedStartingRun() {
    if (!armedAgentStart || !armedStartContext || armedStartAbortRequested ||
        activeCtx || activeRun || controlRun ||
        controlledTask?.id !== armedAgentStart.taskId ||
        controlledTask?.status !== "cancelled") return;
    try {
      // Newer Pi counts preparation as busy. Older releases may still report
      // idle here; do not infer that they settled or abort an unrelated run.
      if (armedStartContext.isIdle?.() !== false ||
          typeof armedStartContext.abort !== "function") return;
      armedStartAbortRequested = true;
      armedStartContext.abort();
    } catch {
      armedStartAbortRequested = false;
    }
  }

  function dispatchPendingIfReady() {
    const pending = pendingDispatch;
    if (!pending || pending.dispatched) return { dispatched: false, error: null };

    if (controlledTask?.id !== pending.taskId || controlledTask?.status !== "queued") {
      pendingDispatch = null;
      return { dispatched: false, error: null };
    }

    // activeCtx remains non-null from agent_start until agent_settled for both
    // controlled and unrelated Pi work. Holding the wire prompt here keeps a
    // queued controlled task revocable while unrelated work is still active.
    if (activeCtx || controlRun || activeRun || awaitingAgentStart || armedAgentStart) {
      return { dispatched: false, error: null };
    }

    pending.dispatched = true;
    try {
      pi.sendUserMessage(makeWirePrompt(pending.runId, pending.prompt), { deliverAs: "followUp" });
      return { dispatched: true, error: null };
    } catch (error) {
      pendingDispatch = null;
      const message = error instanceof Error ? error.message : String(error);
      finishTask("failed", message);
      return { dispatched: false, error: message };
    }
  }

  function statusSnapshot() {
    const snapshot = controlledTask
      ? taskSnapshot(controlledTask, controlRun, activeRun)
      : { status: "idle" };

    return {
      ...snapshot,
      sessionReady,
      sessionTransitioning,
      sessionInstanceId,
      bridgeId,
      preferredControlPort: preferredPort,
      actualControlPort: actualPort || null,
      controlPortFallbackEnabled: Boolean(portFallback),
      controlPortFallbackUsed: Boolean(fallbackUsed),
      controlPortFallbackReason: fallbackReason,
    };
  }

  function listenOnce(targetPort) {
    return new Promise((resolve, reject) => {
      const onError = (error) => {
        server.off("error", onError);
        reject(error);
      };

      server.once("error", onError);
      server.listen(targetPort, HOST, () => {
        server.off("error", onError);
        const address = server.address();
        actualPort = typeof address === "object" && address ? Number(address.port) : Number(targetPort);
        serverListening = true;
        resolve();
      });
    });
  }

  async function ensureServerListening() {
    if (serverListening) return;

    try {
      await listenOnce(preferredPort);
    } catch (error) {
      const recoverable = error?.code === "EADDRINUSE";
      if (!portFallback || !recoverable) throw error;
      fallbackUsed = true;
      fallbackReason = "EADDRINUSE";
      await listenOnce(0);
    }

    writeBridgeManifest("ready");
    console.log(
      `[pi-control] Listening on http://${HOST}:${actualPort} ` +
      `(bridgeId=${bridgeId}, preferred=${preferredPort}, fallback=${fallbackUsed ? "yes" : "no"})`
    );

    if (!token) {
      console.error(`[pi-control] controlToken is missing in ${CONFIG_PATH}; all HTTP requests will be unauthorized.`);
    }
  }

  pi.registerCommand("pi-control-new", {
    description: "Start a new Pi session for the local Jack orchestration bridge",
    handler: async (_args, ctx) => {
      try {
        const result = await ctx.newSession();

        // A cancelled replacement leaves this extension instance authoritative.
        // Reopen admission, but retain the same sessionInstanceId so a supervisor
        // cannot mistake cancellation for successful session replacement.
        if (result?.cancelled) {
          sessionTransitioning = false;
          sessionReady = true;
        }
      } catch (error) {
        sessionTransitioning = false;
        sessionReady = true;
        throw error;
      }
    },
  });

  pi.on("session_start", async (event, ctx) => {
    latestCtx = ctx;
    sessionTransitioning = false;

    // Pi binds extension action methods before this lifecycle boundary.
    // Do not expose the HTTP control listener during extension loading.
    await ensureServerListening();
    sessionReady = true;

    broadcast("session", event, { attribution: "none" });
  });

  // Pi exposes input source="extension" for pi.sendUserMessage(). The private
  // marker makes this specific dispatch distinguishable from every other
  // extension-originated message, even when the visible prompts are equal.
  function consumeControlledInput(event, ctx, rejection = null) {
    latestCtx = ctx;
    if (!pendingDispatch?.dispatched || event?.source !== "extension") return;

    const decoded = decodeWirePrompt(event?.text);
    if (!decoded || decoded.runId !== pendingDispatch.runId) return;

    const pending = pendingDispatch;
    pendingDispatch = null;

    // If cancellation wins after wire dispatch but before Pi consumes the marked
    // input, swallow exactly that input. The swallow is the physical-settlement
    // boundary for this pre-start path because the marked prompt can no longer
    // begin model cognition. Pre-dispatch cancellation never reaches this path.
    if (controlledTask?.id !== pending.taskId) {
      return { action: "handled" };
    }
    if (controlledTask.status === "cancelled") {
      controlledTask.runId = controlledTask.runId ?? pending.runId;
      controlledTask.settledAt = controlledTask.settledAt ?? new Date().toISOString();
      emitTask();
      return { action: "handled" };
    }

    if (decoded.prompt !== pending.prompt) {
      failCorrelation("controlled input correlation mismatch");
      return { action: "handled" };
    }

    if (rejection !== null) {
      // The cooperating managed guard is handling this exact input before
      // cognition. No low-level run opened; no abort or timer is necessary.
      controlledTask.runId = pending.runId;
      controlledTask.settledAt = new Date().toISOString();
      finishTask("failed", rejection);
      return { action: "handled" };
    }

    awaitingAgentStart = {
      taskId: pending.taskId,
      runId: pending.runId,
      runEpoch: 1,
    };

    // Strip the private correlation marker before skill/template expansion,
    // persistence, system/context construction, and model inference.
    return { action: "transform", text: pending.prompt };
  }

  const unsubscribeInputDecision = pi.events?.on?.("jack:managed-input-decision", decision => {
    if (typeof decision?.allowed !== "boolean" || typeof decision?.respond !== "function") return;
    const result = consumeControlledInput(
      decision.event, decision.ctx,
      decision.allowed ? null : String(decision.reason || "Managed Jack input rejected.")
    );
    if (result !== undefined) decision.respond(result);
  });
  pi.on("input", async (event, ctx) => {
    // If the managed provider guard participates, it owns the single input
    // decision and will call the bridge with the original marked event.
    // Never defer an unmatched input or expose a marker on legacy adapters.
    const decoded = event?.source === "extension" ? decodeWirePrompt(event.text) : null;
    if (decoded && pendingDispatch?.dispatched && decoded.runId === pendingDispatch.runId &&
        typeof unsubscribeInputDecision === "function") {
      let managedGuard = false;
      pi.events?.emit?.("jack:managed-input-guard-query", { claim() { managedGuard = true; } });
      if (managedGuard) return { action: "continue" };
    }
    return consumeControlledInput(event, ctx);
  });

  pi.on("before_agent_start", async (event, ctx) => {
    latestCtx = ctx;
    // A custom-message run must not acquire the pending controlled user input.
    if (!awaitingAgentStart || event?.messageType === "custom" ||
        activeCtx || activeRun || controlRun) return;
    if (controlledTask?.id !== awaitingAgentStart.taskId ||
        !["queued", "cancelled"].includes(controlledTask.status)) return;
    armedAgentStart = cloneBinding(awaitingAgentStart);
    awaitingAgentStart = null;
    armedStartContext = ctx;
    armedStartAbortRequested = false;
    abortOwnedStartingRun();
  });

  pi.on("agent_start", async (_event, ctx) => {
    latestCtx = ctx;
    activeCtx = ctx;

    if (armedAgentStart) {
      const binding = cloneBinding(armedAgentStart);
      const startupAbortRequested = armedStartAbortRequested;
      armedAgentStart = null;
      armedStartContext = null;
      armedStartAbortRequested = false;
      if (controlledTask?.id !== binding.taskId || !["queued", "cancelled"].includes(controlledTask.status)) {
        failCorrelation("controlled task/run binding became invalid before agent_start");
        activeRun = null;
        return;
      }
      controlRun = {
        taskId: binding.taskId,
        runId: binding.runId,
        lastEpoch: 1,
      };
      activeRun = binding;
      controlledTask.runId = binding.runId;
      controlledTask.runEpoch = 1;
      if (controlledTask.status === "cancelled") {
        // On older Pi releases the start hook still supplies the first usable
        // abort boundary. Do not send a second abort after an owned startup
        // abort request; the modern Pi runtime carries that request forward.
        if (!startupAbortRequested) ctx.abort?.();
      } else {
        controlledTask.status = "running";
      }
      emitTask(binding);
      return;
    }

    // Automatic retry / compaction retry / queued continuation belonging to a
    // still-open controlled run receives a fresh low-level epoch under the same
    // immutable control-run identity. A new controlled task cannot overlap this.
    if (controlRun && controlledTask?.id === controlRun.taskId &&
        ["running", "settling", "cancelled"].includes(controlledTask.status)) {
      const nextEpoch = Number(controlRun.lastEpoch || 0) + 1;
      controlRun.lastEpoch = nextEpoch;
      activeRun = {
        taskId: controlRun.taskId,
        runId: controlRun.runId,
        runEpoch: nextEpoch,
      };
      controlledTask.runEpoch = nextEpoch;
      if (controlledTask.status === "cancelled") {
        ctx.abort?.();
      } else {
        controlledTask.status = "running";
      }
      emitTask(activeRun);
      return;
    }

    // This is an unrelated Pi run. It gets no controlled task attribution.
    activeRun = null;
  });

  pi.on("message_update", async (event, ctx) => {
    latestCtx = ctx;
    const binding = eventBinding();
    broadcast("message", event, { binding });
  });

  pi.on("message_end", async (event, ctx) => {
    latestCtx = ctx;
    const binding = eventBinding();
    if (binding && controlledTask?.id === binding.taskId && event?.message?.role === "assistant") {
      controlledTask.final = event.message;
      controlledTask.finalRunEpoch = binding.runEpoch;
      const failure = assistantFailure(event.message);
      if (failure) {
        controlledTask.error = failure;
        controlledTask.errorRunEpoch = binding.runEpoch;
      } else if (["running", "settling"].includes(controlledTask.status)) {
        // Pi can retry the same controlled operation after a transient assistant
        // transport/generation failure. A later successful run-bound assistant
        // completion supersedes that earlier assistant failure. Deterministic
        // task-level failures are already terminal and therefore are not cleared.
        controlledTask.error = undefined;
        controlledTask.errorRunEpoch = undefined;
      }
    }
    broadcast("message_end", event, { binding });
  });

  pi.on("tool_execution_start", async (event, ctx) => {
    latestCtx = ctx;
    const binding = eventBinding();
    broadcast("tool_start", event, { binding });
  });

  pi.on("tool_execution_update", async (event, ctx) => {
    latestCtx = ctx;
    const binding = eventBinding();
    broadcast("tool_update", event, { binding });
  });

  pi.on("tool_execution_end", async (event, ctx) => {
    latestCtx = ctx;
    const binding = eventBinding();
    if (binding && controlledTask?.id === binding.taskId && event?.isError) {
      controlledTask.toolErrors.push({
        name: event?.toolName ?? "unknown",
        result: event?.result ?? null,
      });
    }
    broadcast("tool_end", event, { binding });
  });

  pi.on("agent_end", async (_event, ctx) => {
    latestCtx = ctx;
    activeCtx = ctx;
    const endingBinding = eventBinding();

    if (endingBinding && controlRun?.runId === endingBinding.runId) {
      controlRun.lastEpoch = endingBinding.runEpoch;
      if (controlledTask?.id === endingBinding.taskId && controlledTask.status === "running") {
        controlledTask.status = "settling";
        emitTask(endingBinding);
      }
    }

    // Pi documents agent_end as the end of that low-level run. Clearing here is
    // what prevents a delayed/unowned event after agent_end from inheriting the
    // task ID merely because the higher-level controlled task has not settled.
    activeRun = null;
  });

  pi.on("agent_settled", async (event, ctx) => {
    latestCtx = ctx;
    // Pi's final notification is an actual settlement boundary, not a timer.
    // Handle a cancelled, positively armed start that never opened a low-level
    // run only when the host confirms an abort and no unrelated run is open.
    // A generic or old-version event without this evidence cannot clear it.
    const settledBeforeStart = Boolean(
      event?.aborted === true && armedStartAbortRequested &&
      armedAgentStart && controlledTask?.id === armedAgentStart.taskId &&
      controlledTask.status === "cancelled" &&
      !controlRun && !activeRun && !activeCtx && !pendingDispatch
    );
    if (settledBeforeStart) {
      const binding = cloneBinding(armedAgentStart);
      armedAgentStart = null;
      armedStartContext = null;
      armedStartAbortRequested = false;
      controlledTask.runId = binding.runId;
      // No agent_start occurred; do not invent a low-level run epoch.
      controlledTask.settledAt = new Date().toISOString();
      emitTask(null);
    }

    const settledRun = controlRun ? {
      taskId: controlRun.taskId,
      runId: controlRun.runId,
      runEpoch: controlRun.lastEpoch || 1,
    } : null;

    controlRun = null;
    activeRun = null;

    if (controlledTask && settledRun && controlledTask.id === settledRun.taskId) {
      controlledTask.settledAt = new Date().toISOString();
      if (controlledTask.status === "cancelled") {
        emitTask(settledRun);
      } else if (["running", "settling"].includes(controlledTask.status)) {
        const failure = settledAssistantFailure(controlledTask, event, settledRun);
        if (failure) {
          finishTask("failed", failure);
        } else {
          finishTask("completed");
        }
      }
    }

    // A bridge-owned controlled task queued behind unrelated Pi activity becomes
    // eligible only after that activity physically settles. Clear the context
    // first so the dispatch helper cannot mistake the old run for live authority.
    activeCtx = null;
    dispatchPendingIfReady();
  });

  pi.on("session_shutdown", async (event, ctx) => {
    latestCtx = ctx;
    sessionReady = false;
    sessionTransitioning = true;
    broadcast("session", event, { attribution: "none" });
    if (shuttingDown) return;
    shuttingDown = true;
    if (typeof unsubscribeInputDecision === "function") unsubscribeInputDecision();
    for (const res of [...sseClients]) {
      try { res.end(); } catch {}
    }
    sseClients.clear();
    if (bridgeManifestPath) {
      try { writeBridgeManifest("stopping"); } catch {}
    }
    if (server && serverListening) {
      await new Promise((resolve) => server.close(() => resolve()));
      serverListening = false;
    }
    removeBridgeManifest();
  });

  server = http.createServer(async (req, res) => {
    try {
      const authorization = req.headers.authorization || "";
      const supplied = Buffer.from(authorization, "utf8");
      const expected = Buffer.from(`Bearer ${token}`, "utf8");
      if (!token || supplied.length !== expected.length || !timingSafeEqual(supplied, expected)) {
        json(res, 401, { error: "unauthorized" });
        return;
      }

      const requestedBridgeId = String(req.headers["x-jack-bridge-id"] || "").trim();
      if (requestedBridgeId && requestedBridgeId !== bridgeId) {
        json(res, 409, {
          error: "bridge identity mismatch",
          requestedBridgeId,
          bridgeId,
          sessionInstanceId,
        });
        return;
      }

      const requestUrl = new URL(req.url || "/", `http://${HOST}:${actualPort || preferredPort}`);
      const pathname = requestUrl.pathname;

      if (req.method === "GET" && pathname === "/v1/status") {
        json(res, 200, statusSnapshot());
        return;
      }

      if (req.method === "GET" && pathname === "/v1/events") {
        res.writeHead(200, {
          "Content-Type": "text/event-stream; charset=utf-8",
          "Cache-Control": "no-cache, no-transform",
          "Connection": "keep-alive",
          "X-Accel-Buffering": "no",
        });
        const snapshot = statusSnapshot();
        res.write(`event: status\ndata: ${JSON.stringify(snapshot)}\n\n`);
        sseClients.add(res);
        const cleanup = () => sseClients.delete(res);
        req.on("close", cleanup);
        req.on("error", cleanup);
        return;
      }

      if (req.method === "POST" && pathname === "/v1/tasks") {
        let body;
        try {
          body = await parseJsonBody(req);
        } catch {
          json(res, 400, { error: "invalid JSON body" });
          return;
        }
        const prompt = typeof body?.prompt === "string" ? body.prompt.trim() : "";
        if (!prompt) {
          json(res, 400, { error: "prompt must be a non-empty string" });
          return;
        }
        if (!sessionReady || sessionTransitioning) {
          json(res, 409, {
            error: "Pi session transition in progress",
            sessionReady,
            sessionTransitioning,
            sessionInstanceId,
          });
          return;
        }
        if (controlPlaneBusy()) {
          json(res, 409, { error: "controlled task already active or prior run not yet settled" });
          return;
        }

        const taskId = randomUUID();
        const runId = randomUUID();
        controlledTask = {
          id: taskId,
          status: "queued",
          createdAt: new Date().toISOString(),
          endedAt: undefined,
          settledAt: undefined,
          toolErrors: [],
          final: null,
          error: undefined,
          runId: null,
          runEpoch: null,
        };
        pendingDispatch = {
          taskId,
          runId,
          prompt,
          dispatched: false,
        };
        emitTask();

        const dispatch = dispatchPendingIfReady();
        if (dispatch.error) {
          json(res, 500, taskSnapshot(controlledTask, controlRun, activeRun));
          return;
        }

        json(res, 202, taskSnapshot(controlledTask, controlRun, activeRun));
        return;
      }

      if (req.method === "POST" && pathname === "/v1/tasks/cancel") {
        if (!taskCanCancel(controlledTask)) {
          json(res, 409, { error: "no active controlled task" });
          return;
        }

        // Abort only when the current Pi context is positively bound to the
        // controlled task/run being cancelled. A queued controlled task may
        // coexist with an unrelated active Pi run; cancelling the queued task
        // must not abort that unrelated work.
        const controlledActiveContext = Boolean(
          controlledTask?.status === "running" &&
          activeRun &&
          controlRun &&
          activeRun.taskId === controlledTask.id &&
          controlRun.taskId === controlledTask.id &&
          activeRun.runId === controlRun.runId
        );
        if (controlledActiveContext) {
          try {
            activeCtx?.abort?.();
          } catch {}
        }

        // If Jack still owns the queued prompt, cancellation is authoritative:
        // remove it before it ever reaches Pi. If it was already dispatched, keep
        // the correlation record so the input handler can still swallow it when
        // Pi presents the marked extension input.
        const cancelledBeforeDispatch = Boolean(
          controlledTask?.status === "queued" &&
          pendingDispatch?.taskId === controlledTask.id &&
          !pendingDispatch.dispatched
        );
        if (cancelledBeforeDispatch) {
          pendingDispatch = null;
        }

        const cancelledAt = new Date().toISOString();
        controlledTask.status = "cancelled";
        controlledTask.endedAt = cancelledAt;
        if (cancelledBeforeDispatch) {
          controlledTask.settledAt = cancelledAt;
        }
        abortOwnedStartingRun();
        emitTask();
        json(res, 202, taskSnapshot(controlledTask, controlRun, activeRun));
        return;
      }

      if (req.method === "POST" && pathname === "/v1/session/new") {
        if (!sessionReady || sessionTransitioning) {
          json(res, 409, {
            error: "Pi session transition in progress",
            sessionReady,
            sessionTransitioning,
            sessionInstanceId,
          });
          return;
        }
        if (controlPlaneBusy() || (latestCtx?.isIdle && !latestCtx.isIdle())) {
          json(res, 409, { error: "Pi is not idle" });
          return;
        }

        const previousSessionInstanceId = sessionInstanceId;
        sessionReady = false;
        sessionTransitioning = true;

        try {
          pi.sendUserMessage("/pi-control-new", { expandPromptTemplates: true });
        } catch (error) {
          sessionTransitioning = false;
          sessionReady = true;
          json(res, 500, { error: error instanceof Error ? error.message : String(error) });
          return;
        }

        json(res, 202, {
          status: "starting",
          sessionReady: false,
          sessionTransitioning: true,
          previousSessionInstanceId,
        });
        return;
      }

      json(res, 404, { error: "not found" });
    } catch (error) {
      if (!res.headersSent) {
        json(res, 500, { error: error instanceof Error ? error.message : String(error) });
      } else {
        try { res.end(); } catch {}
      }
    }
  });

  server.on("error", (error) => {
    if (!(portFallback && error?.code === "EADDRINUSE" && !serverListening)) {
      console.error(`[pi-control] Server error on ${HOST}:${actualPort || preferredPort}:`, error);
    }
  });
}
