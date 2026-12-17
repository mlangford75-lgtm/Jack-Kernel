# Dynamic Reasoning and Synthetic Tokens — backend integration

**Design revision: December 10, 2026.** This guide reflects the governing Dynamic Reasoning and Synthetic Tokens architecture. The existing backend integration and agent-aware cutoff are retained. The shared runtime now uses the independent v1.4 policy; production backend controls and live qualification are not complete. Obsolete pooled-budget policy and its tests have been removed.

## Governing contract

X is the actual loaded physical context, not the advertised model maximum or total KV cache pool. X ≤ XY means preserving conventional capabilities while making additional useful generation available on identical hardware, model and physical allocation. Synthetic Tokens are cumulative generation allowances, not enlarged simultaneous attention. Dynamic Reasoning is optional; ordinary inference remains available wherever the backend contract works.

## Agent-aware Jack Defaults

| Agent / profile | Minimum loaded X for default extension |
|---|---|
| Native — X-High, Medium, Low, Off | No additional minimum |
| Agentic — Flash, Balanced, Thorough | 32,000 |
| Inspector — all active profiles | 32,000 |
| Coder — all profiles, including Coder-Hybrid | 32,000 |
| Debugger | 32,000 |
| One-Shot Max | No additional minimum |

Below 32,000 loaded tokens, the listed staged agents use conventional inference under Jack Defaults. At exactly 32,000 they become eligible, subject to backend qualification. One-Shot Max has no downstream cognitive-transfer requirement and is exempt, like Native. Eligibility is not proof of compatibility. Existing standalone Translator behavior is unaffected; retired Agentic Translated receives no new development.

The existing custom override (Jack Defaults OFF, custom rolling ON) remains available for smaller-context experiments. It does not bypass capability, security or qualification checks. Unknown X is unverified. The cutoff disables Jack's extended budget policy, not server-managed rolling itself. Resolve capacity at task boundaries and do not silently change a live operation's allowance. 64,000 is a recommended primary qualification capacity, not another enforced minimum. Existing health status `below_agent_context_minimum` identifies the cutoff.

## Governing default budgets (v1.4)

| Operation | Reasoning ceiling | Independent output ceiling |
|---|---|---|
| Native X-High / Medium / Low | 99% X | 110% X |
| Native Off | OFF | 110% X |
| Agentic / Inspector Flash | OFF | 110% X |
| Agentic / Inspector Balanced and Thorough, Stage 1 | Adaptive up to 99% X | 110% X |
| Architect Flash | OFF | 75% X |
| Architect Balanced / Thorough / One-Shot Max | 99% X | 75% X |
| Memory-bearing Coder execution | Adaptive up to 99% X | 150% X |
| Coder One-Shot Max execution | 99% X | 110% X |
| Cognitive memory | OFF / 99% X according to profile | 50% X |
| Deterministic memory / Debugger intake | Unchanged | Unchanged |
| Debugger forensic passes 1–5 (provisional) | 115% X | 50% X |
| Debugger final report | 99% X | 110% X |

One-Shot Max uses a reasoning Architect and Coder, no retrospective memory. The nominal aggregate is 383% X for one inference per stage, not a physical context or a pooled allowance. Every new user-origin request starts fresh; authenticated tool continuations preserve same-task context. No universal absolute cap. Independent allowances renew per legitimate inference, not retry or replay.

Adaptive reasoning uses B_effective = min(B_R, max(B_X, B_T)), with nominal remaining reasoning, protected conventional allowance, and exact remaining receiving capacity. Agentic/Inspector memory excludes final answer; Coder memory includes it. Unknown transfer capacity uses conventional inference. Do not reserve speculative output, alter prompts, or truncate evidence.

## All 15 investigated inference servers

Evidence assessment: December 8, 2026. These classifications concern inspected configurations, not every version or model. A documented mechanism is not a completed Jack live qualification.

| Server | Evidence class | Activation / qualification requirement |
|---|---|---|
| llama.cpp | Native mechanism | `--context-shift`; verify loaded per-slot n_ctx and boundary crossing |
| Ollama | Native mechanism | Native `shift: true` for compatible models; qualify existing compatible HTTP transport; /api/ps allocated context |
| LM Studio | Native mechanism | SDK `rollingWindow` / Rolling Window setting; HTTP inheritance unverified; loaded instance metadata |
| Jan.ai | Engine-level mechanism | llama.cpp Context Shift setting; engine metadata or configured working context |
| LocalAI | Engine-level mechanism | llama-cpp YAML `options: [context_shift:true]`; /v1/models/capabilities context_size is reported configuration |
| TextGen | Engine-level mechanism | llama.cpp loader and `--extra-flags=context-shift`; verify engine configuration |
| KoboldCpp | Conditional | ContextShift enabled (omit --noshift); /api/extra/true_max_context_length; output ceiling unverified |
| TensorRT-LLM | Conditional / cyclic | kv_cache_config.max_attention_window and max_seq_len; qualify bounded cache and separate logical limit |
| MLX-LM | Conditional | Rotating cache; standard HTTP integration gap |
| vLLM | Conditional / cyclic | Model-specific bounded attention and larger --max-model-len; qualify physical and logical capacity |
| SGLang | Conditional / cyclic | Model-specific bounded attention and larger --context-length; /server_info where exposed |
| Hugging Face TGI | Restricted | Combined input/output ceiling; no general rolling path established |
| TabbyAPI / ExLlama | Restricted | Standard implementation sequence/cache restriction |
| Strata | Restricted | Inspected context fitting clips or rejects oversized generation |
| Basalt | Restricted | Inspected context fitting clips or rejects oversized generation |

