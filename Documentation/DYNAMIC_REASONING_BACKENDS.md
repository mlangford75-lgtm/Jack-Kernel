# Dynamic Reasoning and Synthetic Tokens — backend integration

**Design revision: December 10, 2026.** This guide reflects the governing Dynamic Reasoning and Synthetic Tokens architecture. The existing backend integration and agent-aware cutoff are retained. The new exact-token policy module was introduced in [0674dad8](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/0674dad885602064ca6315a07c94c88f98d4d717); runtime integration and live qualification are not complete. The target budgets below must not be mistaken for the behavior of the older cumulative-turn runtime.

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

## Governing default budgets (target architecture)

| Operation | Reasoning ceiling | Generation ceiling |
|---|---|---|
| Native X-High / Medium / Low | 100% X | 150% X combined |
| Native Off | OFF | 150% X non-reasoning |
| Agentic / Inspector Flash | OFF | 150% X combined |
| Agentic / Inspector Balanced and Thorough, Stage 1 | Adaptive up to 100% X | 150% X combined |
| Architect Flash | OFF | 150% X combined |
| Architect Balanced / Thorough | 100% X | 150% X combined |
| Coder execution, all profiles | Adaptive up to 100% X | 150% X combined |
| Existing memory operations | Unchanged | Unchanged |
| Debugger diagnostic intake | Unchanged | Unchanged |
| Debugger forensic passes 1–5 | 115% X | 165% X combined |
| Debugger final report | 100% X | 150% X combined |
| One-Shot Max intermediate | 100% X | 150% X combined |
| One-Shot Max final | 100% X | Independent 190% X final answer |

One-Shot Max's theoretical final-inference maximum is 290% X, not a pooled cap. Every new user-origin request starts fresh; authenticated same-task tool continuations preserve context. No new universal absolute reasoning ceiling applies. Existing thinking settings and memory-distillation budgets remain unchanged. Legitimate new inference operations receive independent allowances; retries and duplicate requests do not replenish them.

Adaptive reasoning uses B_effective = min(B_R, max(B_X, B_T)), where B_R is nominal remaining reasoning, B_X the protected conventional allowance, and B_T measured remaining transfer capacity after known evidence and accumulated reasoning. Agentic/Inspector memory excludes the final answer; Coder memory includes it. Unknown transfer capacity must not be guessed. Preserve conventional work, exact stage projections, and useful completed outputs.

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

When discovery cannot establish X, specify the actual working context under Advanced. For cyclic servers establish an independent logical sequence ceiling L. A rendered prompt of P tokens and logical limit L permit at most L − P generated tokens under that sequence contract. The current runtime conservatively reserves one working window for input when applying its logical request cap; exact rendered admission is a target integration requirement, not a completed feature. Never assume rolling decode establishes oversized prefill support.

The existing optional Dynamic Reasoning > Q boundary probe uses a small loaded context (up to 8,192). Positive boundary crossing is evidence only for the exact endpoint, loaded configuration, model and transport. Manual attestation should follow live qualification. Verify independently that actual physical cache use is bounded. The probe does not establish all stage budgets, exact accounting, reasoning-to-output transition, tool continuity or One-Shot Max final-channel classification. Qualify below/at/above 32,000 and custom override, as well as larger contexts above 128,000.

For each supported backend:
- Verify actual configured X, logical capacity, rendered input measurement and distinct reasoning/output accounting.
- Preserve ordinary within-X behavior, cache reuse, tool authority, security and cancellation.
- Verify each extended allowance separately, including natural completion and reasoning-to-output transition without false interruption.
- Verify actual stage admission, useful-output preservation, authenticated tool continuations and fresh One-Shot Max task boundaries.
- If the required capability is unsupported or unverified, retain conventional inference; do not advertise unavailable extensions.

## Notifications and preservation

- `Jack Kernel Message: Max Output Tokens` — a generation ceiling actually prevents natural completion.
- `Jack Kernel Message: Compaction Required` — actual receiving-context overflow for which excluding retained output in an exact diagnostic measurement makes the request fit.
- `Jack Kernel Message: Max Context Tokens` — required non-output context independently exceeds receiving capacity.
- `Jack Kernel Message: Task is complete. Memory is erased. Please provide a new task.` — only after successful One-Shot Max completion and active model-facing context retirement.

These are target computational notifications, not security incidents. No notice merely for crossing X or successfully transitioning from reasoning to output. No automatic compaction, new result truncation, speculative reservation, compulsory summarization, guessed backend overflow parameters or harness changes. Preserve completed work and forensic evidence; extended computation never grants extended authority.

## Existing backend reference material

- [llama.cpp server](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)
- [Ollama API types](https://github.com/ollama/ollama/blob/main/api/types.go)
- [LocalAI API discovery](https://localai.io/docs/api/api-discovery/index.html)
- [KoboldCpp](https://github.com/LostRuins/koboldcpp/blob/concedo/koboldcpp.py)
- [TensorRT-LLM serve](https://nvidia.github.io/TensorRT-LLM/commands/trtllm-serve.html)
- [SGLang native API](https://github.com/sgl-project/sglang/blob/main/docs/docs/basic_usage/native_api.mdx)
- [vLLM serve](https://docs.vllm.ai/en/latest/cli/serve/)

The server inventory is carried forward from the December 8 assessment; this documentation revision does not assert new upstream verification or live test results.

### One-Shot Max experimental runtime

The native single-task dispatch is selectable as `one-shot-max` (reasoning menu option 10). Fresh user requests project only the latest user message and the existing caller system contract; authenticated tool checkpoints preserve same-task context. A nonempty naturally terminated answer retires request-local history and any acquired checkpoint before the completion notice; length termination does not emit it. Explicit task cancellation retires an acquired checkpoint. Unrelated concurrent tasks and ordinary transport retry semantics remain unchanged. No Architect, memory stage, changed tool authority, or deletion of files or transcripts is introduced.

The approved independent 190% final-answer allowance remains a target, not an active wire cap. Generic OpenAI-compatible streams do not establish a separate final-answer budget boundary in advance. Health reports `awaiting_final_channel_qualification` for otherwise rolling-eligible One-Shot Max configurations; ordinary inference remains available, including below 32,000 loaded tokens. Abandoned checkpoints without a verified cancellation retain the existing expiry/authority lifecycle.
