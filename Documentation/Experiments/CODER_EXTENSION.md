# Experimental Coder Extension

Status: opt-in experiment on `experimental/coder-extension`; not a Main release capability.

Select Coder, select Flash/Balanced/Thorough, then select a maximum of 0–3 Extensions (0 = OFF, default). Each Extension starts a fresh Architect–Coder cycle on genuine output exhaustion, using the last cycle's tool history and completed workspace work. For direct serving launches set `JACK_CODER_EXTENSION=0`, `1`, `2` or `3`. Legacy boolean selections map to 0/1.

## Contract

On actual Coder-Coder Max Output Tokens exhaustion of an owned unfinished task, consume one Extension if the selected allowance remains. Preserve original authenticated U, Work ID, authority, cumulative usage and recovery state. Retain full canonical evidence and all completed workspace changes; retire the exhausted predecessor's executable authority. A new request, tool continuation, retry, replay or unrelated terminal never renews the allowance.

Each fresh Architect receives the original objective and historical data from only the immediately preceding Architect–Coder cycle: exact tool calls, results, reported outcomes, media, receipts and relevant notices, together with the most recent unfinished non-reasoning output if present. Older cycles' tool history, superseded plans and exhausted native reasoning are excluded from this wire projection. The canonical history remains intact for ownership, recovery, security and effect reconciliation. Inspect the current workspace rather than assuming historical results describe current state.

Coder-Coder receives the updated plan, original request and the same preceding-cycle evidence, plus its current-cycle protocol. It retains ordinary execution authority and its task-adjacent plan-review and verification instruction. No automatic replay of completed effects. The normal retrospective stage runs once after a completed A1, retaining its current-turn native-reasoning-only contract. Stop upon successful completion or normal terminal failure; when the selected allowance is exhausted, further Max Output Tokens terminates incomplete.

## Boundaries and qualification

The reset is logical, not a global backend KV-cache clear. Receiving capacity still applies. All consumed boundaries are stored in the owned canonical history and sealed into subsequent tool checkpoints. Plan checkpoints have cycle-distinct names. No automatic durable restart is claimed for an uncheckpointed interruption. Independent allowances apply only to genuine new inferences, not retries or replays.

Qualify settings 0–3 across both transports and all three profiles, including tool continuation in each cycle, previous-cycle-only wire evidence, older canonical evidence preservation, stale and uncertain effects, selected exhaustion, early completion, cancellation, restart/checkpoint boundaries, receiving capacity, accounting and concurrent isolation. Compare completion quality, incremental useful work and cost. Mock tests are not live qualification.