Six have documented native or engine-level mechanisms, five have conditional paths or integration gaps, and four have general-purpose restrictions in inspected configurations. No class implies completed live qualification. A server may qualify for one generation allowance but not another.

## Configuration and qualification

Existing LM Studio, Ollama, Jan and llama.cpp profiles remain unchanged. Other named choices use the existing Custom OpenAI-compatible transport and the operator's exact endpoint. Do not launch a second server, change upstream configuration or route credentials to another host. Standard wire is the initial setting; native template controls need separate qualification.

When discovery cannot establish X, specify the actual working context under Advanced. For cyclic servers establish an independent logical sequence ceiling L. A rendered prompt of P tokens and logical limit L permit at most L − P generated tokens under that sequence contract. The v1.4 runtime requires exact rendered admission and a qualified independent-control adapter. It no longer uses a one-window speculative reservation to enforce a pooled cap. Never assume rolling decode establishes oversized prefill support.

The existing optional Dynamic Reasoning > Q boundary probe uses a small loaded context (up to 8,192). Positive boundary crossing is evidence only for the exact endpoint, loaded configuration, model and transport. Manual attestation should follow live qualification. Verify independently that actual physical cache use is bounded. The probe does not establish independent stage budgets, exact accounting, reasoning-to-output transition, tool continuity or independent output enforcement. Qualify below/at/above 32,000 and custom override, as well as larger contexts above 128,000.

For each supported backend:
- Verify actual configured X, logical capacity, rendered input measurement and distinct reasoning/output accounting.
- Preserve ordinary within-X behavior, cache reuse, tool authority, security and cancellation.
- Verify each extended allowance separately, including natural completion and reasoning-to-output transition without false interruption.
- Verify actual stage admission, useful-output preservation, authenticated tool continuations and fresh One-Shot Max task boundaries.
- If the required capability is unsupported or unverified, retain conventional inference; do not advertise unavailable extensions.

## Notifications and preservation

- `Jack Kernel Message: Max Output Tokens` — a generation ceiling actually prevents natural completion.
- `Jack Kernel Message: Compaction Required` — exact rendered receiving input at or above 95% X when excluding eligible retained output in an exact diagnostic measurement restores input below 95% X; or actual overflow when the diagnostic restores physical admission.
- `Jack Kernel Message: Max Context Tokens` — required non-output context independently exceeds receiving capacity.
- `Jack Kernel Message: Task is complete. Memory is erased. Please provide a new task.` — only after successful One-Shot Max completion and active model-facing context retirement.

These are target computational notifications, not security incidents. The headroom threshold uses exact receiving input, including admission overhead, after existing retirement. A fitting request without proof of recoverable headroom is not a context overflow. No essential evidence may be discarded; actual overflow retains its distinct classification. Unqualified conventional paths remain unchanged. No notice merely for crossing X or successfully transitioning from reasoning to output. No automatic compaction, new result truncation, speculative reservation, compulsory summarization, guessed backend overflow parameters or harness changes. Preserve completed work and forensic evidence; extended computation never grants extended authority.

## Existing backend reference material

