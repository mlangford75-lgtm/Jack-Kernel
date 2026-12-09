# Dynamic Reasoning backend integration

Jack Defaults requests native rolling generation and scales its cumulative turn budgets from the working window (85%, maximum reasoning 128,000, combined 175%). Backend support is distinct from enabled, measured behavior. No harness modifications are required.

## Agent-aware defaults

With Jack Defaults enabled, Agentic (including Coder, Flash, Balanced, Thorough and Translated), Inspector, and both Debugger modes automatically disable Dynamic Reasoning below **32,000 loaded working-context tokens**. Coder-Hybrid sessions using the Agentic/Coder pipeline inherit the same policy. At exactly 32,000 or above, the existing backend capability checks apply. Standalone native reasoning modes and Translator have no additional cutoff; this does not change whether a mode is currently selectable. 64,000 is the recommended primary qualification capacity, not a minimum enforced by Jack.

The cutoff is based on the resolved working window, not the advertised model maximum. Unknown capacity remains unverified. The policy is recalculated at turn boundaries, without changing a live turn's allowance. Selecting Jack Defaults OFF and enabling custom rolling bypasses the agent cutoff, but does not bypass backend compatibility or qualification. The health response reports `below_agent_context_minimum` when the cutoff applies. This disables Jack's extended generation policy, not an externally managed server's independently configured context-shifting behavior. Ordinary inference, agent prompts, available tools and security controls are unchanged.

## Choosing a server

Existing LM Studio, Ollama, Jan and llama.cpp profiles remain unchanged. The additional named choices in Model Selection use the existing Custom OpenAI-compatible transport, with the server's exact endpoint supplied by the operator. They do not open a second server, modify upstream configuration, or forward credentials to a different host. Standard wire is the initial setting for additional providers; native template controls require separate qualification.

| Server | Setup | Runtime evidence |
|---|---|---|
| LM Studio | Select Rolling Window in inference settings | Loaded instance metadata and boundary crossing |
| llama.cpp | Launch with `--context-shift` | Per-slot n_ctx and boundary crossing |
| Ollama | Native shift enabled for compatible model; existing compatible API uses server behavior | /api/ps allocated context and boundary crossing |
| Jan | Enable Context Shift in llama.cpp local engine | llama.cpp metadata where exposed; otherwise configured capacity |
| LocalAI | llama-cpp YAML options: [context_shift:true] | /v1/models/capabilities context_size is reported configuration, not measured allocation |
| TextGen | llama.cpp loader, --extra-flags=context-shift | llama.cpp metadata if exposed, otherwise configured window |
| KoboldCpp | ContextShift enabled; omit --noshift | /api/extra/true_max_context_length; verify output ceiling |
| TensorRT-LLM | kv_cache_config.max_attention_window and max_seq_len | Explicit physical and logical capacity; verify cyclic cache |
| MLX-LM | Compatible server/native adapter exposing rotating KV cache | Explicit configured working window; standard server integration gap remains |
| vLLM | Model with bounded attention and larger --max-model-len | Logical limit from model metadata, configured/qualified physical window |
| SGLang | Model with bounded attention and larger --context-length | Logical limit from /server_info when exposed, configured/qualified physical window |
| TGI / TabbyAPI / Strata / Basalt | Conventional inference | Current stock implementations have no established general rolling mechanism |

When automatic discovery cannot determine a physical window, specify the actual working context under Advanced, not the model's advertised maximum or total GPU cache pool. For cyclic servers supply an independent logical ceiling if not advertised. For example, 64,000 physical and 176,000 logical leaves 112,000 generation tokens after reserving one physical window for the prompt. The per-request cap conservatively reserves that window; it is not exact prompt tokenization, and the provider still validates the actual prompt. The turn ledger is not reset or reduced by this per-request cap.

Use Dynamic Reasoning > Q with a small loaded context (up to 8,192) to qualify a single completion beyond the window. Ordinary completed generation can also supply positive boundary-crossing evidence. A configured physical window and reported token count are not proof that RAM/VRAM is bounded; for cyclic, hybrid and model-specific attention, verify actual cache behavior independently. Manual attestation is optional and should only follow live qualification.

No synthetic prompt compaction, guessed overflow parameters, native transport replacement, backend reconfiguration, or weakening of tool validation is performed. For LM Studio and Ollama, explicit request-level rolling activation on the existing OpenAI-compatible API is not established. The standard MLX-LM HTTP server still needs an upstream change or a compatible alternative server to expose generic rotating-cache controls. These are outstanding upstream integration/qualification issues, not completed capabilities.

References: https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md ; https://github.com/ollama/ollama/blob/main/api/types.go ; https://localai.io/docs/api/api-discovery/index.html ; https://github.com/LostRuins/koboldcpp/blob/concedo/koboldcpp.py ; https://nvidia.github.io/TensorRT-LLM/commands/trtllm-serve.html ; https://github.com/sgl-project/sglang/blob/main/docs/docs/basic_usage/native_api.mdx ; https://docs.vllm.ai/en/latest/cli/serve/
