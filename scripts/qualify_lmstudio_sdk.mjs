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
  const model = matches[0];
  const context = await model.getContextLength();
  if (!Number.isSafeInteger(context) || context < 512) throw new Error("Loaded context unavailable or too small");
  const chat = Chat.from([{role: "user", content: prompt}]);
  const rendered = await model.applyPromptTemplate(chat);
  const renderedCount = await model.countTokens(rendered);
  const rows = [];
  for (const cap of [16, 64]) {
    const fragmentCounts = {reasoning: 0, nonReasoning: 0, delimiters: 0};
    const tokenRecords = {reasoning: 0, nonReasoning: 0, delimiters: 0};
    let missingTokenRecords = false, unknownFragment = false;
    let hasAnswer = false, hasReasoning = false;
    const result = await model.respond(chat, {
      reasoningBudget: cap, maxTokens: 256, temperature: 0,
      contextOverflowPolicy: "rollingWindow", logProbs: 0,
      signal: controller.signal,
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
      },
    });
    rows.push({
      requestedReasoningCap: cap, fragmentCountsApproximate: fragmentCounts,
      tokenRecords, missingTokenRecords, unknownFragment, hasAnswer, hasReasoning,
      reportedPredictedTokens: result.stats.predictedTokensCount ?? null,
      reportedPromptTokens: result.stats.promptTokensCount ?? null,
      stopReason: result.stats.stopReason,
    });
  }
  const stableContext = await model.getContextLength() === context;
  console.log(JSON.stringify({
    transport: "lmstudio_sdk", model: modelId, loadedContext: context,
    sameLoadedHandleContext: stableContext, renderedCount, observations: rows,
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
