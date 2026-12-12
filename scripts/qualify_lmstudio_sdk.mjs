// Explicit, tools-free SDK capability probe. Never autoloads a model,
// installs dependencies, changes settings, or authorizes Dynamic Reasoning.
const [endpoint, modelId] = process.argv.slice(2);
const prompt = "Calculate 987 times 654 plus 321 times 789, checking your arithmetic. Then give the result and list the integers 1 through 200 in order.";
let client;
const controller = new AbortController();
const deadline = setTimeout(() => {
  controller.abort();
  console.error(JSON.stringify({qualification: false, error: "probe_timeout"}));
  process.exit(1);
}, 240000);

try {
  const url = new URL(endpoint);
  if (!["ws:", "wss:"].includes(url.protocol) || url.username || url.password ||
      url.search || url.hash || url.pathname !== "/" || !modelId) {
    throw new Error("Specify the exact SDK ws(s) endpoint and loaded model identifier");
  }
  const {LMStudioClient, Chat} = await import("@lmstudio/sdk");
  client = new LMStudioClient({baseUrl: url.origin});
  const loaded = await client.llm.listLoaded();
  const matches = loaded.filter(model => model.identifier === modelId);
  if (matches.length !== 1) throw new Error("Select one already loaded model identifier");
  const model = await client.llm.model(modelId);
  const context = await model.getContextLength();
  if (!Number.isSafeInteger(context) || context < 512) throw new Error("Loaded context unavailable or too small");
  const chat = Chat.from([{role: "user", content: prompt}]);
  const rendered = await model.applyPromptTemplate(chat);
  const renderedCount = await model.countTokens(rendered);
  const rows = [];
  for (const [cap, outputStop] of [[16, null], [64, null], [16, 32], [64, 32]]) {
    const fragmentCounts = {reasoning: 0, nonReasoning: 0, delimiters: 0};
    const tokenRecords = {reasoning: 0, nonReasoning: 0, delimiters: 0};
    let missingTokenRecords = false, unknownFragment = false;
    let hasAnswer = false, hasReasoning = false;
    const attempt = new AbortController();
    const onDeadline = () => attempt.abort();
    controller.signal.addEventListener("abort", onDeadline, {once: true});
    let stopRequestedAt = null;
    let stopRequestedMs = null;
    let result;
    let errorName = null;
    try { result = await model.respond(chat, {
      reasoningBudget: cap, enableThinking: true, maxTokens: 256, temperature: 0,
      contextOverflowPolicy: "rollingWindow", logProbs: 0,
      signal: attempt.signal,
      onPredictionFragment(fragment) {
        const channel = fragment.reasoningType === "reasoning" ? "reasoning" :
          fragment.reasoningType === "none" ? "nonReasoning" :
          ["reasoningStartTag", "reasoningEndTag"].includes(fragment.reasoningType) ? "delimiters" : null;
        if (channel === null) { unknownFragment = true; return; }
        if (Number.isSafeInteger(fragment.tokensCount)) fragmentCounts[channel] += fragment.tokensCount;
        if (Array.isArray(fragment.tokens) && fragment.tokens.every(token => Number.isSafeInteger(token.id) && token.id >= 0)) {
          tokenRecords[channel] += fragment.tokens.length;
        } else if (fragment.content || fragment.tokensCount) missingTokenRecords = true;
        if (channel === "nonReasoning" && fragment.content?.trim()) hasAnswer = true;
        if (channel === "reasoning" && fragment.content?.trim()) hasReasoning = true;
        // A callback is not a pre-sampling hard limit. Measure any overshoot.
        if (outputStop !== null && stopRequestedAt === null && !missingTokenRecords &&
            !unknownFragment && tokenRecords.nonReasoning >= outputStop) {
          stopRequestedAt = tokenRecords.nonReasoning;
          stopRequestedMs = performance.now();
          attempt.abort();
        }
      },
    }); } catch (error) {
      errorName = error?.name || "Error";
    } finally {
      controller.signal.removeEventListener("abort", onDeadline);
    }
    const reported = result?.stats?.predictedTokensCount ?? null;
    const observedTotal = Object.values(tokenRecords).reduce((a, b) => a + b, 0);
    const completeRecords = !missingTokenRecords && !unknownFragment &&
      Number.isSafeInteger(reported) && reported === observedTotal;
    const reportedStop = result?.stats?.stopReason ?? null;
    const cancellationObserved = reportedStop === "userStopped" && stopRequestedAt !== null;
    rows.push({
      requestedReasoningCap: cap, fragmentCountsApproximate: fragmentCounts,
      tokenRecords, missingTokenRecords, unknownFragment, hasAnswer, hasReasoning,
      reportedPredictedTokens: reported,
      reportedPromptTokens: result?.stats?.promptTokensCount ?? null,
      stopReason: reportedStop, errorName, completeRecords,
      requestedOutputStop: outputStop, stopRequestedAt, cancellationObserved,
      callbackToSettlementMs: stopRequestedMs === null ? null : Math.round(performance.now() - stopRequestedMs),
      observedOutputOvershoot: outputStop === null || !completeRecords || !cancellationObserved
        ? null : Math.max(0, tokenRecords.nonReasoning - outputStop),
    });
  }
  const stableContext = await model.getContextLength() === context;
  const stops = rows.filter(row => row.requestedOutputStop !== null);
  const stopObservation = !stableContext ? "context_changed" :
    stops.some(row => row.observedOutputOvershoot > 0) ? "observed_overshoot" :
    stops.every(row => row.completeRecords && row.cancellationObserved &&
      row.stopRequestedAt === row.requestedOutputStop && row.observedOutputOvershoot === 0)
      ? "zero_observed_overshoot_in_two_attempts_not_qualified" : "inconclusive";
  console.log(JSON.stringify({
    transport: "lmstudio_sdk", model: modelId, loadedContext: context,
    sameLoadedHandleContext: stableContext, renderedCount, observations: rows,
    outputStopObservation: stopObservation,
    qualification: false,
    unestablished: ["exact runtime identity", "token record completeness and channel attribution",
      "hard independent output stop and cancellation latency", "physical rolling bound",
      "tool call streaming", "actual receiving admission"],
  }, null, 2));
} catch (error) {
  // Do not echo provider exceptions, raw prompts, tokens, or credentials.
  console.error(JSON.stringify({qualification: false, error: error?.name || "Error"}));
  process.exitCode = 1;
} finally {
  clearTimeout(deadline);
  if (client && typeof client[Symbol.asyncDispose] === "function") {
    const timer = setTimeout(() => process.exit(process.exitCode || 0), 2000);
    try { await client[Symbol.asyncDispose](); } catch { /* diagnostic only */ }
    finally { clearTimeout(timer); }
  }
}
