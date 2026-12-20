# Dynamic Reasoning and Synthetic Tokens

**Status:** v1.4 governing design and experimental implementation in [PR #188](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/188), not a released Main capability. The reviewed backend guide states that production independent-control adapters are not complete; generic HTTP retains conventional inference.

## Physical context and cumulative computation

Let X be the actual loaded physical context, P the rendered input, R newly generated native reasoning and O newly generated non-reasoning output (including tool calls). Conventional non-rolling inference must satisfy P + R + O ≤ X. Qualified extended inference uses independent limits R ≤ rX and O ≤ oX. Their sum describes cumulative generation opportunity, not a larger physical window, pooled budget or guarantee of task quality.

The non-regression obligation X ≤ XY protects conventional capability on identical hardware, model and allocation. Native rolling must keep resident context within supported limits. Rolling decode is not proof of oversized prefill admission.

## v1.4 budget matrix

| Operation | Reasoning | Independent output |
| --- | --- | --- |
| Native X-High / Medium / Low | 99% when ON | 110% |
| Native Off | OFF | 110% |
| Agentic / Inspector Flash | OFF | 110% |
| Agentic / Inspector Balanced and Thorough | Adaptive ≤99% | 110% |
| Architect Flash | OFF | 75% |
| Architect Balanced / Thorough / One-Shot Max | 99% | 75% |
| Memory-bearing Coder | Adaptive ≤99% | 150% |
| One-Shot Max Coder | 99% | 110% |
| Cognitive memory | OFF or 99% per profile | 50% |
| Debugger intake / deterministic memory | Unchanged | Unchanged |
| Debugger passes 1–5 | 115% provisional | 50% |
| Debugger final report | 99% | 110% |

Percentages refer to X. Low is disabled on Main; this design table does not enable it. Thinking-OFF stays OFF. No new absolute 128K ceiling or pooled task-wide ceiling. Each legitimate inference after tool results receives fresh allowances; duplicate transport requests, retries and replays do not.

For required downstream memory transfers, adaptive remaining reasoning is min(B_R, max(B_X, B_T)): nominal remaining reasoning, protected conventional allowance and actual transferable remaining capacity. Preserve conventional capability if the nominal cap would reduce it. Receiving capacity uses the actual rendered projection and validated token accounting, not byte guesses.

Jack Defaults uses conventional inference below 32,000 loaded tokens for Agentic, Inspector, memory-bearing Coder and Debugger. Native and One-Shot Max have no additional minimum. Custom smaller-context experiments do not bypass qualification. 64K is a recommended test capacity, not a second threshold.

## Cognitive capacity and preventative guidance

The owner-approved [Omni §20.5 refinement](Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.7.md#205-owner-authorized-upgrade--stage-aware-cognitive-reinforcement-at-generation-boundaries) distinguishes available cognitive capacity from how a model applies it and where concise task guidance is presented. Dynamic Reasoning manages capacity and approved limits; existing role-aware cognitive guidance may help direct that capacity toward anticipating foreseeable problems before consequential work. ACG remains evidence-driven operational recovery.

This is a universal semantic principle, not a new reasoning mode, a minimum token budget, a model-specific template/weight adjustment, a compulsory reasoning or verification stage, or a reason to override selected controls. Thinking off remains off, memory remains source-only, and existing specialized roles, output budgets, backend qualification, rolling/anchoring and accounting contracts remain unchanged. Guidance must not interrupt productive native cognition or increase context burden without justified benefit. Compare first-attempt correctness, useful work and end-to-end efficiency with matched controls in the existing §20 qualification; no implementation or cross-model benefit is claimed by this document amendment.

## One-Shot Max

One-Shot Max is a Coder profile with both Architect and Coder reasoning enabled, read-only planning followed by independent implementation and verification, and no retrospective memory inference. Same-task authenticated tool continuation remains intact. A genuine new task starts fresh; successful completion retires model-facing memory, not artifacts or canonical forensic records. Failure or cancellation must not report success.

## Backend evidence

The December 8 inventory distinguished:

| Evidence class | Investigated servers |
| --- | --- |
| Native or engine-level rolling mechanism | llama.cpp, Ollama, LM Studio, Jan.ai, LocalAI, TextGen |
| Conditional / cyclic / integration gap | KoboldCpp, TensorRT-LLM, MLX-LM, vLLM, SGLang |
| Restricted in inspected configurations | TGI, TabbyAPI / ExLlama, Strata, Basalt |

This is a carried-forward design inventory, not a new upstream check or live qualification. Actual loaded context, renderer/tokenizer, distinct channel accounting, native reasoning-to-output transition, independent output enforcement, bounded resident context and real receiving admission must be established for the exact server build, model and transport. A total max_tokens envelope is not independent enforcement.

## Exact notification contract

- **Jack Kernel Message: Max Output Tokens** — a generation ceiling prevents natural completion.
- **Jack Kernel Message: Compaction Required** — exact receiving input is at least 95% of loaded context and an eligible-retained-output-excluded diagnostic projection restores input below 95%; or actual receiving overflow can be made to fit by excluding eligible retained output.
- **Jack Kernel Message: Max Context Tokens** — required non-output context independently exceeds receiving capacity.
- **Jack Kernel Message: Task is complete. Memory is erased. Please provide a new task.** — successful One-Shot Max completion and model-facing retirement only.

The 95% headroom rule applies before an inference, to its complete exact rendered input including admission overhead, after existing evidence retirement. If the diagnostic is unavailable or cannot restore headroom, an otherwise fitting request is not a context overflow. Preserve essential evidence. Actual overflow retains its existing distinct classification. No notice simply for cumulative generation crossing X or naturally transitioning to output. No forced compaction, speculative future reserve, blanket truncation or compulsory summarization. Security and useful work remain protected.

[Reviewed backend integration and probe details](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/3ca282519e26abb20ec7e2472339a3d8b1680592/Documentation/DYNAMIC_REASONING_BACKENDS.md) · [Release Status](RELEASE_STATUS.md)