- [llama.cpp server](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)
- [Ollama API types](https://github.com/ollama/ollama/blob/main/api/types.go)
- [LocalAI API discovery](https://localai.io/docs/api/api-discovery/index.html)
- [KoboldCpp](https://github.com/LostRuins/koboldcpp/blob/concedo/koboldcpp.py)
- [TensorRT-LLM serve](https://nvidia.github.io/TensorRT-LLM/commands/trtllm-serve.html)
- [SGLang native API](https://github.com/sgl-project/sglang/blob/main/docs/docs/basic_usage/native_api.mdx)
- [vLLM serve](https://docs.vllm.ai/en/latest/cli/serve/)

The server inventory is carried forward from the December 8 assessment; this documentation revision does not assert new upstream verification or live test results.

### Runtime status and launch consent

Coder One-Shot Max uses the existing read-only Architect and independent Coder execution pipeline, with no retrospective memory request. Its reasoning and output allowances are independent. Fresh tasks do not inherit prior cognitive history; authenticated same-task tool checkpoints and durable forensic records retain their established authority and lifecycle.

Option 1 checks full host-qualified controls and asks "Enable Dynamic Reasoning? [Y/n]:" only for an eligible loaded configuration. Consent is transient and identity-bound. A rolling observation or operator attestation alone cannot activate the independent budget policy. No production transport currently has a completed independent-control adapter; the existing generic HTTP path therefore uses conventional inference. The runtime request hook and qualification contract are available for the priority backend integrations (LM Studio, llama.cpp, KoboldCpp, LocalAI, followed by vLLM, SGLang, MLX-LM). Live qualification and exact receiving projection measurements remain outstanding.


### Priority backend evidence probes

Run these explicitly on a test model already loaded at the selected inference server, not on Jack. They are bounded synthetic diagnostics, not qualification records. Neither changes a model or server configuration or sends task data. No probe executes during routine startup.

- llama.cpp: from the repository root, run `python scripts/qualify_dynamic_reasoning.py --endpoint http://127.0.0.1:8080/v1 --model MODEL_ID`. The probe compares the real renderer/tokenizer with server prompt usage and tests two per-request numerical reasoning limits using the same total generation envelope. The source maps `reasoning_budget_tokens` (preferred) and `thinking_budget_tokens` (alias) through template-defined delimiters. It may be inconclusive if usage omits reasoning tokens or the model naturally reasons less. Optional bearer credentials come from `JACK_PROBE_API_KEY`, not command-line arguments.
- LM Studio SDK: with a compatible `@lmstudio/sdk` already installed and resolvable from the repository, run `node scripts/qualify_lmstudio_sdk.mjs ws://127.0.0.1:1234 MODEL_ID`. The probe uses an already loaded handle; it exercises numerical `reasoningBudget`, `rollingWindow`, template rendering, tokenization, and fragment/token-record observations. SDK fragment counts are explicitly approximate; even complete-looking token records require independent validation. It is not a production SDK transport and does not automatically install an SDK.

Relevant upstream interfaces:
- https://github.com/ggml-org/llama.cpp/blob/master/tools/server/server-common.cpp
- https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md
- https://github.com/lmstudio-ai/lmstudio-js/blob/main/packages/lms-shared-types/src/llm/LLMPredictionConfig.ts
- https://github.com/lmstudio-ai/lmstudio-js/blob/main/packages/lms-shared-types/src/llm/LLMPredictionFragment.ts

Both probes always report qualification=false. A total token envelope plus a reasoning limit is not an independent output limit. Full activation requires exact channel-aware enforcement (including tool arguments, terminal events and cancellation), actual receiving projection, identity binding, bounded physical rolling, and conventional non-regression. No production backend adapter is activated by these scripts.


### Independent output control: live boundary evidence

The inspected llama.cpp OpenAI chat serializer reports aggregate completion usage, without a standard reasoning-token breakdown. Native raw completion token IDs are not automatically equivalent to parsed chat channel IDs. The diagnostic now samples actual chat stream selected-token metadata and reports missing or mixed channel records and total coverage. Total coverage alone does not prove channel attribution.

The SDK diagnostic runs two reference predictions and two bounded cancellation attempts with the same 32-token nonreasoning target and different reasoning caps. It requests cancellation only when candidate selected-token records reach the target, collects terminal statistics, and reports observed overshoot, callback-to-settlement latency and missing or ambiguous evidence. Zero observed overshoot in two runs is not a hard server-side generation guarantee. Tool arguments, token splits, speculative decoding, delimiter ownership, terminal usage and sibling isolation remain qualification gates. The SDK's raw tool surface is not a substitute for Jack's governed tool execution. No production startup behavior is changed.

Upstream source: https://github.com/ggml-org/llama.cpp/blob/master/tools/server/server-task.cpp ; https://github.com/lmstudio-ai/lmstudio-js/blob/main/packages/lms-shared-types/src/llm/LLMPredictionFragment.ts . The live installed builds still require measurement.

### Universal passive context measurement

Jack's authenticated runtime status distinguishes each real backend dispatch's capacity, reported/qualified rendered input, generated tokens, request-total usage and actual retained sequence occupancy. Standard usage and documented native progress/timing records are observations only; they do not establish physical occupancy after rolling, eviction or truncation. The shared backend seam can accept independently qualified native sequence observations or verified no-eviction accounting, not arbitrary upstream occupancy fields. Native adapter qualification remains open; no generic HTTP transport is declared live-occupancy qualified by this implementation. Reuse already-performed exact rendered input accounting, with no additional tokenizer calls, generation, prefill or backend polling. See the [operation guide](OPERATION_GUIDE.md#standalone-windows-context-monitor-experimental).
