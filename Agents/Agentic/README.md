# Agentic

| Profile | Stage 1 | Stage 2 |
| --- | --- | --- |
| Flash | Thinking off | Deterministic host commit; no second model inference |
| Balanced (default) | Thinking on | Thinking off |
| Thorough | Thinking on | Thinking on |
| Translated | Thinking on plus translation continuation | Thinking on |

Stage 2 distills working knowledge without tool or answer authority. Jack preserves the completed response and authenticates evidence. See the [current runtime summary](../../Documentation/CURRENT_RUNTIME_ARCHITECTURE.md#agent-selections-option-3).

## Structured context projection

![Simple FIFO versus Jack-managed Agentic context](../../assets/agentic-context.svg)

The completed-turn projection keeps authentic user requests, authenticated working memory, frozen answers and caller-replayed tool history. It prunes historical native reasoning rather than indiscriminately discarding tool evidence. Flash has no second model inference; the diagram depicts the general two-stage Agentic program with that exception. Finite context and model fallibility remain.
