# Omni v1.2 — R13 cross-kernel resilience audit register (initial inventory)

**Retained mandatory finding/disposition ledger.** The current governing execution and closure revision is [Omni v1.7](Jack_Kernel_Omni_Whitepaper_v1.7.md); its incorporated technical baseline is [Omni v1.5](Jack_Kernel_Omni_Whitepaper_v1.5.md), which it carries forward v1.3 model-independent task continuity (superseding the original-model matching remedy in R13-18) and adds R13-25–27. All previous unfinished findings and acceptance obligations remain. Initial inventory generated against PR #188 candidate `413e4bc75c4acd8aeeb6adaee67771ec8ff97373` on December 13, 2026. The permanent Jack Building Philosophy and Omni v1.2 pp. 26–33 govern dispositions. This register is not a new whitepaper, a qualification result, or permission to merge.

## Method and limitations

Candidate anchors were extracted from the retrieved source using broad lexical patterns for HTTP errors, exceptions, terminal outcomes, retention operations, and recovery/capability decisions. A line can belong to more than one category. Function grouping is approximate (lexical, not AST or control-flow analysis), and matches can occur in strings, documentation or ordinary non-failure paths. Unmatched constructs and uninspected files remain open. Every consequential path must still be traced from event through policy/ownership, emitted outcome, preserved evidence and budget/settlement, with positive and negative tests. No numerical threshold defines correctness.

| Source | Lines | HTTP | Exception | Terminal | Retention | Recovery |
|---|---:|---:|---:|---:|---:|---:|
| `jack_kernel.py` | 23314 | 325 | 464 | 99 | 130 | 204 |
| `jack_responses_compat.py` | 801 | 20 | 11 | 2 | 2 | 7 |
| `jack_path_policy.py` | 3767 | 0 | 114 | 11 | 6 | 13 |
| `jack_evidence_guard.py` | 2379 | 0 | 93 | 15 | 5 | 6 |
| `jack_credential_guard.py` | 1016 | 0 | 41 | 1 | 4 | 0 |
| `jack_phase10_dynamic_authority.py` | 281 | 0 | 22 | 0 | 5 | 0 |
| `deep_reasoning_pi_stream.py` | 207 | 0 | 13 | 5 | 1 | 3 |
| `jack_consequence_gate.py` | 491 | 2 | 16 | 4 | 0 | 0 |
| `jack_phase9b_enforcement.py` | 774 | 0 | 19 | 2 | 2 | 5 |
| `jack_phase11_privacy.py` | 191 | 1 | 5 | 0 | 0 | 0 |
| `jack_dynamic_reasoning.py` | 383 | 0 | 13 | 0 | 0 | 3 |
| `jack_agent_connections.py` | 810 | 0 | 44 | 0 | 1 | 1 |
| `jack_secure_entrypoint.py` | 400 | 0 | 12 | 0 | 2 | 0 |
| `jack_executor_contract.py` | 101 | 0 | 4 | 0 | 0 | 4 |
| `jack_credential_resource_guard.py` | 222 | 0 | 18 | 0 | 0 | 0 |

Unavailable attempted source files: none. This is a selected first sweep, not a complete repository inventory. Harness bridge scripts, every backend adapter and other modules not listed above require explicit subsequent coverage.

## Initial source-reviewed dispositions

| ID | Anchor / condition | Disposition and required next evidence |
|---|---|---|
| R13-01 | `jack_kernel.py`: `_run_stage`, `_run_stage_streamed`, sequential selection and deferred rejection | Initial R03 implementation conflated scheduling/schema withholding with filesystem denial in logging and recovery classification. Source correction at `413e4bc7` distinguishes actual path-policy errors; existing admission checks remain intact. Reproduce ordinary sequential scheduling, ambiguous identities, mixed authorized/denied siblings and actual restricted-path interruptions; verify guidance and logs. OPEN / unqualified. Maps R03, R05, R09. |
| R13-02 | `OpenAICompatibleBackend.chat`, `chat_stream`: explicit unsupported-vision rejection when generation meter has applied output | Current retry loop excludes extended-budget dispatches. Confirmed capability projection works before dispatch, but unknown capability and explicit rejection under a metered request remain open. Establish non-consumption and budget accounting before adapting. Maps R01, K3/U7. |
| R13-03 | `_agentic_require_completed_stage`, `_complete_commit`, `_agentic_degraded_result`, `_prepare_commit`, `_stream_impl` | Existing degraded-result path preserves frozen A1 on eligible retrospective failure. Do not replace it wholesale; classify terminal exceptions and qualify frozen A1 preservation, no fake M, no duplicate emission, and security containment. OPEN qualification. Maps R09/R10. |
| R13-04 | `_consume_pending_tool_resume`, `_request_resume_scope`, `PendingAuthority.verify_request` | Live checkpoint binding, withheld IDs, altered evidence and compromised ownership are genuine integrity controls, not mere protocol dogma. Retain fail-closed authority; separate unavailable or expired ownership and inert historical evidence. Durable restart recovery still OPEN (R06/R07). |
| R13-05 | `sanitize_agent_request`, `jack_responses_compat._chat_body` | Strict structured output now explicitly unsupported, not silently ignored. Full supported-format path remains mandatory under R03. No format injection into internal stages. |
| R13-06 | `credential_collision_count`, `require_credential_suitability`, `_config_to_env`, secured installation | Demonstrated ordinary-text collisions are now configuration findings; no runtime credential or scanner exemption. Witnesses are not an entropy test or proof of universal suitability. Qualify startup, rotation, non-disclosure, actual protected output and ordinary text. R12 remains OPEN pending full acceptance. |

| R13-07 | `jack_kernel.py`: idle `_resolve_discovery_model`, `_request_resume_scope`, `OpenAICompatibleBackend.resolve_model` | Confirmed non-LM Studio cached model selection did not re-resolve on idle admission; ordinary refresh was tied to Dynamic Reasoning. R06 source correction `0388751e`, coverage `5441baee`. Preserve active and suspended model selection; invalidate uncertain measured capacity on failed optional probe. OPEN: run regressions; qualify actual backend identities, context reload, concurrent siblings and explicit pre-generation missing-model behavior. |
| R13-08 | `jack_kernel.py`: historical unpaired text result projection, `_stage_messages_for_profile`, `_coder_isolate_planner_request` | Standalone historical caller tool results without a preceding proposal could enter native backend protocol after a fresh user task. R07 source correction `4cf257af`, coverage `ed3da972`: narrow inert text-only historical projection for Agentic Stage 1 and Architect. Canonical history and task identity unchanged; no tool outcome receipt, checkpoint recovery or execution authority. OPEN: execute tests and verify actual wire with security guards, mixed/opaque media, partial paired batches, both APIs/transports and durable restart recovery. A trailing orphan result without a new user task still fails authenticated resume. |

| R13-09 | `jack_kernel.py`: `_agentic_stage2_test_history`, `_agentic_stage2_put_authenticated_user_last`, `_tool_rejection_notice`, `_tool_recovery_check`, both shared stage runners | Confirmed Stage-2 empty-recovery notice passed suffix validation but failed subsequent user-authority projection. Tools-off rejection also appended generic advice to correct tool invocations. Source correction `5beb33fa`, focused coverage `329483c4`: exact host-owned empty notice becomes a stage-local system note; generic tool-retry advice suppressed for the existing text-only recovery contract. No new task, tool authority, or budget allowance. OPEN: run regressions; qualify actual Stage-2 memory-only wire, forged notices, repeated recovery, tools-off Native/Debugger and stream/nonstream parity. |
| R13-10 | `jack_kernel.py`: `_debugging_require_completed_text_stage`, `_debugging_pass_summary_from_result`, `_debugging_commit_final_report`, both shared stage runners | Confirmed pass/clarification/final-report commit accepted nonempty text without independent successful terminal validation. Source correction `0a28151f`, regression coverage `471c53a1`: require normalized clean stop with no executable proposal; recognized generation ceilings use the existing incomplete-output contract, with streamed final-report bytes emitted only once. Prior durable pass report is not modified on failure; provisional Debugger pass text may use existing bounded tools-off recovery without restarting completed passes. Unknown terminal without calls is not an empty clean stream. OPEN: execute regressions and qualify both Debugger modes and transports, failure/partial-report behavior, privacy and restart continuity. Non-capacity partial nonstream output and authenticated recovery of incomplete reports remain open. Maps R09/R10/A6. |
| R13-11 | `jack_credential_guard.py`: `credential_collision_count`, `require_credential_suitability`; `jack_kernel.py`: `_security_center_policies`, `_security_center_summary`, `_load_cli_config`, `_start_server_from_cli` | Confirmed exact input-DLP collisions with legitimate string-valued protocol fields were not covered by ordinary-text Canary witnesses. Effective enrollment conflicts could also make the launcher/repair menu unavailable. Source corrections `14344f82`, `f71243bf`; regression cases `8fd94d42`, `61ee5fe9`. Use exact input semantics only for protocol values; preserve existing fragment detection for output. Allow static-policy inspection without authorizing invalid effective enrollment, retain strict save/start and secured entrypoint validation, and emit value-free remediation guidance. OPEN: execute regressions and exercise real startup, credential rotation, configured routes, fragment and encoded leak controls, and diagnostic privacy. No security guard is disabled. Maps R12. |
| R13-12 | `jack_kernel.py`: `OpenAICompatibleBackend.chat`, `chat_stream`, `GenerationBudgetMonitor.prepare_text_only_retry` | Confirmed qualified Dynamic Reasoning disabled otherwise recoverable explicit pre-generation unsupported-vision adaptation. Source correction `d581e02f`, synthetic transport coverage `36897e77`: remeasure the unencoded text-only projection on the same ledger, never re-dispatch unqualified controls when remeasurement is unavailable. Canonical evidence unchanged. OPEN: actual qualified backend and media/ownership/privacy qualification, real transport rejection, handoffs and resumes. Maps R01. |
| R13-13 | `jack_path_policy.py`: `_bash_segment_targets`, `_powershell_segment_targets` | Confirmed attached target-directory and path-bearing parameter values were not consistently represented; incomplete cp/mv commands could drop a visible operand, and long options were reinterpreted after Bash end-of-options. Source correction `cfd8ab03`, focused cases `39eaca32`: preserve explicit destinations and sources, treat post-delimiter words as operands, and retain visible incomplete-command targets. Existing canonicalization, executor and NEVER authority remain in force. OPEN: execute regressions; actual shell grammar, quoted/combined options, CWD, read-only stages, represented and strict containment qualification. Maps R05. |
| R13-14 | `jack_kernel.py`: `sanitize_agent_request`, native backend wire, `run`, `stream`, authenticated checkpoint; `jack_phase10_dynamic_authority.py`: `_material` | Confirmed legitimate `json_object` requests were rejected even on an unwrapped native answer pipeline. Source `6d39d2af`, checkpoint seal `a39f45ac`, terminal validation `62472e73`, synthetic regression `54d961b3`: preserve the request-local presentation constraint on compatible single native answer stages; verify actual JSON-object output before claiming stop, preserve tool continuations and reject unsupported formats explicitly. Staged memory/frozen-answer contracts remain unchanged. OPEN: execute tests, actual backend capability and tool-cycle qualification, strict JSON Schema validation and staged-output representation. No universal format support claimed. Maps R03. |

| R13-15 | K4/U1/A2: `merged_secondary_system_prompt`, `build_stage_system_prompt`, `_build_stage_request`, `_coder_isolate_planner_request` | At `b00f0863` normal admission removes caller system/developer records from canonical stage history; Agentic Stage 1 drops the separately collected context, and Architect rebuilds its system envelope. Source correction: attach exactly that context as quoted, subordinate caller data after Architect isolation and before backend projection, for Agentic/Inspector Stage 1 and Architect/Coder execution only. Retrospective memory and native behavior unchanged. Regression exercises normal request processing and actual shared wire construction for both API message shapes and stream modes. OPEN: run regressions; real backend, Inspector/One-Shot/hybrid, authenticated resume, Debugger and adversarial role override qualification. No prompt or authority expansion. |

| R13-16 | `jack_responses_compat.py`: `_stream`, `_nonstream`; `jack_phase9b_enforcement.py`: consequential frames | At `2a9e89c5` the Responses projection ignored kernel finish reason, certified length/content-filter and missing/unknown termination as completed, and could expose buffered calls without a successful tool boundary. Correct terminal disposition; retain screened partial text, withhold incomplete tool buffers, preserve explicit operational notices and hard-security failure behavior. Include incomplete terminal events in the existing integrity seam. OPEN: combined deterministic suite and real Responses client qualification. Maps R02/R10/K1/U1. |
| R13-17 | `jack_kernel.py`: `normalize_usage`, outer exhaustion handler | Missing usage on an output-limit exception could raise a secondary KeyError and discard the original partial response. Fill only absent public counters with the pre-existing unreported-zero convention, preserving known values and not touching independent budget ledgers. OPEN: regression and actual usage/exhaustion qualification. Maps R10/K3. |

| R13-18 | `jack_kernel.py`: idle discovery, pending checkpoint registration and result admission; `jack_phase10_dynamic_authority.py` | At `667b95c4` any suspended tool checkpoint pinned the shared model for unrelated idle requests. Bind the selected endpoint/profile/model and observed working-context identity at checkpoint creation, include binding in existing authority seal, permit idle rediscovery only for verified bound suspensions, and require original identity before accepting/resuming evidence. Mismatch is recoverable 409; no checkpoint retirement, budget renewal, tool replay or automatic model switch inside active cognition. Unbound checkpoints and Debugger/TAS preserve existing discovery behavior. OPEN: deterministic regression; actual server model unload/reload and concurrent-client qualification; independent durable restart recovery (R06/R07/K2). |

| R13-19 | R07/U3/K1: `_historical_unpaired_tool_text`, executing-stage request projection, Architect historical data | At `b78ec87d`, an incomplete or duplicate historical paired batch, and otherwise supported mixed image/text orphan data, remained invalid native tool protocol before a genuine new user task. Recognized caller-only incomplete batches now project as inert historical proposal/result data, keeping exact text and actual image blocks, without fabricating tool IDs, results or execution receipts. Complete paired batches, opaque unsupported content, canonical source, and active/host-owned exchanges remain unchanged. Image role adaptation occurs only after task ownership checks; known text-only backend projection remains explicit. OPEN: exact regression, Responses ingress and live mixed-media qualification, opaque media disposition, authenticated durable restart. |

## v1.3 corrective audit — OPEN

The owner clarified that Jack must orchestrate different models on the same task. R13-18's original-model/context equality requirement is superseded; retain source evidence, not the artificial authority restriction. Source review at `f22a5696`; no implementation or live result claimed.

| ID | Anchor | Required correction |
|---|---|---|
| R13-20 | `_bound_suspensions_permit_idle_discovery`, `_request_resume_scope`, `_resolve_discovery_model` | Scope active inference resource selection and compromised checkpoint containment. Independent legitimate work must not be blocked merely by suspended task ownership. |
| R13-21 | `GenerationBudgetMonitor.configure`, `_dynamic_reasoning_meter`, stage runners | Preserve logical operation accounting; independently qualify receiving backend controls and context, never renew allowance merely on model transition. |
| R13-22 | `_historical_unpaired_tool_text` | Preserve reported failure/unknown status and safe useful evidence without fabricating success or authority. |
| R13-23 | `jack_responses_compat._stream`, Chat Completions failure paths | Preserve screened host-authored recovery guidance and partial work across APIs; no arbitrary diagnostic disclosure or false completion. |
| R13-24 | `_build_stage_request`, `_install_caller_system_contract_compat`, `_coder_isolate_planner_request` | Reconsider caller/stage ordering changes; narrow repair to demonstrated context omissions, preserve stage contracts, legitimate caller instructions and memory isolation. |

Broader routing, auxiliary endpoint, native reasoning projection and model-name assumptions require evidence-based review under v1.3. Full scheduler/Hybrid feature expansion is not authorized by this corrective batch. Existing R01–R13 closure conditions and mandatory security controls remain binding.

## Durable pre-dispatch continuation — candidate implementation

R07 / R13-18 / R13-21: the prior durable checkpoint distinguished only awaiting-tool and claimed records. Accepted results could therefore be stranded by a process exit during receiver discovery, before any new inference. Introduce an encrypted accepted/pre-dispatch state and a durable boot-ownership fence at the common request boundary after discovery and before stage processing or any recovery handoff changes lifecycle or enters generation. An exact replay of accepted evidence may transfer only from the observed prior boot and only before the fence; same-process retries retain their existing ledger. Stale boot cleanup cannot erase current boot authority. Claimed records (including legacy records) remain non-restartable: the fence deliberately precedes actual dispatch and is conservative about failures after admission, so uncertain generation is not renewed. Existing privacy eligibility and protected storage requirements remain. This is not recovery of in-flight generation, a new execution grant, or live qualification. Exact candidate regression and secured process restart testing remain mandatory.

## Frozen-answer continuation accounting — candidate implementation

R07 / R13-03 / R13-21: the process-local accepted-tool checkpoint retained frozen Stage 1 history and answer, but did not retain completed Stage 1 usage or its distinct retrospective inference ledger. Both transports now resume the same Stage 2 ledger (including unknown prior consumption) without minting a new extended allowance. Freeze seals the completed Stage 1 usage; frozen resumes do not reprocess already-settled tool recovery decisions. Flash streaming recovery commits the frozen answer directly instead of re-entering Stage 1. This is a correction of actual continuation paths, not persistence of live generation. Durable restart after the inference admission fence still requires a separately qualified recovery design; no new restart authority is claimed. Deterministic and live qualification pending.

## Durable frozen Stage-1 boundary — candidate implementation

R07 / R13-03 / R13-21: after a tool-resumed Stage 1 completes, the existing encrypted suspension record can now publish its exact frozen answer, canonical history and completed usage. Recovery requires the same accepted tool frontier and forensic journal ownership/fingerprint. Atomic boot transfer is allowed only before retrospective admission (or Flash's direct host commit); both paths fence before changing the journal. An unavailable fence preserves retry evidence rather than failing a potentially different boot's task. Privacy-ineligible payloads remain non-durable. Inference that may have begun and the journal/record commit gap remain conservative non-restartable cases; no Stage 2 allowance is renewed and no completed tools are replayed. The existing Flash recovery case exercises the new boundary without increasing test count. Deterministic and real restart qualification pending.

## Scoped durable expiry — candidate implementation

R06 / R07 / R13-20: an expired durable transaction's failed storage retirement previously propagated through shared idle discovery and every pending-result/registration expiry pass. Expiry now withdraws live execution bindings using sealed age and in-flight facts before cleanup; failed durable retirement leaves a sealed non-executable tombstone, rejects its selected IDs with explicit operational expiry guidance, and retries storage cleanup on a bounded cadence. Independent live checkpoints and model discovery do not require that unrelated retirement to succeed. Global index integrity remains mandatory. Expiry and durable recovery lifetime are unchanged; no authority is renewed, no durable store corruption is treated as permission, and this is not general storage-outage recovery. Existing idle-discovery regression strengthened; no new test cases. Deterministic and live qualification pending.

## Qualified inference takes precedence over auxiliary cache routing — candidate implementation

R06 / R13-18 / R13-20 / R13-21: the optional cache endpoint previously bypassed primary qualified request controls on a first dispatch, and its connection/access fallback sent the original wire to the primary endpoint without applying primary measurement. Both transports now prefer the qualified primary route whenever independent controls are available or previously consumed controls must be preserved. An eligible pre-generation auxiliary fallback passes the canonical unencoded wire through primary admission on the same logical ledger. Conventional optional routing remains available, and cross-origin credential isolation is unchanged. This does not qualify auxiliary tokenizers, imply unrestricted model routing, or authorize retry of uncertain generation. Existing auxiliary fallback regression expanded in place; no new cases. Deterministic and live qualification pending.

## Native structured-output and terminal disposition — candidate implementation

R03 / R10 / R13-14 / R13-23: native JSON Schema requests are admitted for a bounded, dependency-free local object subset (type, properties, required, boolean additionalProperties, items, scalar enum/const, title/description). The exact detached contract follows the authoritative native answer through both transports and existing encrypted tool-resume authority; conflicting continuation contracts are rejected after preserving accepted evidence. Completed content is independently parsed and checked, including duplicate-member rejection for schema output. Unsupported keywords and staged memory/answer wrapper formats remain explicit incompatibilities; no schema evaluation performs reference resolution or changes tool/stage authority. Unknown or invalid terminal dispositions and content-filter termination no longer justify clean empty retry or unqualified tool release. Ordinary public partial content is retained with a non-success terminal; incomplete internal memory/planning is not promoted. An incomplete structured document receives no prose suffix on content-filter termination. Existing accepted checkpoints remain eligible for explicit exact-result retry subject to the same live ledger and ordinary authority checks; no automatic retry follows the invalid terminal, and One-Shot erasure remains binding. Existing regression cases expanded, not multiplied. Real backend schema compatibility, live restart and staged representation limitations still require formal disposition and qualification.

## v1.3 implementation checkpoint — deterministic qualification pending

Against `1203d0b4`, the first corrective batch removes the original-model equality gate and suspension-wide discovery restrictions for current profiles, retains sealed producer provenance, and accepts exact owned results even without a receiving model. Existing active-request serialization, explicit configured-model selection and checkpoint integrity checks remain. Legacy Deep Reasoning discovery restriction is retained pending its retirement/owner audit. The existing per-checkpoint generation ledger is preserved; a previously extended, consumed or uncertain inference may not silently dispatch on incomparable accounting. Fixed operational guidance is carried on both APIs without reflecting arbitrary diagnostic detail. Historical projection labels caller-reported outcomes using the existing common classifier.

R13-18/20/21: source changes, deterministic and live qualification outstanding. R13-22: reported outcomes corrected; unsupported-media sibling handling remains open. R13-23: fixed continuation guidance corrected; other safe partial-output failure paths remain open. R13-24: existing caller ordering reconsideration remains open. This is neither P0 closure nor full hybrid routing.

## v1.3 follow-up — SCI and unsupported historical parts

At `6b551ea7`, CI run 49172014507 passed 1,347 tests (2 warnings, 71.75 s). This is deterministic evidence, not live qualification. The next correction restores the established caller-first Agentic/Coder execution prefix (including direct shared-builder calls), retaining the subordinate scoped Architect context after isolation and source-only retrospective memory. R13-24 source repair; exact wire regression and live confirmation pending. R13-22: incomplete caller-only historical batches retain supported sibling text/images and reported outcomes even when a result includes unsupported parts or lacks a reported ID. Unknown parts get explicit unavailable notices, not fabricated content or executable receipts; original input is unchanged. Complete paired and host-owned batches retain their existing protocol/authority handling. Opaque native ingress and actual cross-model/harness behavior remain qualification targets.

## v1.3 follow-up — incomplete structured historical proposals

At `766a462d`, the deterministic CI run 49172589268 passed 1,347 tests (2 warnings, 63.46 s). Source review identified a remaining R13-22/R07 batch-wide skip when an incomplete caller-only assistant proposal had non-string content. The corrective candidate projects supported proposal text/images and later result siblings as inert historical data, labels unsupported parts unavailable, preserves the canonical source, and leaves complete paired and host-owned exchanges unchanged. Stream/nonstream and known vision/text-only Agentic and Architect wire controls are expanded. Exact candidate regression, native ingress and live qualification remain pending. This is not durable checkpoint recovery or Phase 0 closure.

## v1.3 follow-up — Responses ingress and restart boundary

At `bdda33aa`, CI run 49174452817 passed 1,351 tests (2 warnings, 82.89 s). R07/R13-22: Responses unlinked results were converted to assistant content before kernel admission (or silently dropped when text was absent). A trailing unlinked result could therefore be treated as ordinary replay rather than a failed continuation. Retain its result role without inventing an ID, preserve supported text/image siblings and reported outcomes, and explicitly mark unsupported result parts unavailable. The existing kernel continuation check rejects a trailing unbound result; the shared historical projection before a genuine new task also applies outside Agentic, without reinterpreting host-owned batches or changing isolated Architect/retrospective contracts. Tests cover both Responses tool result kinds, missing ID, mixed media, and Agentic/native wire and dispatch controls in both transports. Exact candidate CI and other stage/harness live qualification pending.

R07 durable authority investigation: `jack_phase10_dynamic_authority.PendingAuthority` has a per-process random HMAC key and an in-memory object-identity index. The Agentic forensic journal stores fingerprints only and rejects different runtime/lane ownership; generated runtime IDs are not stable by default. Neither a caller replay nor a journal row reconstructs a privileged checkpoint. Preserve the journal's no-raw-content contract. Durable recovery still needs an authorized protected storage lifecycle and persistent owner identity, authenticated readback, atomic publication/acceptance/retirement, budget and recovery-state serialization, cross-lane/replay controls, and crash-boundary tests. Do not introduce an insecure serialized state fallback or treat a newly registered replay as recovered authority. No durable restart implementation claimed.

## v1.3 follow-up — preserve extended accounting on same-receiver retries

At `f6a4d3ed`, CI run 49176223827 passed 1,360 tests (2 warnings, 55.36 s). R13-21 source inspection identified that same-receiver retries could drop previously applied extended controls when exact measurement, encoding or channel accounting became unavailable. Preserve the existing conventional fallback for fresh work and zero known extended consumption. For consumed or uncertain extended operations, require a measured remaining allowance, with fixed operational guidance instead of unbounded fallback. A known pre-generation admission rejection does not consume an additional allowance. The optional auxiliary cache endpoint is not used for such retries unless its controls are independently qualified in a future integration; the current qualified primary path is used instead. No task/model identity restriction is added. Focused accounting regression and actual auxiliary/receiving backend qualification remain pending. This is not durable restart recovery or a claim of live extension support.

## v1.3 follow-up — admit authenticated evidence before receiver selection

At `5d6acffb`, R06/R07 source inspection identified that both public inference paths entered the request scope's idle backend discovery before authenticating the returned result. The shared request scope now claims the actual continuation under the existing authority and settles it even if receiver discovery cancels; backend refresh is still serialized against active requests. Both paths reject an unbound trailing result before refreshing metadata. Streaming no longer demands a redundant caller-replayed user message for a result-only continuation whose original task is already sealed. A new task still needs a user request. No model-binding rule, restart credential or new authority store is introduced. Durable authenticated restart and live validation remain open; exact candidate CI pending.

## v1.3 R07 implementation — protected clean-suspension restart recovery

This candidate adds an opt-in durable continuation path to the existing PendingAuthority (not a second executor authority). An explicitly configured stable runtime/lane, authenticated caller, operator-provisioned private directory under an explicit Restricted Paths root, and a distinct protected Fernet key are prerequisites. Install the optional pinned dependency with `python -m pip install -r requirements-durable.txt`; set `JACK_DURABLE_TOOL_STATE_DIR` to the private directory. Its `owner.key` must contain an independently generated Fernet key. Configure the same runtime/lane and caller credentials at restart. The operator must ensure OS-level directory ownership/ACL and protection against external rollback (represented-path checks are not OS containment). No secrets belong in the repository, model context or command-line arguments.

Eligible native and Agentic/Coder/Inspector clean tool suspensions are recorded with encrypted canonical history, exact call set, current task/authority contracts, producer provenance and prior usage. SQLite commits the encrypted record and keyed call locators atomically before release. Restoring a prior-process suspension requires exact original user message and released assistant proposal, complete result IDs, matching current host authority/stage contract, and matching Agentic journal ownership when applicable. Restore into the original PendingAuthority; recovered calls may accept evidence but cannot be freshly executed. A first acceptance marks the durable record claimed before inference, with screened evidence retained. Claimed/retired/interrupted/expired records cannot be revived. Ordinary in-memory tasks retain their existing behavior without opt-in; protected data that fails the archive privacy check is not durably published. Backend/model identity is not in the owner scope.

This is bounded R07 implementation, not full closure: crash during accepted inference (including frozen A1), result-only restart without original replay, Debugger, retired Deep Reasoning/Deep Research, One-Shot Max, operating-system storage/rollback protection, expired record cleanup and live harness qualification remain open. No automatic generation allowance renewal after an uncertain dispatch. Exact candidate CI pending. Optional crypto dependency is pinned to cryptography 51.0.1; transitive/platform qualification remains required.

## Closure rule

For every candidate disposition record the exact source and SHA; actual event and authority; security, integrity, functional or resource justification; intervention scope; retained evidence and ownership/budget; safest viable continuation; positive, negative, stream/nonstream and applicable live controls. Unknown, external and unsupported conditions remain distinct. No test result is claimed here. All mandatory findings must be resolved and qualified on one candidate before Inspector live qualification, final Omni gates and explicit owner merge approval.

## Candidate anchors

The following generated lists are a starting index, not conclusions. Line numbers refer to the pinned blobs above, not to later branch revisions.

### jack_kernel.py

Blob: `2440bc31015e70d28d2d3dd7f14fa0bd2225fb88`; 23314 source lines.

| Lexically grouped source scope | HTTP | Exception | Terminal | Retention | Recovery |
|---|---|---|---|---|---|
| `(module)` | — | 993, 997, 1001, 1005, 1138, 1140, 1158, 1162, 1165, 1181, 1188 | 100 | 1270, 1360, 1472, 3967, 4025 | 1434, 1508, 1511, 2745, 3925 |
| `SecurityOutcome` | — | — | 138 | — | — |
| `is_hard_security_outcome` | — | — | 153 | — | — |
| `Phase4RestrictedPathInterrupt` | — | — | 159 | — | — |
| `KernelConfig.backend_secret_header_names` | — | 320, 321, 323 | — | — | — |
| `KernelConfig.backend_extra_headers` | — | 330, 331, 333 | — | — | — |
| `_bind_runtime_path_policy` | — | 508, 516, 520, 522 | — | — | — |
| `_runtime_path_policy` | — | 531 | — | — | — |
| `_pid_liveness` | — | 609, 615, 617, 619 | — | — | — |
| `_pid_is_alive` | — | 628 | — | — | — |
| `_windows_process_birth` | — | 657 | — | — | — |
| `_runtime_registry_lock` | — | 711, 713 | — | — | — |
| `_reap_stale_runtime_manifests` | — | 746 | — | — | — |
| `_runtime_registry_payload` | — | 783 | — | — | — |
| `_write_runtime_manifest` | — | 817, 825, 835, 837, 843 | — | — | — |
| `_remove_runtime_manifest` | — | 872 | — | — | — |
| `_list_runtime_manifests` | — | 885 | — | — | — |
| `_open_listener_socket` | — | 914, 916 | — | — | — |
| `_bind_runtime_listener` | — | 936, 938, 944, 946, 948, 962, 964 | — | — | — |
| `_ultra_transition_reminder` | — | — | — | — | 1654 |
| `_agentic_stage2_put_authenticated_user_last` | — | 1730, 1736, 1740, 1748, 1754, 1771, 1778 | — | 1755, 1772 | — |
| `_agentic_stage2_chronological_source` | — | 1792, 1801 | — | — | — |
| `_coder_stage2_spec_source` | — | 1911, 1915 | — | — | — |
| `_without_unsupported_vision` | — | — | — | — | 1974 |
| `_explicit_unsupported_vision` | — | 2010 | — | — | 2006, 2007, 2014 |
| `_normalize_backend_finish_reason` | — | — | 2034 | — | — |
| `_agentic_stage2_project_historical_evidence` | — | 2094, 2101, 2105, 2107, 2110, 2115, 2118, 2124, 2149, 2171, 2253 | — | 2095 | — |
| `_agentic_stage1_review_put_authenticated_user_last` | — | 2284, 2287, 2290, 2296, 2304, 2321 | — | — | — |
| `_agentic_stage1_review_put_authenticated_user_last._remove_exact` | — | 2313 | — | 2314 | — |
| `_agentic_translated_project_completed_answer` | — | 2341, 2356, 2359 | — | — | — |
| `_agentic_translated_guard_literal_tool_call` | — | 2390, 2398 | — | — | — |
| `_agentic_stage2_test_history` | 2499, 2502, 2509, 2513, 2532, 2542 | 2604, 2607, 2610, 2612, 2614 | — | 2584, 2585, 2586 | — |
| `_agentic_visible_turn_label` | — | 2654 | — | — | — |
| `_debugging_completed_index` | — | 2985, 2987 | — | — | — |
| `_debugging_close_completed_index` | — | 3000 | — | — | — |
| `_debugging_claim_run` | 3014 | — | — | — | — |
| `_debugging_retire_run` | — | 3036 | — | 3043 | — |
| `_debugging_completed_run_for_history` | 3105, 3106 | 3104 | — | — | — |
| `_debugging_followup_history` | 3127, 3131 | — | — | — | — |
| `_debugging_initial_request` | — | 3152, 3155 | — | — | — |
| `_debugging_pending_durability_run_for_request` | 3198, 3199 | — | — | — | 3202 |
| `_debugging_pending_final_report_run_for_request` | 3223, 3224 | — | — | — | 3227 |
| `_debugging_create_run` | — | 3241, 3243 | — | — | — |
| `_debugging_get_run` | 3264 | — | — | — | — |
| `_debugging_append_intake_turn` | 3272 | — | — | — | — |
| `_debugging_render_report_through` | — | 3333 | — | — | — |
| `_debugging_freeze_intake` | — | — | — | 3360 | — |
| `_debugging_report_text` | — | 3375 | — | — | — |
| `_debugging_validate_report_through` | 3382, 3386, 3390, 3391 | — | — | — | — |
| `_debugging_exact_user_authority_projection` | 3408 | — | — | — | — |
| `_debugging_user_question_from_result` | 3681 | — | — | — | — |
| `_debugging_pass_summary_from_result` | 3701 | — | — | — | — |
| `_debugging_atomic_replace_report` | — | 3715, 3718 | — | — | — |
| `_debugging_retry_pending_pass_summary` | 3729, 3730, 3741, 3742 | — | — | 3733, 3737, 3756 | — |
| `_debugging_commit_pass_summary` | 3770, 3771, 3779, 3780, 3788, 3789 | — | — | 3774, 3783 | — |
| `_debugging_retry_pending_final_report` | 3822, 3823, 3833, 3834 | — | — | 3826 | — |
| `_debugging_commit_final_report` | 3870, 3871, 3880, 3881, 3888, 3889, 3902, 3903 | — | — | 3884 | — |
| `_coder_registered_inspection_contract` | — | — | — | — | 4039 |
| `_coder_planner_tools` | — | — | — | — | 4056, 4057 |
| `_read_only_capability` | — | — | — | — | 4111 |
| `_inspector_tool_blocked` | — | — | — | — | 4166 |
| `_read_only_operation_allowed.unique_object` | — | 4176 | — | — | — |
| `_read_only_operation_allowed` | — | 4180 | — | — | — |
| `_inspector_call_allowed` | — | — | — | — | 4193, 4194, 4197, 4206, 4210, 4213 |
| `_inspector_project_tools` | — | — | — | — | 4229, 4230, 4232 |
| `_local_inspection_cycle` | — | — | — | 4307, 4308, 4309, 4314, 4315, 4316, 4321, 4322, 4323, 4325, 4335, 4336, 4337, 4341, 4342, 4343, 4346, 4350 | — |
| `_coder_planner_failed_inspection_key` | — | — | — | 4457 | — |
| `_coder_authenticated_request_text` | — | 4551 | — | — | — |
| `_coder_planner_host_handoff_result` | — | 4601, 4604 | 4636 | — | — |
| `_coder_planner_log_rejection` | — | 4662 | — | — | — |
| `_coder_planner_safe_inspection_command` | — | 4722 | — | — | — |
| `_coder_planner_tool_errors` | — | — | — | — | 4830, 4831, 4833 |
| `_coder_architect_task_source` | — | 4929 | — | — | 4929 |
| `_coder_isolate_planner_request` | — | 4943, 4945, 4957 | — | — | — |
| `_runtime_artifact_sha256` | — | 5232, 5237, 5247 | — | — | — |
| `_register_runtime_manifest_components` | — | 5286 | — | — | — |
| `_shell_segment_tokens` | — | 5338 | — | — | — |
| `_tool_argument_object` | — | 5458 | — | — | — |
| `_tool_call_artifact_effect` | — | — | — | — | 5475 |
| `RepeatedToolCycleInterrupt.__init__` | 5518 | — | — | — | — |
| `_agentic_tool_action_signature` | — | 5544 | — | — | — |
| `_agentic_exact_tool_cycle` | — | — | — | 5626 | — |
| `recover_pi_tool_evidence` | — | 5966, 5974, 5982, 5992, 6013, 6016, 6017 | — | — | — |
| `_tool_call_validation_errors` | — | 6145, 6151 | — | — | — |
| `_phase4_partition_structured_tool_calls` | — | 6322 | 6320 | — | 6209, 6292, 6394 |
| `_phase4_executor_admission_decision` | 6441, 6442, 6458, 6459, 6464, 6465, 6471, 6472, 6478, 6479, 6485, 6486, 6492, 6493, 6499, 6500, 6506, 6507, 6515, 6516, 6525, 6530, 6531, 6535, 6536, 6542, 6543, 6548, 6549, 6558, 6559, 6564, 6565 | 6557 | — | — | 6460 |
| `_deferred_tool_policy_keys` | — | 6654 | — | — | — |
| `_tool_rejection_notice` | — | — | — | — | 6680, 6681, 6700, 6717 |
| `_tool_recovery_check` | — | 6816, 6851 | — | — | — |
| `_directory_recovery_advice` | — | — | — | — | 6941, 6942 |
| `_filesystem_recovery_advice` | — | — | — | — | 7011 |
| `_tool_recovery_record_results` | — | 7075 | — | — | — |
| `_schema_retry_payload.unique_object` | — | 7137 | — | — | — |
| `_schema_retry_payload` | — | 7143, 7170 | — | — | — |
| `build_stage_system_prompt` | — | 7720, 7721 | — | — | — |
| `_capture_agentic_stage1_forensic_snapshot` | — | — | — | 7834 | — |
| `_discard_agentic_stage1_forensic_snapshot` | — | — | — | 7872 | — |
| `_prepare_agentic_stage1_archive` | — | 7923 | — | — | — |
| `_write_agentic_stage1_archive` | — | 7950, 7954 | — | — | — |
| `_finish_agentic_stage1_archive` | — | 7972 | — | — | — |
| `_archive_agentic_stage1_forensic` | — | 7993 | — | — | — |
| `_archive_agentic_stage1_forensic_async` | — | 8025, 8033, 8040 | — | — | 8017, 8028, 8029, 8038 |
| `_archive_extended_forensic` | — | 8101 | — | — | — |
| `_coder_has_plan` | — | 8147, 8153, 8156 | — | — | — |
| `_coder_append_plan` | — | 8238, 8244, 8250 | 8252 | — | — |
| `_coder_retire_planner_reasoning` | — | — | — | 8308 | — |
| `_coder_preserve_goal_artifact` | — | 8339, 8341, 8368 | — | — | — |
| `_coder_stage_sequence` | — | 8376, 8379, 8383, 8388, 8392, 8394 | — | — | — |
| `_coder_project_executor_request` | — | 8414, 8418, 8421, 8425, 8436 | — | 8438 | — |
| `_one_shot_initial_history` | 8456 | — | — | — | — |
| `_ultra_initial_history` | — | — | — | 8476, 8477 | — |
| `_ultra_begin_review` | 8525, 8529, 8532 | — | 8528 | — | — |
| `_ultra_project_review_request` | — | 8568, 8570, 8573, 8576, 8589, 8597, 8609, 8611, 8613, 8635 | — | — | — |
| `_ultra_project_review_request.remove_exact` | — | 8618 | — | 8619 | — |
| `_agentic_begin_final_review` | 8684, 8687, 8690, 8692 | — | 8683 | — | — |
| `append_extended_candidate_response` | 8724, 8725 | — | — | 8729, 8730 | — |
| `append_ultra_intermediate_response` | 8778 | — | — | — | — |
| `_agentic_peak_stage_usage` | — | 8857 | — | — | — |
| `_agentic_unwrap_visible_memory` | — | 8957 | — | — | — |
| `_agentic_flash_completed_response` | — | 8971 | — | — | — |
| `_agentic_unwrap_flash_trailing_id` | — | 8990 | — | — | — |
| `_format_agentic_completed_response` | — | 9001, 9006 | — | — | — |
| `_agentic_project_committed_artifact_pair` | — | 9517 | — | — | — |
| `_agentic_retire_consumed_one_hop` | — | — | — | 9610, 9611, 9612, 9613 | — |
| `_agentic_context_report_request` | — | 9798, 9813 | — | — | — |
| `_compact_agentic_completed_capsules` | — | — | — | 9820, 9857, 9866, 9871, 9882, 9887, 9888, 9926, 9929 | — |
| `_compact_completed_ultra_reasoning` | — | — | — | 10085, 10105 | — |
| `compact_incoming_history` | — | — | — | 10141, 10143 | — |
| `_normalize_agent_tool_choice` | 10223, 10224, 10245, 10246 | — | — | — | 10228, 10232, 10250 |
| `sanitize_agent_request` | 10268, 10296, 10303, 10305 | — | — | — | 10326 |
| `_parse_lmstudio_v1_loaded_llms` | — | 10512 | — | — | — |
| `_parse_lmstudio_v0_loaded_llms` | — | 10551 | — | — | — |
| `_rejected_optional_backend_fields` | — | 10594 | — | — | 10580, 10582, 10601, 10621, 10635 |
| `OpenAICompatibleBackend._external_rolling_metadata` | — | 10755 | — | — | — |
| `OpenAICompatibleBackend.rolling_evidence` | — | 10783 | — | — | — |
| `OpenAICompatibleBackend._extract_context_length` | — | 10847 | — | — | — |
| `OpenAICompatibleBackend._completion_backend_request` | — | — | — | 10892 | — |
| `OpenAICompatibleBackend._lmstudio_loaded_models` | 10912, 10913 | 10909 | — | — | — |
| `OpenAICompatibleBackend._resolve_lmstudio_model` | 10938, 10942, 10943, 10951, 10952, 10962 | 10966 | — | — | — |
| `OpenAICompatibleBackend.refresh_loaded_model` | — | 10987, 10995 | — | 10990, 10997 | — |
| `OpenAICompatibleBackend._ollama_loaded_context` | — | 11012 | — | — | — |
| `OpenAICompatibleBackend.refresh_dynamic_reasoning` | — | 11055 | — | — | — |
| `OpenAICompatibleBackend.resolve_model` | 11082, 11083, 11090, 11091, 11100, 11101 | 11081 | — | — | — |
| `OpenAICompatibleBackend._seed_for_stage` | — | 11176 | — | — | — |
| `OpenAICompatibleBackend._ultra_thesis_history_projection` | — | — | — | — | 11198 |
| `OpenAICompatibleBackend._stage_messages_for_profile` | — | — | — | 11390, 11454, 11465, 11466, 11467, 11473, 11474, 11475, 11485, 11486, 11487 | — |
| `OpenAICompatibleBackend._fold_model_facing_system_messages` | — | 11552 | — | 11566 | — |
| `OpenAICompatibleBackend._model_native_reasoning_template_control` | — | 11599, 11604, 11607, 11610, 11612, 11614, 11615 | — | — | 11577 |
| `OpenAICompatibleBackend._apply_qwen_controls` | — | 11715 | — | 11681 | — |
| `OpenAICompatibleBackend._apply_tool_policy` | 11741, 11742, 11757, 11758 | — | — | — | — |
| `OpenAICompatibleBackend._agentic_cache_prefix_probe` | — | 11857 | — | — | — |
| `OpenAICompatibleBackend._agentic_log_optional_backend_cache_usage` | — | 11889 | — | — | — |
| `OpenAICompatibleBackend._stabilize_stage1_tool_cache_system` | — | 11937 | — | — | — |
| `OpenAICompatibleBackend._build_stage_request` | — | 12051, 12095 | — | — | 12061 |
| `OpenAICompatibleBackend.chat.post_backend` | 12133, 12134 | 12129, 12131, 12132 | — | — | — |
| `OpenAICompatibleBackend.chat.post_primary_or_retry` | 12143 | 12142 | — | — | — |
| `OpenAICompatibleBackend.chat` | 12151, 12157, 12158, 12201, 12202, 12212, 12214, 12216 | 12149, 12156, 12211 | 12224 | — | 12178, 12190 |
| `OpenAICompatibleBackend.chat_stream.send_stream` | 12269, 12272 | 12266, 12268, 12271 | — | — | — |
| `OpenAICompatibleBackend.chat_stream` | 12310, 12311, 12333, 12334, 12348, 12351, 12358, 12359, 12362, 12364, 12377 | 12279, 12281, 12357 | 12367 | — | 12304, 12317 |
| `KernelResult` | — | — | 12394 | — | — |
| `_dynamic_reasoning_policy` | — | 12437, 12445 | — | — | — |
| `GenerationBudgetMonitor.prepare_request` | — | 12693, 12703, 12704, 12705 | — | — | — |
| `GenerationBudgetMonitor.exhausted` | — | — | 12711, 12712 | — | — |
| `RuntimeActivityTracker.request_scope` | — | 12849, 12851, 12852, 12854 | — | 12858 | 12850 |
| `JackQwenKernel._expire_idle_discovery_checkpoints` | — | — | — | 12984 | — |
| `JackQwenKernel._activity_update` | — | 13021 | — | — | — |
| `JackQwenKernel._activity_request_scope` | — | 13033, 13043, 13050, 13052, 13053, 13060, 13061, 13062, 13066 | — | — | 13050, 13051 |
| `JackQwenKernel._cache_bind_stage_work` | — | 13104 | — | — | 13074, 13093 |
| `JackQwenKernel._run_stage` | 13230, 13254, 13263 | 13206, 13215 | 13188, 13189, 13205, 13213, 13217, 13267 | 13340, 13341, 13342, 13343 | 13118, 13120, 13124, 13135, 13146, 13151, 13173, 13224, 13226, 13250, 13252, 13301, 13302, 13319, 13321, 13333, 13335, 13383, 13385, 13432, 13434, 13450, 13452, 13457, 13472, 13474, 13488 |
| `JackQwenKernel._run_stage_streamed` | 14008, 14009, 14068, 14069, 14075, 14076, 14121, 14130 | 13751, 13801, 13804, 13875, 13881, 13888, 13891, 13932, 13962, 14506, 14508 | 13718, 13872, 13873, 13874, 13930, 13959, 13983, 14032, 14074, 14134, 14459 | 13795, 14231, 14232, 14233, 14234 | 13573, 13575, 13576, 13577, 13591, 13602, 13613, 13618, 13704, 13889, 13890, 13920, 13939, 13941, 13942, 13943, 13969, 13998, 14001, 14002, 14003, 14012, 14030, 14045, 14048, 14049, 14050, 14112, 14114, 14115, 14116, 14170, 14172, 14173, 14174, 14196, 14198, 14199, 14200, 14218, 14221, 14222, 14223, 14288, 14291, 14292, 14293, 14335, 14348, 14351, 14352, 14353, 14370, 14373, 14374, 14375, 14386, 14403, 14406, 14407, 14408, 14496 |
| `JackQwenKernel._run_stage_streamed.observe_long_cycle` | — | 13695 | — | — | — |
| `JackQwenKernel._run_stage_streamed.recover_optional_empty_stream` | — | — | — | — | 14475 |
| `JackQwenKernel._tool_interrupt` | — | — | 14531 | — | — |
| `JackQwenKernel._tool_call_ids` | 14547, 14548, 14553, 14554 | — | — | — | — |
| `JackQwenKernel._expire_pending_tool_resumes_locked` | — | — | — | 14583 | — |
| `JackQwenKernel._roll_tool_frontier` | — | — | — | 14636 | — |
| `JackQwenKernel._expire_pending_debugging_intake_resumes_locked` | — | — | — | 14701 | — |
| `JackQwenKernel._register_debugging_intake_resume` | 14719, 14724 | — | 14755 | — | — |
| `JackQwenKernel._consume_pending_debugging_intake_resume` | 14777, 14795, 14798 | — | — | — | — |
| `JackQwenKernel._retire_pending_debugging_intake_resume` | — | — | — | 14815 | — |
| `JackQwenKernel._run_debugging_intake_nonstream` | 14864 | — | — | — | 14832, 14836, 14861 |
| `JackQwenKernel._expire_pending_debugging_user_resumes_locked` | — | — | — | 14903 | — |
| `JackQwenKernel._register_debugging_user_resume` | 14924 | — | 14967 | — | — |
| `JackQwenKernel._consume_pending_debugging_user_resume` | 14990, 15008, 15009, 15014 | — | — | — | — |
| `JackQwenKernel._retire_pending_debugging_user_resume` | — | — | — | 15030 | — |
| `JackQwenKernel._resume_debugging_user_stage_nonstream` | 15052, 15053 | — | — | — | 15082 |
| `JackQwenKernel._register_stage_tool_resume` | 15146, 15152, 15155, 15159, 15163, 15257, 15258, 15296, 15297 | 15189 | 15315 | 15261, 15267 | — |
| `JackQwenKernel._phase4_pending_tool_call_snapshot` | 15333, 15334, 15343, 15345, 15348, 15349, 15370, 15378, 15381, 15382 | 15342, 15377 | 15374 | — | — |
| `JackQwenKernel._consume_pending_tool_resume` | 15484, 15486, 15487, 15503, 15504, 15511, 15512, 15519, 15521, 15522, 15529, 15530, 15539, 15540, 15570, 15571 | 15483, 15518 | — | — | — |
| `JackQwenKernel._pending_tool_resume_history` | — | 15607, 15642 | — | — | — |
| `JackQwenKernel._retire_pending_tool_resume` | — | — | — | 15689, 15691 | — |
| `JackQwenKernel._rearm_pending_tool_resume` | — | 15703 | — | — | — |
| `JackQwenKernel._required_completed_answer_from_stage` | 15716 | — | — | — | — |
| `JackQwenKernel._agentic_require_completed_stage` | 15725, 15726 | — | 15723 | — | — |
| `JackQwenKernel._complete_commit` | 15752, 15755, 15757 | 15775, 15779 | — | 15783 | — |
| `JackQwenKernel._complete_one_shot_execution` | — | 15799, 15814, 15823 | 15803, 15809, 15828 | 15807, 15827 | — |
| `JackQwenKernel._complete_flash_stage1` | — | 15841, 15844, 15853 | 15859 | 15857 | — |
| `JackQwenKernel._agentic_degraded_result` | — | 15878 | 15889 | 15881 | — |
| `JackQwenKernel._build_ultra_committed_result` | — | — | 15904, 15947 | — | — |
| `JackQwenKernel._finalize_ultra_synthesis_nonstream` | — | — | 15978 | — | — |
| `JackQwenKernel._run_code_debugging_nonstream` | 16084 | — | 16054, 16069, 16092 | — | — |
| `JackQwenKernel._resume_tool_stage_nonstream` | 16111, 16130, 16131, 16143, 16144, 16210, 16211, 16246, 16270, 16295 | 16262, 16312, 16314 | 16313, 16350 | — | 16178, 16328 |
| `JackQwenKernel._coder_finish_after_planner_nonstream` | 16386 | 16362, 16399, 16401 | 16400 | — | — |
| `JackQwenKernel._prepare_commit` | 16413, 16415, 16433, 16443, 16519, 16557, 16558, 16585, 16586, 16623, 16624 | 16537, 16539 | 16538, 16633, 16696 | — | 16651, 16678 |
| `JackQwenKernel._claim_request_resume` | — | 16709 | — | — | — |
| `JackQwenKernel._note_outer_stream_failure` | — | — | 16731 | — | — |
| `JackQwenKernel._request_resume_scope` | — | 16763, 16782, 16784 | — | — | 16766 |
| `JackQwenKernel._agentic_phase3g_settle_scope` | — | — | — | — | 16882, 16902 |
| `JackQwenKernel._tool_recovery_handoff_nonstream` | — | 16973 | 16947, 16979 | — | — |
| `JackQwenKernel._tool_recovery_handoff_stream.chunk` | — | — | 16990, 16994 | — | — |
| `JackQwenKernel._tool_recovery_handoff_stream` | — | 17038 | 17003, 17045 | — | — |
| `JackQwenKernel.run` | 17080 | 17069, 17071, 17077 | 17074, 17084 | — | — |
| `JackQwenKernel._run_impl` | 17149, 17150 | — | 17168 | — | 17127 |
| `JackQwenKernel.stream` | — | 17202, 17205, 17208 | 17232, 17235 | — | — |
| `JackQwenKernel._stream_impl.event` | — | — | 17269, 17277 | — | — |
| `JackQwenKernel._stream_impl` | 17298, 17300, 17365, 17379, 17380, 17398, 17399, 17425, 17426, 17450, 17451, 17515, 17516, 17522, 17724, 17726, 17728, 17793, 17853, 17856, 17858, 17920, 17994, 18000, 18052, 18129, 18238, 18242, 18304 | 17692, 17698, 17701, 17718, 17798, 17800, 17881, 17885, 17890, 17892, 17894 | 17524, 17526, 17697, 17716, 17754, 17773, 17775, 17799, 17811, 17833, 17835, 17891, 17906, 17915, 18024, 18157, 18181, 18214, 18248, 18250, 18330, 18344, 18346 | 17889 | 17688, 17957, 18059, 18067, 18072, 18097, 18108, 18110, 18141, 18143, 18173, 18175, 18185, 18187, 18275 |
| `JackQwenKernel._stream_impl.run_self_adversarial_stage` | 17650 | 17630 | — | — | 17533, 17540, 17555, 17557 |
| `_find_pi_control_bridge_manifests` | — | 18402 | — | — | — |
| `_load_pi_control_bridge` | — | 18422, 18435, 18457 | — | — | — |
| `_require_pi_control_bridge` | 18488, 18490, 18492 | — | — | — | — |
| `_proxy_pi_control_request` | 18581, 18583 | 18580, 18582 | — | — | — |
| `_orchestration_replay_limit` | — | 18596 | — | — | — |
| `OrchestrationEventHub.close` | — | — | — | 18630 | 18625 |
| `OrchestrationEventHub.probe` | 18647, 18649, 18653, 18655 | 18650, 18651, 18652, 18654 | — | — | — |
| `OrchestrationEventHub.subscribe` | 18670, 18671 | — | — | — | — |
| `OrchestrationEventHub.unsubscribe` | — | — | — | 18685 | — |
| `OrchestrationEventHub._source_run_epoch` | — | 18739 | — | — | — |
| `OrchestrationEventHub._publish` | — | 18780 | — | — | — |
| `OrchestrationEventHub._consume_stream` | — | 18800, 18816 | — | — | — |
| `OrchestrationEventHub._run` | — | 18839, 18840, 18841 | — | — | — |
| `app_lifespan` | — | 18861 | — | — | — |
| `enforce_kernel_auth` | 18892 | — | — | — | — |
| `_agentic_turn_transport_hint_from_request` | 18917, 18921, 18923 | — | — | — | — |
| `_agentic_shadow_capture_user_request` | — | 18999 | — | — | — |
| `_agentic_forensic_project_visible` | — | 19049 | — | — | — |
| `_agentic_forensic_freeze` | — | 19144 | — | — | — |
| `_agentic_flash_stage2_result` | — | 19159, 19166, 19173, 19176 | 19182 | — | — |
| `_agentic_current_forensic_binding` | — | 19207, 19209 | — | — | — |
| `_agentic_forensic_commit` | — | 19224 | — | — | — |
| `_agentic_begin_turn` | — | 19354, 19407, 19453, 19455 | — | 19473 | — |
| `_agentic_shadow_record_commit` | — | — | — | 19590 | — |
| `_phase4_executor_context_from_request` | 19630, 19631, 19639, 19640, 19647, 19648, 19653, 19654, 19659, 19660, 19665, 19666 | 19646 | — | — | — |
| `completion_envelope` | — | — | 19698 | — | — |
| `tool_lifecycle_observe` | 19897, 19899, 19901, 19912 | 19896, 19911 | — | — | — |
| `runtime_activity_status` | — | 19926 | — | — | — |
| `orchestration_tasks` | — | — | — | — | 19960 |
| `orchestration_cancel` | — | — | — | — | 19961, 19962 |
| `orchestration_events` | 19985, 19987 | 19984 | — | — | — |
| `orchestration_events.relay` | — | 19998 | — | — | — |
| `phase4_executor_path_admission` | 20025, 20028, 20029, 20035, 20036 | 20024 | — | — | — |
| `_project_tool_evidence_release` | 20047 | — | — | — | — |
| `jack_tool_evidence` | 20064, 20072 | 20062, 20067, 20070 | — | — | — |
| `_inspector_local_checked_path` | — | 20120, 20123, 20126, 20128, 20133 | — | — | — |
| `_inspector_local_handle_path` | — | 20145, 20149, 20152 | — | — | — |
| `_inspector_local_verify_opened_path` | — | 20159 | — | — | — |
| `_inspector_local_verify_fd` | — | 20173 | — | — | — |
| `_inspector_local_windows_names` | — | 20196, 20210, 20215, 20222, 20225 | — | — | — |
| `_inspector_local_metadata` | — | 20242, 20276, 20281, 20285, 20307 | — | — | — |
| `_inspector_local_execute` | — | 20330, 20339, 20341, 20349, 20363, 20365, 20371, 20377 | — | — | — |
| `_inspector_local_pending_execute` | 20395, 20422, 20426, 20435, 20437, 20441 | 20416 | 20433 | — | 20395 |
| `_jack_inspector_mcp` | 20462, 20467, 20469, 20473, 20492, 20495, 20511 | 20466, 20498, 20500, 20502, 20504, 20506, 20509 | — | — | — |
| `lmstudio_compatible_models` | 20560, 20561 | — | — | — | — |
| `_safe_public_stream` | — | 20627 | 20661, 20669 | — | — |
| `chat_completions` | 20682, 20698, 20769 | 20681, 20696, 20697, 20758, 20761, 20762, 20772 | 20770 | — | 20692, 20694, 20696, 20698 |
| `_enable_cli_branding` | — | 20841, 20865, 20872 | — | — | — |
| `_terminal_width` | — | 20899 | — | — | — |
| `_load_cli_config` | — | 21053, 21106, 21108, 21109 | — | 21134 | — |
| `_legacy_secondary_prompt_path` | — | 21180 | — | — | — |
| `_cli_input` | — | 21210, 21212, 21218, 21238 | — | 21225 | — |
| `_run_transactional_editor` | — | — | — | 21251 | — |
| `_security_center_policies` | — | 21292, 21299, 21317, 21318 | — | 21301 | — |
| `_security_center_summary` | — | 21351 | — | — | — |
| `_edit_security_center.apply_candidate` | — | 21381 | — | — | — |
| `_edit_security_center.remove_index` | — | 21390 | — | 21396 | 21389 |
| `_edit_security_center` | — | 21420, 21426, 21499, 21514, 21548 | — | 21460, 21540 | 21444, 21472, 21534 |
| `_prompt_value` | — | 21598 | — | — | — |
| `_apply_backend_preset` | — | — | — | 21658 | — |
| `_query_lmstudio_loaded_models_cli` | — | 21747, 21751 | — | — | — |
| `_backend_model_status` | — | 21761 | — | — | — |
| `_edit_loop_detector` | — | 22030 | — | — | 22022 |
| `_qualify_rolling_cli` | — | 22125, 22174 | 22164 | 22062 | — |
| `_edit_dynamic_reasoning` | — | 22231, 22232 | — | — | 22211 |
| `_edit_model_selection` | — | — | — | 22305 | — |
| `_edit_network` | — | 22431 | — | — | — |
| `_edit_advanced` | — | 22498, 22499 | — | — | — |
| `_probe_backend_models` | — | 22568, 22570 | — | — | — |
| `_prepare_backend_for_start` | — | 22632, 22640, 22659, 22669 | — | — | 22658 |
| `_test_backend` | — | 22704, 22716 | — | — | — |
| `_config_to_env` | — | — | — | 22738, 22739, 22740, 22741, 22742, 22743 | — |
| `_start_server_from_cli` | — | 22839, 22842, 22843, 22861, 22912, 22914 | — | — | — |
| `_connect_agent_from_cli` | — | 22956, 22957 | — | — | — |
| `run_cli` | — | 23012, 23083 | — | — | — |
| `_launch_context_monitor_failsoft` | — | 23132 | — | — | — |
| `run_server` | — | 23141, 23201 | — | — | — |
| `_delegate_secured_serving` | — | 23281, 23287 | — | — | — |
| `main` | — | 23294, 23297, 23305 | — | — | — |

### jack_responses_compat.py

Blob: `78d214d1cdb2cff819269d6a21e6d3c20014b4c7`; 801 source lines.

| Lexically grouped source scope | HTTP | Exception | Terminal | Retention | Recovery |
|---|---|---|---|---|---|
| `_tools` | 134, 146 | — | — | — | 195 |
| `_messages` | 234 | — | — | — | 304 |
| `_messages.flush` | — | — | — | 244 | — |
| `_choice` | 315 | — | — | — | 315 |
| `_chat_body` | 358, 362, 365, 370, 375, 379, 384, 385, 403, 409 | — | — | — | — |
| `_tool_item` | 448 | 439 | — | — | — |
| `_chat_events` | — | 470 | — | — | — |
| `_stream` | — | 550 | 586 | 567 | — |
| `register.responses` | 690, 691, 728, 780, 784 | 690, 726, 727, 766, 769, 770, 774, 779 | 781 | — | 722, 724, 726, 728 |

### jack_path_policy.py

Blob: `05e0299e11d353e5ea5d6c688a13cfc178947bca`; 3767 source lines.

| Lexically grouped source scope | HTTP | Exception | Terminal | Retention | Recovery |
|---|---|---|---|---|---|
| `PathAuthorizationOutcome` | — | — | 77 | — | — |
| `PathAuthorizationDecision.hard` | — | — | 88 | — | — |
| `CommandPathExtraction` | — | — | — | — | 140 |
| `_parse_custom_tool_contracts` | — | 217, 225, 234, 251, 261, 263, 270, 271 | — | — | — |
| `RuntimePathPolicy.__post_init__` | — | 296, 298, 303, 305, 308, 311, 316, 321, 327, 330, 335, 338, 347 | — | — | 305, 311 |
| `_expand_known_environment.percent` | — | 428 | — | — | — |
| `_expand_known_environment.powershell` | — | 439 | — | — | — |
| `_expand_known_environment` | — | 453 | — | — | — |
| `_normalize_known_windows_prefix` | — | 471, 480, 485 | — | — | 472, 481 |
| `_normalize_standard_win32_segment_endings` | — | 503 | — | — | — |
| `_policy_object_windows_path` | — | 523, 532 | — | — | — |
| `_require_canonical_absolute` | — | 557, 559, 561 | — | — | — |
| `normalize_represented_windows_path` | — | 579, 584, 587, 600, 606, 612, 619, 633 | — | — | — |
| `_normalize_policy_path` | — | 645, 646, 647, 648, 649, 650 | — | — | — |
| `path_is_within_or_equal` | — | 661 | — | — | — |
| `_default_windows_never_roots` | — | 701 | — | — | — |
| `_canonical_windows_root` | — | 715 | — | — | — |
| `build_runtime_path_policy` | — | 767, 776, 779, 789, 791, 792, 793, 799, 803, 812, 817, 818, 823, 829, 834, 847, 850, 851, 853, 856, 863, 873, 874, 884, 885, 898, 901, 902, 903, 919 | — | — | 812, 835 |
| `extract_structured_tool_paths.unique_object` | — | 965 | — | — | — |
| `extract_structured_tool_paths` | — | 969 | — | — | — |
| `is_command_capability_tool_name` | — | — | — | — | 1037, 1038 |
| `_command_text_from_arguments` | — | 1081 | — | — | — |
| `_expand_known_bash_environment.repl` | — | 1129 | — | — | — |
| `_expand_shell_home` | — | 1145, 1149 | — | — | — |
| `_normalize_powershell_filesystem_target` | — | 1197, 1202 | — | — | — |
| `_prepare_command_target` | — | 1220, 1222 | — | — | — |
| `_shell_tokens` | — | 1302 | — | — | — |
| `_bash_segment_targets` | — | — | — | 1572, 1590, 1604, 1615, 1658, 1701 | — |
| `_safe_default_windows_read` | — | 2571, 2617 | — | — | 2632 |
| `_default_windows_never_only` | — | 2716 | — | — | — |
| `authorize_command_tool_call` | — | 2797, 2810, 2812 | 2790, 2845, 2862 | — | 2736, 2741, 2748 |
| `_native_target_base` | — | 2941, 2944 | — | — | — |
| `_authorize_codex_command` | — | 2968 | 3003, 3017 | — | — |
| `extract_native_patch_targets` | — | 3072 | — | — | — |
| `_authorize_native_patch` | — | — | 3158 | — | — |
| `_authorize_native_image_read` | — | 3191 | — | — | — |
| `rewrite_literal_bash_home_call_for_workspace_release` | — | 3338 | — | — | — |
| `rewrite_structured_tool_call_for_workspace_release` | — | 3403, 3419, 3435, 3448 | — | — | — |
| `authorize_structured_tool_call` | — | 3479 | 3545, 3547 | — | — |
| `inspect_represented_path` | — | 3579, 3586, 3603, 3629, 3640, 3658 | — | — | — |
| `authorize_represented_path` | — | — | 3753 | — | — |

### jack_evidence_guard.py

Blob: `455aa47fca51695e9dd81b00227dff77506f8f65`; 2379 source lines.

| Lexically grouped source scope | HTTP | Exception | Terminal | Retention | Recovery |
|---|---|---|---|---|---|
| `StreamingIRQTextQuarantine` | — | — | — | 30 | 29 |
| `StreamingIRQTextQuarantine.__init__` | — | 36, 38, 40, 42, 44 | — | — | — |
| `terminal_stream_failure` | — | — | 87, 104, 106 | — | — |
| `resolve_tool_fragment_index` | — | 121, 130, 133, 134, 136, 141, 146, 149 | — | — | — |
| `tool_argument_text` | — | 161, 162, 163 | — | — | — |
| `merge_tool_argument_fragment` | — | 177, 185 | — | — | — |
| `iter_backend_sse_payloads` | — | 220 | — | — | — |
| `checkpoint_retiring_failure` | — | — | 244, 257 | — | — |
| `public_security_failure` | — | — | 281, 283, 284, 285 | — | — |
| `CanaryPattern.__post_init__` | — | 327, 329, 331, 333, 335, 337, 341 | — | — | 331 |
| `StreamingIRQCanaryInterrupt.__init__` | — | 357 | — | — | — |
| `DeterministicCanarySet.__init__` | — | 395, 397, 403, 412, 414, 426 | — | — | — |
| `RuntimeCanaryPolicy.__post_init__` | — | 544, 546, 548, 551, 553, 559 | — | — | — |
| `build_static_runtime_canary_policy` | — | 648, 665, 666, 671, 676, 687, 696, 698, 703, 708, 716, 722, 735, 741, 747, 749, 757, 766, 768, 779, 782 | — | — | 677, 724 |
| `StreamingCanaryDetector.__init__` | — | 800 | — | — | — |
| `_parse_sse_object` | — | 1057 | — | — | — |
| `_flush_event` | — | — | 1194 | — | — |
| `_guarded_stream` | — | 1222, 1282, 1302, 1343, 1430, 1477, 1696, 1757, 1785, 1882, 1888, 1904, 1927 | 1682, 1774, 1863, 1872, 1887 | 1566, 1856, 1883, 1912 | — |
| `_private_tool_proposal_values` | — | 2099 | — | — | — |
| `_install_private_tool_recovery_screen.screen` | — | 2138, 2141 | — | — | — |
| `_install_tool_evidence_release` | — | 2152 | — | — | — |
| `_install_tool_evidence_release.guarded_evidence` | — | 2161, 2180, 2187 | — | — | — |
| `install` | — | 2216, 2221, 2249, 2254, 2259 | — | — | — |
| `install.guarded_run` | — | 2304 | — | — | — |
| `install.guarded_stream` | — | 2333, 2337 | — | — | — |
| `nonstream_client_lifetime.watch_disconnect` | — | 2367, 2368, 2369 | — | — | 2365 |
| `nonstream_client_lifetime` | — | — | — | — | 2377 |

### jack_credential_guard.py

Blob: `9de9f8b1643f9b003827c30ee9d78ee64889ecd8`; 1016 source lines.

| Lexically grouped source scope | HTTP | Exception | Terminal | Retention | Recovery |
|---|---|---|---|---|---|
| `ProtectedCredential.__post_init__` | — | 76, 78, 80, 82, 84, 86 | — | — | — |
| `ProtectedCredentialInterrupt.__init__` | — | 118 | — | — | — |
| `RuntimeCredentialPolicy.__post_init__` | — | 136, 138, 140, 142, 144, 150, 152, 154 | — | — | — |
| `RuntimeCredentialPolicy.guard_model_payload` | — | 235 | — | — | — |
| `_validated_secret` | — | 249 | — | — | — |
| `_extra_header_sources` | — | 288, 290, 300, 315 | — | — | — |
| `_logical_sources` | — | 322, 360, 361 | — | — | — |
| `build_runtime_credential_policy` | — | 420, 422 | — | — | — |
| `merge_runtime_canary_policy` | — | 498, 500, 502, 504, 513 | — | — | — |
| `credential_collision_count` | — | 564 | — | — | — |
| `require_credential_suitability` | — | 578 | — | — | — |
| `_release_match` | — | 628 | — | — | — |
| `_orchestration_stream_project` | — | — | — | 782, 785 | — |
| `_clear_orchestration_stream_state` | — | — | — | 812 | — |
| `_orchestration_block_payload` | — | — | 818 | — | — |
| `_install_orchestration_release_guard` | — | 859 | — | — | — |
| `_install_orchestration_release_guard.guarded_consume` | — | — | — | 950 | — |
| `install` | — | 968, 974, 979, 981, 986, 991 | — | — | — |

### jack_phase10_dynamic_authority.py

Blob: `dec8e0dd28ec9aad29d2f284d48e97732e42ff4a`; 281 source lines.

| Lexically grouped source scope | HTTP | Exception | Terminal | Retention | Recovery |
|---|---|---|---|---|---|
| `_ids` | — | 23, 25 | — | — | — |
| `_recovery_material` | — | 33, 35 | — | — | — |
| `_material` | — | 58, 70, 74, 84, 86 | — | — | — |
| `PendingAuthority._verify_index` | — | 132 | — | — | — |
| `PendingAuthority._digest` | — | 142, 143 | — | — | — |
| `PendingAuthority.register` | — | 151 | — | — | — |
| `PendingAuthority.verify` | — | 161, 164, 166 | — | — | — |
| `PendingAuthority.verify_request` | — | 179, 190 | — | — | — |
| `PendingAuthority.interrupt` | — | 202 | — | — | — |
| `PendingAuthority.transition` | — | 218, 223 | — | — | — |
| `PendingAuthority.freeze` | — | 243 | — | — | — |
| `PendingAuthority.expire` | — | — | — | 258, 266, 267 | — |
| `PendingAuthority.retire` | — | — | — | 270, 276 | — |

### deep_reasoning_pi_stream.py

Blob: `9440509fec68700e7a9ba3f936672cb73517f2e3`; 207 source lines.

| Lexically grouped source scope | HTTP | Exception | Terminal | Retention | Recovery |
|---|---|---|---|---|---|
| `ReasoningSink.offer` | — | 42 | — | — | — |
| `interrupt_current_reasoning_stream` | — | 60 | — | — | 71 |
| `settle_interrupted_reasoning_stream` | — | 80, 82, 83 | — | — | — |
| `_sse_chunk` | — | — | 97, 103 | — | — |
| `deep_reasoning_pi_stream` | — | 137, 156, 159, 166, 194, 196, 197 | 154, 157, 183 | 188 | 113 |
| `deep_reasoning_pi_stream._consume_background_failure` | — | 204 | — | — | 201 |

### jack_consequence_gate.py

Blob: `cce7d5e457543f84e08a7e950b0d113c664e9b62`; 491 source lines.

| Lexically grouped source scope | HTTP | Exception | Terminal | Retention | Recovery |
|---|---|---|---|---|---|
| `(module)` | — | — | 18 | — | — |
| `_enum_values` | — | 144, 145 | — | — | — |
| `_require_compatible_outcome_type` | — | 150 | — | — | — |
| `_decision_for_fact` | — | 230, 234 | 176 | — | — |
| `evaluate_consequence` | — | 247, 249, 254, 273, 279, 282 | 269, 275 | — | — |
| `_legacy_path_decision` | — | 300, 301 | — | — | — |
| `install.governed_admission` | 476, 478 | 474, 476, 478 | — | — | — |

### jack_phase9b_enforcement.py

Blob: `714805e11e2e54b4cff4bab8af64665f51c7a35f`; 774 source lines.

| Lexically grouped source scope | HTTP | Exception | Terminal | Retention | Recovery |
|---|---|---|---|---|---|
| `(module)` | — | — | — | — | 5 |
| `_http_authority_scopes` | — | — | — | — | 51 |
| `Phase9BASGIGuard.__call__` | — | 121, 187, 193 | — | — | — |
| `Phase9BASGIGuard.__call__.guarded_send` | — | 167, 181 | — | — | — |
| `_consequential_stream_frame` | — | — | 221, 232 | — | — |
| `_selected_required_routes` | — | 244, 278, 281 | — | — | 252 |
| `install` | — | 373, 375, 377, 393, 413, 592, 606, 636, 648 | — | 727, 729 | 725, 726 |
| `install.guarded_stream` | — | 444, 448 | — | — | — |

### jack_phase11_privacy.py

Blob: `b8295de6ec717be83dc744e1f24c4a32c931b225`; 191 source lines.

| Lexically grouped source scope | HTTP | Exception | Terminal | Retention | Recovery |
|---|---|---|---|---|---|
| `PrivacyBoundary.permits_archive` | — | 80 | — | — | — |
| `ProtectedDiagnosticFormatter.format` | — | 101 | — | — | — |
| `install` | — | 110 | — | — | — |
| `install_http_diagnostic_guard.authority_unavailable` | 147 | — | — | — | — |
| `install_http_diagnostic_guard.guarded` | — | 176, 182 | — | — | — |

### jack_dynamic_reasoning.py

Blob: `6350d999f955846ba89e776c375697c49875c05c`; 383 source lines.

| Lexically grouped source scope | HTTP | Exception | Terminal | Retention | Recovery |
|---|---|---|---|---|---|
| `_count` | — | 21 | — | — | — |
| `admission_message` | — | 42 | — | — | — |
| `AttemptAccounting` | — | — | — | — | 52 |
| `IndependentBudget.__post_init__` | — | 114 | — | — | — |
| `independent_stage_budget` | — | 131, 133, 147 | — | — | — |
| `QualificationIdentity.__post_init__` | — | 202, 204 | — | — | — |
| `BackendQualification` | — | — | — | — | 211 |
| `startup_dynamic_reasoning_choice` | — | 245 | — | — | 234 |
| `independent_request_budget` | — | 282 | — | — | — |
| `measure_llamacpp_rendered_tokens` | — | 340, 344, 381 | — | — | — |

### jack_agent_connections.py

Blob: `5aecb96b729060f06bcb26ef89d9a71e648afb4a`; 810 source lines.

| Lexically grouped source scope | HTTP | Exception | Terminal | Retention | Recovery |
|---|---|---|---|---|---|
| `_registered_codex_executable` | — | 79 | — | — | — |
| `_local_endpoint` | — | 110, 118 | — | — | — |
| `_identity_request` | — | 132, 135, 138, 140, 141 | — | — | — |
| `discover_live_runtimes` | — | 166, 171 | — | — | — |
| `verify_runtime` | — | 188, 190, 200, 203, 206 | — | — | — |
| `launch_pi` | — | 237, 240, 245, 263, 278 | — | — | — |
| `_codex_command` | — | 297, 300, 303, 307 | — | — | — |
| `_codex_overrides` | — | 356 | — | — | — |
| `_codex_session_overrides` | — | 477, 487, 506 | — | — | — |
| `_codex_session_home` | — | 535 | — | — | — |
| `_windows_codex_console` | — | 570 | — | — | — |
| `launch_codex` | — | 589, 612 | — | — | — |
| `_run_owned_codex_foreground` | — | 635, 637 | — | — | 626 |
| `_windows_direct_child` | — | 694 | — | — | — |
| `wait_for_managed_runtime` | — | 714, 717, 729, 734, 743 | — | — | — |
| `stop_managed_server` | — | 754, 760 | — | — | — |
| `run_managed_harness` | — | 775, 777 | — | 784 | — |

### jack_secure_entrypoint.py

Blob: `b77dbdbcff2174e209665d716aba81b5fed15913`; 400 source lines.

| Lexically grouped source scope | HTTP | Exception | Terminal | Retention | Recovery |
|---|---|---|---|---|---|
| `_record_phase8_source_event_failsoft` | — | 57, 59, 64 | — | — | — |
| `_Phase8OrderedLedgerObserver.disable` | — | — | — | 103 | — |
| `_Phase8OrderedLedgerObserver.observe` | — | 141, 153, 158 | — | 134 | — |
| `_install_phase8_ledger_observer` | — | 211 | — | — | — |
| `_install_phase8_ledger_observer.observed_verify_now` | — | 277, 280 | — | — | — |
| `_install_phase8_ledger_observer.observed_suspend` | — | 311, 314 | — | — | — |
| `main` | — | 333 | — | — | — |

### jack_executor_contract.py

Blob: `451a38c2f0e7c6da9a7265d2829bc106e39b7aeb`; 101 source lines.

| Lexically grouped source scope | HTTP | Exception | Terminal | Retention | Recovery |
|---|---|---|---|---|---|
| `(module)` | — | — | — | — | 5 |
| `effective_protection` | — | 27, 30 | — | — | 27 |
| `ExecutorCapability` | — | — | — | — | 48 |
| `ExecutorQualification` | — | — | — | — | 65 |
| `require_strict_qualification` | — | 92, 100 | — | — | — |

### jack_credential_resource_guard.py

Blob: `00dbae6596b48880da671c4dc2ab169d53995d7d`; 222 source lines.

| Lexically grouped source scope | HTTP | Exception | Terminal | Retention | Recovery |
|---|---|---|---|---|---|
| `ProtectedCredentialResource.__post_init__` | — | 30, 32 | — | — | — |
| `RuntimeCredentialResourcePolicy.__post_init__` | — | 49, 51, 53, 58, 60, 62 | — | — | — |
| `CredentialResourceAuthorityFact.__post_init__` | — | 81, 83, 85 | — | — | — |
| `_canonical_resource_path` | — | 98, 102 | — | — | — |
| `_resource_id_for_path` | — | 118 | — | — | — |
| `install` | — | 161, 168, 174 | — | — | — |
| `fact_for_canonical_target` | — | 211 | — | — | — |

## Bounded native schema interoperability — candidate implementation

R03/R13-14: admit common Draft 2020-12 local acyclic root $defs/$ref, anyOf/oneOf/allOf, default annotations and schema-valued additionalProperties; independently validate the complete answer against a bounded compiled schema, without rewriting the detached backend wire contract. Reject unresolved/remote/recursive references, unsupported keywords and evaluation-limit exhaustion explicitly. Existing native and cross-API regression cases strengthened, no additional test count. Staged wrapper incompatibility remains explicit pending transport qualification. No backend capability or live qualification claimed. R07 claimed-record recovery remains separately open.

## Settled inference retry accounting — candidate implementation

R07/R13-21: an accepted stage-1 checkpoint that has been fenced and then cleanly rearmed may reopen the durable transfer boundary only when its ledger has known, settled zero consumption or independently controlled known consumption with preserved nominal limits and receiver qualification identity. The existing sealed record includes the detached ledger and exact accepted evidence; restoration reconstructs that ledger, not a fresh allowance. Controls must be requalified; stale boot ownership, unknown consumption, consumed conventional inference without enforceable independent controls, active dispatch, frozen retrospective attempts and privacy-ineligible records do not gain restart permission. The prior claimed record remains fenced on storage failure; live eligible retry remains available. Existing restart test strengthened. Abrupt process death during active generation still requires separate settlement/effect-publication design; this is not full R07 closure or live qualification.

## Atomic durable tool-frontier handoff — candidate implementation

R07/R13: the owning live request now supplies its accepted durable predecessor when publishing a successor suspension. The existing store verifies boot and claimed/accepted evidence ownership, inserts the successor and retires the predecessor in a single SQLite transaction before normal tool-call release. The caller cannot nominate a predecessor using IDs or text. Privacy-ineligible successors still follow existing non-durable retirement rules; the normal process-local cleanup remains idempotent. This closes the dual-frontier publication gap for eligible durable suspensions, not the acknowledgement gap between publication and client receipt. It does not reopen uncertain generation or grant fresh allowance. Existing durable recovery regression strengthened; deterministic and live qualification pending.

## Abrupt conventional inference restart — candidate implementation

R07: before actual backend wire dispatch, the owned claimed checkpoint records whether the request had no independent kernel allowance or finite generation cap. Classification is monotonic within that logical attempt; bounded or unknown dispatch cannot be relabelled conventional. For operator-provisioned private local storage, an eligible new boot may restore the exact authenticated task and accepted tool evidence only when the prior same-host process is demonstrably absent, no successor superseded the frontier, and no frozen retrospective work is involved. The interrupted attempt is represented with unknown consumption; the receiving operation is conventional-only, with completed/unresolved mutation replay protection and stage-local corrective guidance. Existing scope, result, journal and executor checks remain binding. Extended/bounded or unclassified active attempts remain fenced if remaining allowance is unknown. Legacy records cannot infer crash eligibility. PID reuse or indeterminate liveness prevents automatic transfer. No new test cases or dependencies; expanded existing regression. Real crash qualification remains pending.

## Batch A — proportional recovery admission

R07/R09/R13: recovery-only effect classification now consults exact operator-owned tool contracts, existing native inspection/operation rules and represented command analysis; absence of positive mutation evidence is UNKNOWN, not a read grant. For abrupt inference recovery, exact previously returned unknown-effect operations are also considered, including compact receipts. The established accepted successful mutation-bearing frontier may permit earlier confirmed-success known mutations again; unknown outcomes remain protected. This is reported/evidence-bound progress, not proof of physical change. Replay partitioning is shared by streaming and nonstreaming before sequential scheduling and after normal schema and real path authority; it preserves positively observational siblings and defers effects whose independence is unestablished, without giving any new authorization. Existing deferred notices/withheld IDs and recovery guidance are reused. Existing regression expanded; no test-count increase. Unknown semantic equivalence across unrelated tools, independently verified changed state, executor acknowledgement and end-to-end crash/replay qualification remain open; do not infer effect identity from similar names or claim universal exactly-once execution. This is a bounded Batch A correction, not complete R07/R13 closure.

## Batch A — retain recovery scope and original effect provenance

R07/R13: the same-stage abrupt recovery advisory now carries a host-owned marker in canonical history, so a successor read checkpoint does not erase unresolved-effect replay protection. New inference operations retain their ordinary independent accounting; the marker is not an interrupted-meter flag and does not cross active user/stage boundaries. Result projections derive recovery effect using the accepted executor context and retain it in compact receipts; historical calls without this metadata do not borrow the current receiver's dialect. An explicit request-level shell dialect does not bind arbitrary custom/MCP tools to a command capability. Exact callable names and canonical arguments define the recovery match; case-folding or similar tool names cannot establish equivalent effects. Scope and classification coverage extended in the existing regression. No universal equivalence or physical mutation proof is claimed: effect aliases, absolute/relative target equivalence, actual changed-state and external execution acknowledgement still require established adapter facts and live evidence. Ordinary tool authorization is unchanged.

## Batch A — recovery projection contract and compact callable identity

R07/R13: candidate 7b5dc018 deterministic run 49224231799 reported 1,366 passed and four failed legacy internal result-contract assertions. Keep the original accepted-result projection intact rather than weakening those assertions: recovery-effect classification now enriches the host-owned working history at the shared stage-resume boundary, based on the sealed released call and original accepted executor context. Both streaming and nonstreaming paths consume that history. Existing ingress sanitization and backend projection strip private _jack_ fields. Compact receipts prefer the admitted callable identity over a caller-reported result name; a renamed result must not change recovery identity. Two existing regressions are extended, no new test cases or dependencies. Original result and accounting evidence remain unchanged. This does not establish cross-tool semantic equivalence, independently verified changed state, or universally exactly-once native execution. Qualification of this candidate and remaining Batch A disposition are open.

## Batch A — bounded recovery scope and stable native inspection evidence

R07/R13: candidate 4cd67a24 run 49225711396 returned 1,364 passing and six failing Inspector/Architect stable native-read history assertions. Preserve exact native read evidence shape, while retaining classification for all contextual, custom and potentially consequential calls. Do not loosen the existing six assertions. Replace the stage-wide reported-success mutation frontier with the actual host recovery boundary: subsequent ordinary work is outside the interrupted prefix, unrelated success does not reconcile a previously interrupted operation, and another interruption establishes a new boundary. A fresh request-local streamed empty retry covers its current prefix. Pair raw result evidence with its nearest released callable once rather than reusing a result across older identical call IDs. This corrects the broad A4 shortcut without creating a persistent blacklist of all later work. Reported failure retains the existing operational-retry semantics; partial failed effects and independently confirmed changed state still require qualified executor evidence. The existing host path/authority contracts do not attest cross-tool effect equivalence; do not infer it from names, matching resource paths, schemas or a caller's shell declaration. A5 across distinct callable implementations remains explicitly unqualified; same exact callable identity is shared across transport and compact history. No new dependencies, test cases, prompts or execution grants. CI and live qualification pending.

## Batch A qualification correction and Batch B partial-answer boundary

R07/R13: c6490f7c qualification run 49226422835 returned 1,368 passing and two failures. Preserve static operator-registered observational evidence shape just as for native reads; context-dependent classification and possible mutation provenance remain retained. Replace the obsolete regression expectation that unrelated reported SUCCESS removes replay protection: the existing regression now verifies protection of the interrupted prefix and ordinary admission of post-boundary work. This is an explicit correction of a superseded invariant, not suppression of an unexpected failure. A4 physical changed-state reconciliation and A5 equivalence of distinct executor implementations cannot be certified from represented paths, status reports or matching argument shapes; keep them open for qualified executor evidence, with no invented alias authority or blanket cross-tool ban.

R10/B5/B8: generation-budget exhaustion now uses the same answer-authority projection as incomplete backend terminals. Internal Architect plans, retrospective memory and diagnostic passes cannot be promoted to final answer text; already forwarded native/final-report/Synthesis output is not duplicated; provisional Agentic A1 and genuine nonstream partial answers remain available as incomplete output. Structured length exhaustion preserves partial document bytes without adding a prose suffix; terminal length remains explicit. No new generation, memory commit, execution grant, or budget renewal is introduced. Existing regression expanded without adding cases. This does not yet recover durable accepted evidence when interrupted metered inference is fenced, or solve all structured-output compatibility. Deterministic and live qualification pending.

## Batch B — evidence recovery without generation authority

R07/B1–B3: separate retrieval of retained claimed durable evidence from executable checkpoint restoration. A new explicit authenticated POST /jack/recovery/evidence accepts the exact original user artifact and released assistant tool proposal, with no caller result intake. It uses the encrypted scoped store's existing locator, full frontier, expiry and demonstrably absent same-host owner checks; it cannot register, claim, rearm, transfer ownership, invoke discovery/inference or renew an allowance. The ordinary executable load/claim fence remains unchanged for bounded/unknown interrupted inference. Return active-task accepted result content and compact receipts (reported outcomes, not physical effects), prior recorded usage with unknown interrupted consumption, and any exact sealed frozen answer explicitly as evidence, not a successful task commit. Do not expose canonical history, reasoning, system framing, private memory or executable controls. Use the same authenticated credential/Canary evidence release gate as existing tool evidence. Retired, privacy-ineligible, ambiguous, live-owner and expired records remain unavailable. The existing durable restart regression exercises dead bounded-owner observation, exact task matching, unchanged database and continued generation refusal. No new test cases or dependencies. Endpoint qualification and live crash testing remain pending; this does not close the publication/client acknowledgement gap or recover untransmitted tokens, non-durable work or erased records.

## Batch B — frozen-answer acknowledgement boundary and protected recovery route

R07/B4: ed52baff deterministic run 49228085447 passed all 1,370 cases. Successful or explicitly degraded Agentic A1 publication now retires executable checkpoint authority while retaining its already sealed privacy-eligible frozen answer and accepted evidence for the existing six-hour locator window. The same exact-task/frontier recovery endpoint may read the retired record without another inference, claim, or ownership transfer. Generic terminal/security retirement, successor handoff, and privacy-ineligible state do not acquire this retention entitlement. A demonstrably absent owner of a frozen record can also yield evidence-only recovery before retirement, without implying a successful task commit or reopening retrospective generation. Explicitly register the recovery route and its store/projection functions in the existing runtime-code integrity guard under the same model/common authority scope as tool-evidence release. No new store or test cases; existing Flash regression covers ordinary retirement followed by evidence-only retrieval and continued executable refusal. This closes the retained A1 deletion/acknowledgement gap for eligible tool-resumed Agentic responses, not all native/structured terminal artifacts, exact retrospective wire memory, a lost successor-call delivery acknowledgement, or the cross-database freeze/journal publication gap. Neither client receipt nor executor settlement is inferred from server publication. Deterministic, combined security and live qualification remain pending.

## Batch B — successor publication and accepted predecessor evidence

R07/B4: a durable successor now atomically retires its predecessor's execution authority while retaining a minimal, privacy-eligible evidence-only predecessor record: the exact host-selected user artifact, released predecessor callable identity, accepted results and recorded usage. No full duplicate cognitive history, hidden memory or successor executable proposal is retained in that predecessor record. The previously published exact frontier can retrieve its accepted batch using the existing guarded evidence endpoint even if the caller never received the successor proposal. The response reports successor delivery and execution as unknown, and ordinary resume/claim remains forbidden for the retired predecessor. Existing cleanup cannot erase the retained predecessor before its normal locator expiry. Older batches retain their own locators; this is not a transcript-export API. This closes the predecessor evidence-loss component of the successor acknowledgement gap; a harness/executor acknowledgement contract is still required to resolve uncertain delivery or settle actual effects. No new test cases, dependency or execution grant. Cross-database freeze/journal publication and native terminal artifacts remain separate. CI, combined security and live qualification pending.

## Batch B — scoped structured output and retirement compatibility

R07: 6b2107e5 deterministic qualification run 49230011461 returned 1,369 passing and one failure. Generic durable retirement now retains its original two-argument call contract; only explicit eligible frozen-answer retirement supplies the retention flag. This preserves expiry-failure containment and the existing regression without weakening its assertions.

R03/B6–B8: the existing bounded local validator now supports deterministic numeric and string/array/object cardinality bounds, with validation of constraint values and no new schema engine, dependency, remote reference or regex execution. The legacy Deep Research pipeline has a genuinely unwrapped final Synthesis channel; strict structured output is admitted there, forwarded only to Synthesis, and verified before successful final termination on both streaming and nonstreaming paths. Thesis and Antithesis remain advisory with their original prompts/authority. Native profiles remain unchanged; Agentic/Flash/Coder memory and Work ID framing, Ultra review, experimental Deep Reasoning, Debugger and Translator are not silently removed or redesigned to make structured output fit. Existing regression expanded for bounded validation and actual staged backend request projection. Combined security, deterministic qualification and end-to-end/live transport evidence remain outstanding. The cross-store journal/freeze gap and native durable terminal evidence remain open; do not equate this change with full Phase 0 closure.

## Batch B — answer evidence before forensic fingerprint publication

R07/B4: at 55dd88a1 deterministic run 49231252090 passed all 1,370 cases. Tool-resumed Agentic A1 now seals the eligible completed answer and its existing owned checkpoint before the forensic journal commits its fingerprint, after validating the journal's owned attempt and legal transition. Both transports use the same append/freeze contract. An abrupt exit after the encrypted write but before the journal commit retains evidence without establishing retrospective execution authority; ordinary restart still requires the matching journal state and fingerprint. No new store, locator, execution grant, budget, dependency or test cases. The existing Flash regression observes the actual intermediate publication boundary and checks that it cannot restore executable authority before journal commit, then exercises normal frozen continuation. This narrows the abrupt-process-exit loss window; it is not a distributed atomic commit, automatic repair of a mismatched journal, recovery of unpersisted/private work, or proof of recovery from arbitrary storage failure. Native terminal artifacts, successor delivery/settlement, security and live qualification remain open. Candidate deterministic qualification pending.

## v1.4 — owner-directed operational stall awareness and incomplete-handoff continuity

At `bb332b46`, deterministic run [49233306113](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49233306113) verified 1,370 passed, zero failed, two warnings, 72.75 s. The preceding A1 publication-order change is deterministically green, not combined-security or live qualified. The native terminal, journal mismatch/storage failure, exact retrospective wire and successor delivery/settlement obligations are not waived.

| ID | Source-confirmed observation | Required disposition and evidence status |
| --- | --- | --- |
| R13-25 (K7, ACG, R08/R09) | `jack_tool_recovery.py: ToolRecoveryState.progress, _reset_failure_streak, fail, operation_key`; `jack_kernel.py: _tool_recovery_record_results, _tool_recovery_check, _pending_tool_resume_history`. Unrelated successes clear global and same-operation streaks/events; mixed successful siblings can obscure guidance. | OPEN. Bounded host-owned per-operation observations, repeat-error advisory signals and sealed checkpoint material; preserve existing security and global thresholds. Distinguish reported failures from pre-execution rejections, UNKNOWN and duplicates. Abbreviated operation keys and identical error text cannot prove unchanged state, effect equivalence or authorize a new hard ceiling. Verify productive debugging, genuine repeated difficulty, batch ordering, model continuity and negative controls. |
| R13-26 (ACG, K7, R08–R10) | `ToolRecoveryState.advice`, `_stage_recovery_advice`, tools-off recovery handoffs. Repeated ordinary failures can prompt continued attempts without consistent permission to report genuine blockers. | OPEN. Role-aware proportionate guidance permitting useful honest incomplete work when no viable authorized method remains. Preserve Architect handoff, Inspector research, memory-only stages, Flash and One-Shot contracts, independent accounting and security. No mandatory new model call or premature forced handoff. Audit the existing tools-off handoff's actual generation, authority, format and terminal behavior. |
| R13-27 (K8, R07/R10) | `_coder_planner_prior_knowledge` selects M only; `_compact_agentic_completed_capsules` preserves opaque fallback but does not authenticate an incomplete H; journal `fail/match_visible/match_visible_turn` lacks a distinct H publication contract. | OPEN. Authenticated incomplete H with exact owner/task/attempt and screened wire/evidence provenance through existing stores; historical data projection alongside M where appropriate without elevating claims to verified facts or granting executable authority. Preserve all unique/incomplete evidence and K8 fallback; no false completion, effect replay, budget renewal, hidden-memory disclosure or One-Shot erasure violation. Verify exact/forged/altered/cross-owner replay, interruption, next Architect task identity, structured/native compatibility and both APIs/transports. |

Binding detailed contract and acceptance oracles: [Omni v1.4 corrective addendum](Jack_Kernel_Omni_Whitepaper_v1.4.md#v14-binding-corrective-addendum--universal-operational-stall-awareness-and-incomplete-handoff-continuity). Auditor's proposed extra identical-error hard ceiling and counter-only cloud/staged escalation are not adopted. No source implementation or live qualification is asserted by this documentation revision. Preserve all earlier register entries and unfinished obligations.

## Batch B — native terminal evidence retirement (v1.4)

R07/B4, R03/R10: native unwrapped authoritative tool-resumed answers were retiring the durable record before final structured validation and answer publication. Both transport paths now validate an applicable structured contract before successful retirement; an eligible explicit stop with nonempty authoritative content atomically retires the existing claimed encrypted checkpoint while retaining the terminal answer, accepted evidence and recorded cumulative usage. The existing exact-task/frontier guarded evidence endpoint exposes terminal material as evidence only, with client delivery unknown; no executable continuation or allowance renewal. Generic retirement, unsupported profiles, incomplete/invalid terminal states and privacy-ineligible records do not acquire this successful-terminal retention entitlement. Existing native structured-output regression exercises both kernel transport paths after tool acceptance, exact answer recovery and executable refusal. No new storage, model call, prompt, dependency or test case. This covers eligible tool-resumed native terminal answers only, not initial tool-free answers, partial terminal output persistence, Agentic retrospective wire recovery, successor settlement or authenticated H. Combined security and live qualification, R13-25–27 and all other existing obligations remain OPEN. Deterministic qualification pending.

Native terminal retirement explicitly preserves ordinary completion when an accepted result was privacy-ineligible for durable storage. The live sealed checkpoint still owns the task; the durable record remains nonrecoverable and is retired without storing the protected material. The same representative regression checks privacy-declined completion in both modes. No new test case. Qualification pending.

## v1.4 production batch — R13-25–26 operational observations and ACG

The shared recovery tracker now retains bounded per-operation reported-failure observations across unrelated successful results. The additional advisory identity hashes the represented callable, arguments, stage and available executor context; it is not authority or proof of resource equivalence. Duplicate accepted results and UNKNOWN do not create observations; a matching reported success clears that operation only. Mixed same-operation success/failure does not imply chronology; equal full-error digests count at most one repeat per batch. Bounded entries have deterministic recency eviction, and advisory severity is emitted only on a new threshold crossing. A successful sibling cannot suppress the separate new operational notice. New fields participate in the existing pending-authority seal; legacy recovered material defaults to empty observations without inventing counts. Existing pre-execution rejection/security streaks and hard ceilings are unchanged; no additional hard ceiling or tool grant. Strong guidance permits honest useful incomplete work when genuinely blocked, with existing role-specific projection extended for Inspector, Debugger, retrospective and One-Shot boundaries. No extra generation or static prompt change. R13-25–26 production implementation advanced; combined behavioral, security and live qualification remain open. R13-27 authenticated H, remaining terminal/publication and structured contracts, and all prior requirements remain OPEN. No additional regression cases were added in this production batch.

## v1.4 production batch — R13-27 authenticated incomplete-handoff continuity

Implemented a distinct journal H terminal outcome for owned failed Agentic attempts. The fingerprint journal binds exact H bytes, original task hash, owning attempt, runtime/lane, and separately hashed host-report prefix; no raw H or private reasoning is stored there. Exact, unambiguous caller replay may be projected as historical H, with original user objective and attributed host-reported outcomes alongside model-authored text in Architect historical data; ordinary Agentic Stage 1 also receives historical data rather than an authenticated success. M/A1 success matching and K8 fallback remain intact. A handoff cannot promote a live or successful attempt, authorize tools, renew budget, or bypass One-Shot erasure. Ordinary operational terminal retirement retains eligible previously accepted encrypted evidence through the existing evidence-only route; security-denial retirement is not given this entitlement. This preserves accepted results, not proof of executor effects or exact H delivery. H publication covers owned failed recovery handoffs and eligible known incomplete/budget terminal outputs; exact streamed replay depends on the caller retaining the actual H bytes, and ambiguous or mismatched replay remains unverified. Existing optional tools-off generation policy, full response/transport aggregation, H retention after lost delivery, native non-Agentic historical projection, and final combined qualification remain open. No new regression cases, model calls, stores, or static prompts. All previous obligations remain open until disposition.

R13-27 / R07 follow-through: eligible H now attaches to the already retired encrypted incomplete record, before the journal commits the exact H fingerprint, after validating the owning failed attempt. It uses the original locator, same boot, Stage-1 owner, privacy screen and immutable accepted evidence; no fresh executable state. The existing recovery route can return the retained incomplete handoff portion and host-report boundary if delivery was lost, explicitly with unknown client delivery. Journal failure does not turn the handoff into successful completion; optional retention failure does not erase normal caller output. Scope remains eligible tool-resumed Agentic H, not all native, initial tool-free or arbitrary interrupted partial wire material. R13-26 compatibility: preceding run 49236532841 on e57ccd45 reported 1,369 passing and one failure due to changed generic retrospective guidance. Restore the original tools-off retrospective advice contract at the production source, not by weakening the test. No new regression cases. Combined qualification pending.

## Batch B — native incomplete terminal and retrospective wire preservation

At 9107f306, deterministic run 49238109884 completed successfully. Production correction: native tool-resumed recognized partial terminals now retire with exact available answer bytes and actual finish reason; known incomplete backend terminals are settled rather than implicitly treated as a transport interruption. For budget/operational exceptions preserve the full answer-authorized partial text separately from the nonduplicating public notice. No hidden stage text or successful-structured certification. When a terminal artifact is privacy-ineligible, separately eligible accepted results remain recoverable; if prior material is itself ineligible, no durable material is retained. R07: exact public Agentic two-stage/Flash content (including visible Work ID) is sealed on an eligible existing frozen checkpoint before the journal commits its fingerprint, without storing hidden R2 or granting execution. Both transports use the same publication helper. Evidence-only retrieval requires journal corroboration of the exact task, wire, owning attempt and runtime/lane; a mismatched/unavailable journal does not release uncommitted retrospective content. Retention is optional under the existing privacy/availability contract; no new store, inference, test case or successful-completion assertion for incomplete results. Remaining journal mismatch repair, unpersisted tool-free responses, arbitrary partial wire recovery, executor settlement, optional recovery dispatch/accounting, broader protocol qualification and all other Omni obligations remain open. Exact candidate qualification pending.

## Batch B — terminal recovery summary ownership and accounting

R09/R10/R13-26: the existing optional tools-off terminal summary previously ran after normal request scope exit without reacquiring concurrency capacity and returned a successful stop despite an explicit incomplete task. Both transport paths now retain the host handoff independently, report operational_incomplete, publish response-local cumulative usage without charging previous tool-resumed calls again, and reconcile actual available summary usage on the same eligible stage ledger. Optional inference reacquires the existing request semaphore and activity scope; tools remain disabled and proposals withheld. Do not dispatch the extra summary on immutable policy exhaustion, Flash/One-Shot, Architect, retrospective memory, or intermediate Debugger passes, or when the current stage ledger cannot safely supply its remaining qualified allowance. The host evidence/role boundaries remain available without compulsory generation. No new inference path, subsystem, or regression case; existing optional summary remains for eligible answer-owned work. Exact candidate qualification and live behavior remain pending; all other obligations are retained.

## Batch B — structured-output terminal authority and independent evidence retention

R03/R07/R10: preserve the existing explicit HTTP 502 contract for invalid structured output, but classify the known format or terminal failure as operational completion failure rather than a disconnected transport. On both native tool-resume transports, retire the owned executable frontier while retaining eligible accepted tool evidence and available answer-authorized invalid/partial bytes with an explicit operational_incomplete disposition and recorded usage. Never claim schema validation success, reissue completed tools, expose private intermediate-stage text, or inject prose into a strict JSON document. Native initial-request error behavior and staged memory contracts remain intact. R07: a privacy-ineligible frozen answer no longer deletes independently eligible accepted tool evidence on ordinary completion; retain the original screened material under evidence-only retirement. A completed Agentic journal now marks its in-memory lifecycle complete immediately; if the request detaches before normal retirement, corroborate exact frozen owner/hash and journal completion, retaining existing frozen evidence instead of rearming or deleting it. Security retirement and One-Shot boundaries remain unchanged. No new storage subsystem, model call, prompt, dependency or regression case. Remaining crash/settlement and live qualification limitations are not waived. Exact combined candidate qualification pending.

## Batch B — accepted evidence across privacy-ineligible successor publication

R07/R13: source review at 5d0d6848 identified a predecessor publication gap: an ineligible successor returned before the atomic retirement boundary, permitting subsequent ordinary cleanup to delete independently eligible accepted predecessor results. The existing durable publication transaction now retires the owned claimed predecessor before successor release even when the successor cannot be retained. It records only the screened predecessor batch and original target; it neither persists the ineligible successor nor grants any executable recovery entitlement. A claimed predecessor whose accepted material was itself screened out may be retired without fabricating evidence. Existing same-boot ownership and in-memory accepted-state verification remain required. The evidence-only reader also recognizes a demonstrably absent owner of an accepted pre-dispatch record, without changing boot ownership, claiming, rearming, or dispatching inference. The ordinary execution-recovery fence is unchanged. Existing recovery regression expanded to exercise the two boundaries without adding collected cases. Production commit d6188e19; regression commit c8faa7a2. Exact combined deterministic/security and live qualification pending. No new store, dependency, prompt, model call, or executor grant. Actual native executor acknowledgement, physical effect reconciliation, arbitrary interrupted wire recovery, and other previously open Omni requirements remain open; no client delivery or successful execution is inferred from publication.

## Batch B — recognized upstream stream failure after answer material

R07/R10/R13-27: distinguish an upstream SSE failure after available answer-owned text from an ordinary client detach. The backend identifies malformed SSE, upstream error, and missing-terminal conditions explicitly; the streamed stage converts the recognized failure (or an upstream transport read error) with already accumulated answer-owned content into the existing operational-incomplete path. Agentic Stage 1 preserves an incomplete public handoff; eligible native authoritative output and final Debugger report use their existing incomplete contracts. Strict structured output preserves its HTTP failure/validation boundary rather than fabricating a valid JSON completion. Prior streamed native text is not emitted again; the incomplete terminal's reported usage is response-local. Internal/non-answer stage content is not newly published by this change. An empty or otherwise ineligible interrupted stage retains its previous handling, as does client detachment. No additional inference, store, prompt, dependency, or collected regression case. Production commit 14c183e9; existing disconnect regression extended at f9936616. This does not provide arbitrary crash recovery of unpersisted streaming text, exact delivery acknowledgement, native executor settlement, or broad live backend qualification. All earlier obligations remain OPEN. Exact candidate deterministic and security/live qualification remain pending.

The previous pre-dispatch negative-control fixture incorrectly simulated a live owner as dead; commit 89fdf580 corrects the liveness simulation without weakening the production ownership boundary. Requalification is required; cancelled runs do not constitute successful evidence.

## Batch B — Architect-to-Coder inspection evidence retirement

R07/R08/R13 / SCI: the existing nonstreaming and streaming Coder transitions capture the owned Architect specification and then retire its accepted inspection checkpoint before Executor dispatch. At d55a39b5, ordinary retirement erased the eligible durable tool evidence even though the user task was not yet complete. Both transitions now use the existing evidence-only incomplete-task retirement for eligible non-One-Shot work. The original exact released frontier remains the authenticated retrieval locator; the existing privacy checks govern retention and release. Architect does not gain answer or execution authority, no Planner work is repeated, the original task and live Coder projection are unchanged, and no new store or schema is introduced. One-Shot lifecycle and existing optional Coder goal artifact remain unchanged. The existing Architect inspection/resume regression now checks recovery before Coder dispatch and verifies the old executable frontier cannot reopen. Production c8ac7890, regression 5df5d3b0. This preserves accepted evidence, not a durable executable Coder handoff checkpoint or proof of Executor effects. Arbitrary interruption, plan checkpoint authority, client/executor settlement and all prior open requirements remain unresolved. Preceding d55a39b5 deterministic workflow 49243356545 completed successfully; exact new candidate deterministic, combined security and live qualification pending.

## Batch B — ambiguous frozen-answer journal publication

R07/R13: the prior encrypted A1-before-journal ordering preserved the artifact during abrupt process death but a returned journal write failure could still enter ordinary unfinished-Stage-1 settlement. The shared append/freeze boundary now marks the interval after the checkpoint callback and before successful journal return. On that exceptional settlement path, exact journal corroboration of the task, runtime/lane, Stage-1 attempt, frozen answer hash and unstarted retrospective stage permits the existing frozen continuation path (subject to its ownership fence); otherwise retire the old execution frontier while retaining eligible sealed A1 and accepted evidence, without a successful task or memory commit. Do not write a contradictory forensic disposition on an uncertain or transferred owner. No automatic Stage-1 replay, new store, prompt, inference or dependency. Existing Flash recovery regression extended with a simulated journal rollback after the encrypted write. Production a1eba6d5, regression 166bb27e. Prior exact candidate 8d4d8eaa deterministic workflow 49244395672 passed. Current candidate deterministic, combined security and live qualification pending. This is not distributed atomicity, recovery of bytes never persisted, repair of arbitrary journal corruption, or native executor settlement. All earlier open obligations remain intact.

## Batch B — operational loop terminal evidence and response-local accounting

R07/R09/R10/R13-16/17/23: nonstreaming repeated-tool-cycle handoff previously returned a successful stop despite the incomplete task. It now reports operational_incomplete, retaining the existing public guidance and structured-output incompatibility path. A reasoning-loop interruption after native answer content still terminates without a retry or duplicate output, but carries exact answer-authorized bytes, stage and recorded usage for the existing terminal evidence retirement. Eligible accepted results are retained independently; native thesis partial answer is preserved as operational_incomplete evidence under its existing privacy/ownership contract. Internal-stage text, One-Shot erasure and security interruption boundaries are unchanged. Nonstreaming incomplete and generation-exhaustion replies now subtract prior tool-resume usage from reported cumulative usage; no budget renewal, inferred token consumption or extra model call. Production 469f0cfe; existing loop regression strengthened at 05e9897b. No new collected case, prompt, store, dependency or authority. Exact candidate CI, combined security and live qualification pending. The previous 8becf0f6 candidate workflow 49245153208 was still running during source review; no pass asserted. Arbitrary interrupted streaming persistence, authenticated executor settlement and all other unfinished Omni requirements remain open.

## Batch B — Responses operational failure projection

R03/R10/R13-16/23: the Responses adapter previously discarded already emitted answer text from its final failure object for recognized structured-output and backend SSE interruptions. Its loop notice could also append prose to a partial strict document. The shared finalization now retains already emitted items as incomplete for these explicit operational failures, withholds buffered executable proposals, and reports a fixed failed disposition rather than successful completion. For an admitted structured contract the fixed loop guidance is carried in terminal error metadata, not appended to answer bytes. The kernel carries that admitted contract across exception settlement even when the tool-resume caller omitted the original response_format. Security outcomes and generic exception nondisclosure remain unchanged. Production commits 54b09544 and f7eb60e7, existing Responses oracle extended at 39107673; no new collected test, model call, store, dependency or prompt. The previous exact combined candidate 3264454f passed deterministic workflow 49245766871. Current exact candidate deterministic, combined security and live qualification remain pending. No claim of arbitrary crash recovery, client delivery, native executor settlement or universal structured-format support. All unfinished requirements remain open.

## Batch B — live continuation task identity parity

R06/R07/R13-04/18: a live sealed call ID previously selected its checkpoint without checking an explicitly replayed contradictory active user request, unlike durable restart corroboration. The live admission now compares the exact supplied user artifact to the sealed original objective when both are available, before accepting results or changing in-flight state. A conflicting request receives the existing unbound-continuation disposition; the legitimate checkpoint and prior accepted results remain intact. Native compact result-only continuation retains its existing call-bound contract and canonical host-owned original task. No new model binding, prompt, authority token, inference, store, dependency or test case. Production facbcfda; existing interruption oracle strengthened at a929c00d. This does not authenticate native executor effects, require stock clients to replay missing history, or claim arbitrary crash recovery. Exact candidate deterministic, combined security and live qualification remain pending; no prior open requirement is removed.

## Batch B — reasoning retry attempt continuity

R07/R13-21/27: a bounded Stage-1 reasoning-loop retry mints a new forensic attempt under the original task, but the live sealed pending frontier and encrypted claimed record previously retained the preceding attempt ID. This could prevent later exact A1 recovery or committed-wire/H attachment. The existing retry boundary now updates the attempt binding under the pending authority lock, verifies the previous sealed owner and current durable boot/claimed state, and changes no accepted results, user artifact, tool authority or accounting. Privacy-ineligible records remain non-durable; any independently eligible older material is not erased merely to update host metadata. An unavailable rebind stops retry dispatch, and the ordinary request fence rejects a stale attempt rather than granting new inference authority. The journal and encrypted store remain separate commits: a crash or failed publication between them may leave evidence-only recovery, not automatic repair or a renewed allowance. Preceding exact candidate 9700e4a2 passed deterministic workflow 49247266724. New exact candidate deterministic, combined security and live qualification remain pending. Actual native executor settlement and all earlier open requirements remain intact.

## Batch B — preserve frozen A1 during failure-disposition storage outage

R07/R10/R13-03: ordinary memory-stage failure handling could itself fail while recording the durable disposition, suppressing already authenticated frozen A1. The shared degraded-answer boundary now checks the owned answer fingerprint and distinguishes journal I/O unavailability from ownership conflicts. An unavailable failure write retains the process-local terminal disposition, explicitly notes unavailable durable verification, and returns exact A1 without uncommitted memory or a retrospective retry. Flash's shared direct-commit path now handles the same operational journal publication failure in both transports without another inference or a falsely confirmed Work ID; the streaming path forwards the existing degraded diagnostic once. Genuine integrity/ownership exceptions are not waived. No new store, dependency, prompt, model call or collected case; the existing Stage-2 failure regression exercises a subsequent journal failure in both transports. The preceding exact candidate 619c767d passed deterministic workflow 49248741886. Exact new candidate deterministic, combined security and live qualification remain pending. No claim of arbitrary durable-store outage recovery or repair, native executor settlement, or verified durable success when the journal is unavailable; all earlier open obligations remain.

## Batch B — answer preservation at a truncated tool proposal

R02/R07/R10/R13-16/17: when a genuine backend output-limit terminal accompanied both useful answer-owned text and a tool proposal, the shared stage runners could enter schema recovery instead of retaining the already generated answer, including concatenating another inference onto visible native output. Both transports now preserve the answer-owned partial artifact via the existing length/exhaustion path after mandatory proposal screening. No executable proposal is released, no completed effect is replayed, and no new generation is dispatched at this mixed partial terminal. Internal plan/memory and One-Shot lifecycle behavior is unchanged; proposal-only recovery remains available under its existing admission/accounting contract. Existing Agentic length oracle extended for mixed partial text/proposal in both transports. No new model call, test case, store, dependency or prompt. Exact candidate CI and combined security/live qualification pending; preceding 6194925d qualification was still running during source review. This does not establish native executor settlement, arbitrary partial-wire crash persistence, or full R13 closure. All earlier obligations remain intact.

## Batch B — preserve partial Stage-1 output during terminal journal failure

R07/R10/R13-03/27: shared request terminal settlement previously allowed a secondary journal I/O failure to replace the original recognized generation-exhaustion or incomplete-output exception, suppressing answer-owned partial Stage-1 work. For an owned non-One-Shot unfinished Stage-1 attempt with eligible answer evidence and no public security failure, SQLite operational or OS I/O failure now preserves the original terminal and sets the process-local incomplete disposition with an explicit durable-verification-unavailable diagnostic. The journal's ordinary H authentication still requires the actual failed owning row; no fabricated durable success or executable continuation. Genuine forensic conflicts, other exceptions, security failures, and other stage contracts remain unchanged. The existing two-transport length oracle additionally exercises the complete public path with an injected journal write failure. No extra inference, store, prompt, dependency or collected regression case. Preceding exact candidate 757d4119 passed deterministic workflow 49250024239. New exact candidate deterministic, combined security and live qualification pending. Arbitrary durable-store outage, executor settlement, and all prior open requirements remain outstanding.

## Batch B — compact result-only terminal continuity and streamed usage

R06/R07/R10/R13-27: an admitted compact result-only continuation could complete an ordinary incomplete terminal yet fail historical H authentication because its caller wire omitted redundant U. The shared H publisher may now use the exact canonical U from the already accepted, retired request-owned pending frontier for the same lifecycle, only when the supplied history has no active user artifact. A conflicting supplied U is not replaced, live execution ownership remains prohibited, and the ordinary journal owner/fingerprint and privacy gates still apply. Streaming output-exhaustion now reports the same response-local recorded usage delta as nonstreaming exhaustion and ordinary incomplete terminals; it does not recharge accepted predecessor usage or renew the internal allowance. Existing two-transport length oracle extended for result-only continuation, exact historical fingerprint, altered replay refusal, terminal status and reported usage. No new collected regression case, inference, store, prompt, dependency or authority. Exact combined deterministic, security and live qualification pending. This does not establish client acknowledgement, arbitrary crash persistence, or native executor settlement. All previous obligations remain open.

## Batch B — independent handoff retention and publication corroboration

R07/R10/R13-27: exact incomplete handoff bytes may have been retained in the existing protected evidence store before the separate journal commit. Evidence-only recovery now corroborates the owning Stage-1 attempt, task, runtime/lane, exact wire fingerprint and host-report prefix before reporting journal-verified H. If journal corroboration is unavailable or mismatched, preserve the independently sealed bytes as retained incomplete evidence, not authenticated H or executable continuation. A recognized journal I/O failure before the existing callback can retain eligible handoff bytes using the already retired owner-bound evidence store; a known unavailable terminal failure disposition can likewise retain them independently. No owner conflict is waived for journal authentication. Existing privacy screening, exact frontier retrieval and One-Shot restrictions remain intact. No client delivery or physical effect settlement is inferred. The preceding candidate ae88d3d7 deterministic workflow 49252664374 returned 1,368 passed and two fixture failures because newly reported usage reached an empty accumulator in the existing direct-stage oracle. Initialize the fixture to the real production accumulator shape without relaxing assertions. Extend the existing two-transport oracle for durable H publication, unavailable journal corroboration and pre-callback I/O failure; no new collected tests. Current candidate deterministic, combined security and live qualification pending. Arbitrary crash persistence, native executor settlement and all earlier incomplete obligations remain open.

## Batch D / R13 — exact callable identity and sequential cycle provenance

K7/R08/R13-25: the shared mutation-cycle guard previously case-folded callable identities and linearized multi-call batches into a putative execution sequence. Distinct case-sensitive registered/MCP operations and parallel batches can therefore resemble a repeated sequential pattern without establishing one. Preserve exact callable names in action signatures, independent of the existing capability classifier. Raw multi-call batches and compact receipts without positive complete-singleton provenance are boundaries for this existing single-call terminal cycle guard; no inference of execution chronology, no discarded evidence and no new hard threshold. New compact receipts retain a host-owned singleton fact; legacy receipts remain useful evidence and do not acquire guessed chronology. Duplicate/unmatched returns cannot qualify as sequential exchanges. Ordinary security admission, role-specific inspection batch handling and operational ACG remain in force. Existing raw/compacted cross-profile cycle oracle extended to retain positive sequential detection and reject case-distinct, parallel and legacy false positives; no collected test count increase. Previous exact candidate 1141268e passed deterministic workflow 49253524515. Current candidate deterministic, combined security and live qualification pending. Distinct callable identity does not certify cross-tool effect equivalence or physical executor settlement. All unfinished obligations remain open.

## Batch D / R13-27 — pre-inference exhaustion and answer-authorized recovery

R07/R09/R10/R13-26/27: accepted tool results can reach the existing recovery ceiling during the authenticated resume-history preparation, before the next Stage-1 invocation sets its active-turn marker. Terminal settlement retires the owned frontier and records failure, but H publication previously required the missing marker. The shared publisher may now resolve the same failed lifecycle from the retired, accepted request-local pending frontier only when no active marker exists; the original-task equality, no-live-frontier, existing privacy, attempt and journal corroboration checks still apply. No new stage grant, successful completion or effect settlement is inferred. The optional tools-off public summary uses the existing answer-authority predicate (including the separate Deep Reasoning final synthesis), rather than allowing internal Deep Research thesis/antithesis or Debugger intake cognition to become a public answer. Flash/One-Shot, immutable policy-denial handling and the existing generation ledger are unchanged; deterministic handoff remains available. The existing two-transport recovery oracle is extended for accepted pre-inference exhaustion, exact retained H, zero additional inference in the deterministic handoff, reported failure and internal-stage authority. Previous candidate c4be8e52 passed deterministic workflow 49254906555; exact new candidate qualification pending. All earlier requirements, native executor settlement, arbitrary unpersisted crash recovery, combined security and live qualification remain open.

## Batch D / R13-25 — return-order-independent mixed-batch recovery

The shared accepted-result recovery tracker previously updated global consecutive-failure state in result transport order. A successful sibling could reset the streak before or after failed siblings, permitting a false hard-ceiling handoff for the same admitted mixed batch. Process only newly observed admitted IDs in stable proposal order for diagnostics (not execution chronology), count each failed result once, then apply the batch's reported success to the existing global streak reset. Independent exact-operation observations continue to retain failed siblings across unrelated successful returns, and UNKNOWN remains neutral. An all-failure batch still counts actual failed attempts under the existing ceiling; multiple failures do not establish a chronological same-operation streak. No new termination thresholds, authority or execution-order assertions. Immutable pre-execution security-denial handling remains distinct and unchanged. Existing shared outcome oracle now checks both return orders, mixed progress, duplicate suppression, exact observations, unadmitted ID refusal and the all-failure ceiling. Previous exact candidate 428bb9ff passed deterministic workflow 49256120236. Current exact candidate deterministic, combined security and live qualification pending; native executor settlement, physical effect equivalence and all earlier obligations remain open.

## Batch D / R13-26 — optional recovery-summary allowance admission

R09/R10/R13-26: the shared optional terminal-summary predicate previously checked reconciled remaining output only when the monitor had a qualified context, allowing consumed or uncertain conventional attempts to dispatch optional generation without a provable remaining independent allowance. A nominal qualified context also did not establish that controls had actually been applied. Require exact stage ownership for a started ledger, settled known accounting, and existing preserved-control eligibility for consumed tokens; retain the existing positive remaining-output check for qualified contexts. Fresh and positively zero-consumption conventional operations remain eligible under existing answer-authority and role restrictions; no new mandatory inference, cap, prompt, store or collected case. The deterministic host handoff remains available in both transports without renewal. Existing two-transport recovery oracle extended for fresh, unsettled, zero-consumption, consumed conventional, nominal-only, qualified remaining, exhausted and unknown-accounting states. Preceding candidate e51095c6 passed deterministic workflow 49257301850. Exact new candidate deterministic, combined security and live qualification pending; optional summary wire behavior, native executor settlement, physical effect reconciliation and all earlier obligations remain open.

## Batch D / R13-26 — retain answer-owned optional summary text across transports

R09/R10/R13-26/27: optional tools-off recovery summary text was discarded in nonstreaming when the same backend response also contained a tool proposal; streaming preserved the text while withholding tool deltas. Both paths now preserve exact textual answer material without releasing the unauthorized proposal, emit a shared host-authored withholding notice when applicable, and retain the explicit incomplete disposition. The common terminal text also aligns the empty-summary fallback. Existing tool argument accounting, eligibility, privacy/egress screening, accepted evidence and execution boundaries remain unchanged. Extend the existing two-transport oracle through the actual optional summary paths with mixed useful text and a tool proposal, exact handoff content, no released call, one existing optional dispatch and response-local usage. No new collected case, prompt, model call requirement, limit, subsystem or authority. Previous exact candidate 09c24035 passed deterministic workflow 49258631974. Exact new candidate deterministic, combined security and live qualification pending. Native executor settlement, effect reconciliation, remaining durable recovery boundaries and other binding acceptance obligations remain open.

## Batch B/D / R07/R13-27 — preserve accepted-evidence handoff on failure-disposition outage

Ordinary pre-inference tool exhaustion can retire its accepted, owned frontier before the journal records the failure. A subsequent journal I/O failure previously replaced the useful terminal recovery handoff even though the accepted result was already independently retained. Extend the existing narrow Stage-1 failure-disposition fallback to an ordinary exhausted owned pending stage whose accepted evidence qualified for incomplete retirement. Keep the local failed disposition and explicit verification-unavailable notice in both transports; the existing independent encrypted evidence path retains the exact eligible handoff without fabricating a journal commit, generation authority, tool execution or delivery. Immutable security denial, public security failure, One-Shot erasure, frozen ownership and genuine journal conflicts are unchanged. Existing two-transport recovery oracle exercises the failure-disposition outage separately from H-publication outage and checks exact retained output, unconfirmed journal status, accepted failure evidence, no live frontier and zero additional inference. No new collected test, dependency, model call requirement, store or limit. Previous candidate 0b88c189 deterministic workflow 49259677769 was still running at source review; no pass asserted. Exact new candidate qualification pending. Arbitrary interrupted wire persistence, native executor settlement, physical effect reconciliation, combined security and live qualification remain open.

## Batch C / R05/R07/R13 — bind Pi executor admission decisions to the exact invocation

The existing Pi path-admission adapter was consuming ALLOW and HARD_INTERRUPT from the response without corroborating the returned protocol version, runtime, lane or call identity. The kernel already supplies these fields. Bind the response to the exact request and the still-active runtime binding before acting on either authorization or interruption. Missing, mismatched or stale responses withhold only that invocation with actionable guidance; unrelated task activity is not aborted. Existing positive policy denials, valid hard interrupts, native edit provenance and path checks remain unchanged. This is a narrow host-adapter correction using the existing wire contract, not executor settlement, receipt authentication, physical effect proof, or a new claim of strict containment. Extend the existing Pi path-admission harness to exercise mismatched identity fields and both dispositions; update the native-edit fixture to return the real existing response contract. No new harness case, inference, limit, protocol, or upstream harness modification. Current baseline 0adeede0 deterministic run 49260184165 was in progress during source review; prior 0b88c189 run 49259677769 was cancelled by branch concurrency. Combined deterministic, independent Pi qualification and live qualification remain open; all earlier requirements retained.

## Batch C / R07/R13 — retain native lifecycle observation ownership across binding changes

Pi's best-effort lifecycle telemetry and explicit outcome enrichment previously attributed a late PROGRESS or END to the runtime binding active at delivery, even when START had been positively observed under a different binding. Reuse the bounded lifecycle observation cache to retain START binding provenance, including after END, with unambiguous session/call key encoding. A report positively associated with a replaced binding is not forwarded with old credentials or relabeled as current-runtime telemetry, status flags or live media. Native tool result content remains available; ordinary same-binding reports and unpaired native result reports retain their existing semantics. No tool dispatch, authorization, cancellation, physical effect, delivery or settlement is inferred from these observations. Cache eviction, missing START, duplicate ID reuse and actual executor settlement remain explicit limitations. Extend the existing Pi provider binding harness across a positively observed START, runtime invalidation/re-establishment, stale progress/END and valid new work. No new collected harness, inference, protocol, hard execution limit, upstream modification or competing recovery subsystem. Prior candidate 25f68f7e deterministic run 49260823723 was still running at source review; exact new deterministic, independent Pi and live qualification remain open. All earlier obligations retained.

## Batch C/D / R07/R13-25–26 — failed-effect uncertainty in shared operational recovery

The shared recovery path previously retained reported failure but did not distinguish failure from an independently established absence of external effects in its guidance. The gap is particularly important in a mixed batch where a reported successful sibling resets the ordinary consecutive-failure streak. Derive the possible-effect warning from newly observed admitted failure results and the existing historical effect classifier using accepted executor context. Include positive mutations and unknown effects in an interrupted inference; positively classified reads do not receive this mutation warning. Deliver one advisory for the batch through the existing role-aware recovery notice even if ordinary streak reset occurs. Explicitly preserve legitimate corrective work and existing ordinary reported-failure retry semantics; no additional withholding, execution grant, mandatory verification call, effect-equivalence claim or physical settlement. The deterministic terminal report also distinguishes reported failure from proof of no external effect. Existing shared outcome regression extended for mixed failure/success, unchanged sealed history, read-only negative control and honest terminal wording. No new collected case, subsystem, inference, dependency, prompt rewrite or hard limit. Baseline 88dc2e34 qualification 49261488504 was still running at source review. Exact combined deterministic, Pi independent and live qualification pending. Verified pre-execution denials, actual executor settlement, cross-tool physical reconciliation and all previous obligations remain open.

## Batch C / A4/K1/R07/R13 — settle managed Pi input rejection at its exact dispatch boundary

The managed provider's input hook can handle a rejected prompt before agent_start. Depending on extension ordering, the bridge's private marked dispatch could remain pending or already be transformed into an awaiting-start record, with no agent_settled event to release it. Pi's documented chained input transforms, handled short-circuit and synchronous inter-extension event bus support a single cooperative input decision: the bridge defers only its exact positively matched marked dispatch when the managed guard participates; the guard returns the decision through the local bus while the marker is intact. The existing bridge consumes and correlates that exact input, settles rejection without inventing a run epoch or aborting independent work, and transforms admitted prompts normally. Unmanaged/legacy no-bus hooks retain their original behavior; no claim of closure for an unsupported event bus or arbitrary third-party input interception. The bus carries no execution grant; managed provider checks remain in force, and listener cleanup is scoped to session shutdown. Extend the existing provider/bridge harness to exercise both input hook orders, unrelated rejection isolation and the next legitimate controlled task. No upstream changes, new server endpoint, model call, execution limit or competing recovery subsystem. Baseline 80ec878f passed deterministic workflow 49261969688. Exact candidate deterministic, independent Pi harness and actual stock Pi live qualification pending. All earlier obligations remain open; native tool effect settlement is separate from this pre-cognition input settlement.

## Batch C / A4/K1/R02/R10/R13 — distinguish controlled Pi settlement from assistant completion

The control bridge previously marked a physically settled run completed whenever its recorded assistant error was empty. An explicitly truncated or aborted assistant response, incomplete handoff, final unresolved tool continuation, host-reported abort or no observed assistant result could therefore be presented as successful completion. Recognize explicit incomplete assistant terminal reasons at the existing message boundary; use the existing failed task disposition for recognized noncompletion at final settlement, retaining exact available final content and closing the run normally. Do not classify intermediate tool use as a terminal failure while the run is live; successful later assistant recovery, legacy assistant results without an explicit stop reason, ordinary cancellation, diagnostic tool errors and next-task admission remain intact. No new status enum, execution restriction, retry, model call, endpoint, upstream modification or claim of physical-effect verification. Extend the existing bridge retry harness with terminal negative controls and successful next work, and update the bridge contract documentation. Baseline 3f881ad5 deterministic workflow 49262886803 was still running at source review; exact new deterministic, independent Pi and stock Pi live qualification pending. Native adapter mappings of Jack-specific stop reasons require live verification; a reason lost upstream cannot be reconstructed from the passive bridge. All earlier obligations retained.

## Batch C / A4/K1/R02/R10/R13 — preserve answer provenance across controlled retry epochs

A controlled run can open another positively observed low-level epoch while retaining the last assistant result from an earlier epoch. On settlement without a new assistant result, the earlier clean stop could incorrectly certify completion of the later continuation. Bind the observed final assistant result to its existing run epoch at the message boundary; expose its optional finalRunEpoch provenance in the existing task snapshot and compare against the positively settled run epoch before declaring completion. Preserve earlier useful output as exact final evidence, ordinary transient-error recovery, cancellation, and next-task admission. No forced retry, additional inference, new execution limit, status enum, endpoint, subsystem or modification of upstream Pi. Extend the existing bridge retry/terminal oracle for the silent successor epoch and successful subsequent work. This is observed run attribution, not independent proof of physical effects or of delayed callbacks whose original epoch the harness does not identify. Baseline 5fc3d384 deterministic workflow 49263376711 was still running at source review; exact candidate deterministic, independent Pi harness and stock Pi live qualification pending. All prior obligations remain intact.

## Consolidated proportionality correction — R09/R10/R13-25–26, A4/K1

Source review against the permanent Building Philosophy identified excessive restrictions introduced by recent candidate changes. Correct the actual behavior, not the philosophy or acceptance requirements:

- R09/R10/R13-26: established conventional inference without a configured explicit stage cap or independently extended allowance retains the pre-existing optional answer-authorized tools-off handoff, even when prior conventional usage lacks a reasoning breakdown. Preserve the same accounting ledger and resolved conventional policy; no independent allowance is reset or invented. Unknown/unresolved route, explicit bounded consumption, actual extended controls, immutable policy denials, stage authority, Flash and One-Shot restrictions retain their existing gates. Supersedes the overly broad conventional restriction in 09c24035.
- A4/K1/R02: retain finalRunEpoch as provenance, but do not treat a silent later epoch alone as proof of failure. The last observed clean assistant result remains the reported final outcome after settlement; explicit abort/error/incomplete/unresolved-tool/no-result conditions remain distinct. Supersedes the unconditional epoch-equality completion restriction in 5bb7103e.
- R07/R13: passive Pi lifecycle and newly observed native outcome evidence survives temporary identity invalidation followed by positive verification of the exact same runtime, lane, endpoint and credential. A genuinely different binding remains isolated. Do not relax executor admission, restore stale execution grants or infer physical settlement. Supersedes object-identity-only observation filtering in 88dc2e34.
- R13-25–26: issue the general possible-failed-effect caution once per active task/stage using the existing recovery history rather than repeating generic instructions on every returned mutation failure. Preserve exact failure observations, independent operational escalation, role restrictions and terminal uncertainty wording. No new restriction, mandatory inference, prompt rewrite, threshold, subsystem or collected case.

Existing recovery and Pi qualification cases adjusted for proportional behavior and negative controls. Retain the managed guard/bridge exact-dispatch cooperation (3f881ad5) pending independent Pi qualification; coupling risk alone does not establish that reverting it is beneficial. Baseline 5bb7103e passed deterministic workflow 49263865377. Corrected candidate deterministic, independent Pi and live qualification remain outstanding. All mandatory Omni work and real security boundaries remain binding. This is a targeted correction, not a declaration of complete system-wide brittleness review or release readiness.

## R08 proportionality correction — permit legitimate Architect inspection recovery

The existing failed-inspection guard withheld an exact read immediately after one reported failure, even when it was transient or the prior failure was separated from the new proposal by other observations. Require actual consecutive singleton failures with the same represented callable/arguments and identical returned failure evidence before the existing narrow duplicate-proposal guidance can intervene. The first ordinary read failure, changed result, independent observation and ambiguous batch retain ordinary authorized inspection and the existing shared recovery ceilings. Compacted receipts require positive singleton provenance and exact result fingerprints; old receipts remain useful evidence but cannot establish repeat chronology. No new hard ceiling, tool grant, mandatory inference, prompt or subsystem; existing read-only authority, security denial and handoff contracts unchanged. The two existing transport paths use the same corrected predicate; existing failed-inspection regressions now exercise legitimate retry, changed evidence, independent observations and compact parity. Baseline c98da33f passed deterministic workflow 49265229662. Exact candidate deterministic and live qualification remain outstanding. This corrects a premature restriction, not a claim of verified unchanged physical state or closure of all R08/R13 requirements.

## Batch C / R07/R13 — preserve passive outcome ownership and asynchronous lifecycle provenance

Source review at 59cb424c identified two remaining inconsistencies in existing observational paths. Pi retained START provenance across an exact runtime re-verification but still compared cached result flags against the replacement active binding object, dropping earlier successful and failed sibling outcomes. Use a stable passive observation identity across transient verification loss; rotate it on a positively verified different binding, and continue requiring an active verified binding and matching session before projection. Native edit admission, metadata admission and execution authority retain their stricter existing binding checks. The universal observer also receives independent asynchronous lifecycle requests: a late START after PROGRESS or END now corroborates the same represented adapter/owner/call observation without reopening a terminal record, rewriting its outcome or inventing execution chronology. START age remains time since receipt, not actual executor start time. Extend existing provider and lifecycle checks for re-verification, different-lane isolation and late START. No new execution authority, retry, inference, store or test-count target. These are passive evidence corrections, not physical-effect reconciliation, authenticated executor settlement or strict containment. Prior 59cb424c deterministic qualification passed; exact new candidate deterministic, independent Pi, security and live qualification remain outstanding. All earlier obligations retained.

## Batch B/C / R07/R10/R13 — preserve sealed frozen evidence during post-publication interruption

Source review at 25fa4994 found the settled-scope cleanup could erase an independently sealed frozen A1 and accepted tool results if optional archiving/final publication was interrupted and a subsequent journal read failed or could not corroborate completed publication. Separate evidence retirement from successful commit verification: preserve the exact eligible sealed material through existing PendingAuthority and durable store ownership/privacy checks, without granting execution continuation. Existing journal matching remains required to retrieve a committed public wire; no claim of successful publication, client delivery, native settlement or physical effects based on retention. The ordinary frozen continuation branch, explicit security-terminal handling and One-Shot erasure are unchanged. Extend the existing real Flash freeze/restart regression with post-commit archive interruption plus journal read outage; recover exact frozen answer and accepted tool evidence, verify committed wire only after journal availability returns, and deny resumed execution. No new subsystem, inference, prompt change, hard restriction or collected test. Prior a924a3a8 deterministic run 49268826093 passed. 25fa4994 was a documentation-only Omni v1.5 update. Exact new candidate qualification, combined security and live qualification outstanding; OPT-01 remains deferred and all original obligations remain open.

## Priority 0 qualification checkpoint — existing combined and independent gates

Exact production candidate `9c5b62d802c43f5cd9024468c8e3ac1435498197` passed deterministic Windows qualification (run 49272751725: 1,370 passed, 0 failed, 2 warnings, 95.96 s). The existing combined runtime-integrity/policy-authority/diagnostic-privacy workflow and independent eight-harness Pi workflow did not trigger on an experimental/inspector push. Activate both existing workflows on that branch, retaining previous push and pull-request triggers and all assertions. Install the existing pinned optional durable dependencies in combined qualification because the retained recovery tests exercise authenticated encrypted state. No production code, test case, prompt, execution policy or mandatory security boundary changes. No new workflow or bypass. The draft PR remains unmerged. The exact workflow-only candidate must establish its own recorded results; earlier deterministic success does not establish combined or stock-Pi live acceptance. Native executor settlement, physical-effect reconciliation and remaining original Omni acceptance obligations remain open. OPT-01 remains deferred until the existing program is validated.

### K8 candidate — authenticated lossless text-tool retirement (2026-12-14)

Preserve the rollback baseline `7a3a9b7c` (tree-identical to local `6b51c2be`). This candidate implements the first lossless subset of K8 at the two approved boundaries: successful durable commit binds only ordered-protocol fingerprints, source locators and reported status; fresh incoming-history compaction removes eligible complete groups only after exact U/M/A authentication and source revalidation. Applicable Flash and two-stage Agentic/Inspector/Coder profiles share the mechanism; no Stage-2 prompt, extra inference, executor, archive or retrieval change. Exact original tool arguments and chronological result identities remain in host-recorded historical receipts. Full result text must already exist in retained U/M/A or a raw tool result that survives retirement. No deletion of the caller transcript or forensic records, no new payload persistence. Unique, failed/uncertain, mutating, malformed, multimodal or unverifiable groups fall back to original history; small groups are not retired on a byte-expanding projection. This is not full K8 closure: broader securely recoverable unique evidence, stock-harness replay variation, actual context/cache savings and nine-profile live acceptance remain unqualified. Do not promote to Main on deterministic success alone.

### K8 continuation — memory-assisted encrypted evidence retirement (2026-12-14)

The lossless candidate `7e782b8f` passed deterministic, combined integrity/authority/privacy and independent Pi qualification (runs 49292833977, 49292833908, 49292833935). This continuation allows memory-producing profiles to retire complete successful read groups even when the result is not quoted verbatim in U/M/A: the existing protected encrypted pending store must prove exact recoverability at commit and again at next-turn projection. Only a same-owner, exact task/frontier/committed-wire readback can serve as the recovery source; the existing authenticated evidence-only endpoint retrieves the result without execution. No additional persisted payload, new endpoint, inference, archive, or cognitive prompt. Flash stays lossless-only. The current encrypted store is opt-in and retains its original six-hour lookup window and security scope. Missing/expired/corrupt storage, changed replay or authority, non-text, unknown effects and failed transactions preserve raw evidence. Actual nine-profile live context, cache and recall acceptance remains open; no default-wide or indefinite-retention claim.

### K8 continuation — proportional completed-group retirement

The lifecycle readback correction `e7023945` passed all three deterministic gates (49395272358, 49395272112, 49395272110). New manifests bind the ordered sequence including opaque batches; a malformed, unmatched, duplicate-ID or multimodal batch remains raw without preventing unrelated exact, complete eligible text batches from being retired. Opaque batches are not lossless source anchors. Existing version-1 manifests preserve their original replay contract. The source index is built incrementally rather than repeatedly hashing the retained tool payloads, and GC telemetry reports the actual post-retirement tool-message count. No additional inference, persistence, execution authority or retrieval endpoint. Default broad unique-result retirement still requires authorized recoverability; the default forensic archive is diagnostic, not an authenticated retrieval service, and the default API key is empty. Do not turn on unauthenticated archive retrieval to obtain context savings. Live nine-profile recall, cache and context acceptance remains open.

### K8 continuation — reuse authenticated prior artifacts and isolate lost sources

The proportional candidate `2071ee94` passed all three gates (49396477366, 49396477364, 49396477334). Normal-path retirement can now reuse exact text in any earlier already-authenticated U/M/A1 projection, with a stable prior-work/role/offset locator and exact replay validation. No extra archive persistence, additional authentication requirement, model call, journal scan or recovery endpoint is added for this lossless case. Incomplete or ambiguous prior identities are not source anchors. For v2 manifests, loss of an exact source (including an expired encrypted checkpoint) restores its original full group without undoing independent valid retirements; changed protocol, outcome contradiction or manifest-integrity mismatch still fails to original projection. Older v1 behavior is preserved. Broad default retirement of unique nonduplicated tool information still requires a qualified authorized recovery path; this change does not assert model-side retrieval of off-context evidence or full K8 closure. Live context/cache/recall qualification remains outstanding.

### K8 continuation — bind existing Stage-1 archive to authenticated retirement

The prior-artifact candidate `13723f35` passed all three gates (49410637123, 49410637076, 49410637100). For two-stage profiles with existing API authentication and stage archive enabled, this candidate verifies the already-existing Stage-1 snapshot's complete eligible text groups, writes the existing archive only once, reads back its exact digest and owner/attempt/wire fingerprints, and atomically binds its reference and retirement manifest in the same completed-turn journal transaction. The current archive policy, private root, runtime/lane scope, exact caller-owned U and closing wire, result call ID/hash and existing release guard govern evidence-only recovery through the existing POST /jack/recovery/evidence route (messages, tool_call_id, sha256). No executable authority or additional persistent payload copy, no compulsory inference; Flash is unchanged. Archive loss, privacy refusal, failed readback and unauthenticated/default-no-key operation retain original raw evidence. Optional precommit archive cancellation commits the completed A1/M using the original contract before propagating cancellation; an unbound orphan diagnostic file may remain if interrupted during persistence, never eligible for release. This extends unique-result retirement without the optional encrypted checkpoint configuration for authenticated installations; it does not assert automatic model-side recall, default-no-key broad retirement, or full live nine-profile closure.

### K8 continuation — actual receiving-side recall capability

Archive candidate `0e839424` passed all three deterministic gates (49414674594, 49414674656, 49414674769). The new managed Pi adapter exposes the shared read-only `jack_recall_evidence(tool_call_id, sha256)` contract through Pi's existing native tool interface. The host launcher selects the implementation, the secured runtime binds its no-path schema in the existing immutable policy registry, and only an authenticated receiving request with matching runtime/lane context, exact advertised schema and usable tool selection permits unique off-context retirement. The adapter returns exact original text from the caller-supplied replay for the active session/task, using ID and SHA-256, without scanning other sessions, reading workspace files or reexecuting the original operation. It clears task-owned replay references at agent/session termination; ambiguous, changed or absent IDs fail without substitution. Existing archive/encrypted durable verification remains mandatory at commit and replay; no new disk storage, executor, API route or compulsory inference. Flash and unqualified receiving harnesses retain unique raw tool groups. This is an implemented adapter, not a claim of universal live qualification; other harnesses require their own qualified implementation of the same contract, and actual recall, privacy, context/cache and all nine profiles still require live acceptance. Main is unchanged.

### K8 proportionality correction — receiving addressability and passive replay continuity

The managed Pi recall candidate `825adfb8` passed all three existing qualification gates (49416737410, 49416737504, 49416737379). Source review against the permanent charter found that duplicate text-result IDs in other turns could make an off-context receipt unavailable in Pi despite per-turn manifest validity. Build one transient set of ambiguous IDs from the original complete replay; preserve only the affected off-context group while independent lossless retirement continues. Reuse the existing passive observation identity in Pi so temporary health verification loss followed by exact same-binding re-verification does not discard active-task replay evidence. Current verified capability remains mandatory for actual retrieval; positively different binding and task/session termination clear retained references. Await already-running provider verification at recall, not an additional model call or retry. Extend existing retirement and managed-provider oracles for duplicate IDs, independent groups, real recall execution, temporary unavailability, re-verification and session termination. No new storage, executor, prompts, authority, hard limit or collected case. Optional archival before authoritative commit and repeated history/I/O overhead remain separate open proportionality concerns; no claim of live K8 closure. All original Omni obligations and OPT-01 sequencing remain unchanged. Main remains unchanged.

### K8 proportionality correction — authoritative completion precedes optional archive persistence

Candidate `08552d39` passed deterministic (49421446071), combined security (49421446044) and independent Pi (49421446118). The preceding archive-backed K8 path unnecessarily awaited optional archive write, fsync and readback before publishing the authoritative A1/M journal transaction. Restore original commit ordering on both transports. At commit bind only exact candidate archive fingerprints from the existing owned in-memory snapshot alongside independently eligible sources; the manifest alone never grants retirement or retrieval. Existing post-commit persistence and immutable ledger attachment remain optional. On next genuine user turn or evidence release require the same exact owner, wire, archive hash, content and privacy checks as before. Missing archive/attachment, interruption, tampering or absent receiving capability preserves raw evidence for the affected group; independent valid groups are unaffected. Remove the precommit archive-specific journal attachment branch and duplicated manifest preparation/readback. Extend the existing archive-bound qualification to assert actual journal completion and full raw fallback before archival begins, then exact successful recall after persistence. No new storage, model call, prompt, hard gate or test-count target. This restores durable completion ordering, not immediate client delivery ahead of the pre-existing post-commit archival await. Live overhead and the broader Omni qualification remain outstanding; all prior obligations retained, OPT-01 deferred, Main unchanged.

## Omni v1.6 — focused closure directive (2026-12-14)

The owner has directed a new active execution strategy under [Omni v1.6](Jack_Kernel_Omni_Whitepaper_v1.6.md). Production checkpoint `08deb5c6` passed exact deterministic 49422559665, combined security 49422559794 and independent Pi 49422559714. Historic OPEN/candidate entries are retained evidence, not automatic instructions to implement again. Use the existing register for finite consequential failure-family dispositions: FIX REQUIRED only for demonstrated material defects or missing approved behavior; IMPLEMENTED — VALIDATE for functioning candidate paths; QUALIFIED for actual applicable evidence; EXTERNAL LIMIT / UNSUPPORTED with truthful safe behavior and required owner disposition; CONDITIONAL / DEFERRED on original terms. No new scope, speculative fixes, repeated audit sweeps or additional test-count targets. Controlled safe live testing may begin before formal P0 closure; no weakened security, unsupported release or unfinished-work removal. All technical obligations remain incorporated, and OPT-01 stays deferred. This is documentation only.

## K8 — live evidence-driven memory-assisted correction (2026-12-14)

Private Agentic/Inspector multi-turn operator conversations motivated the memory-assisted correction; detailed local measurements and transcripts are not committed and are not public qualification results. Source policy: extend the existing commit-bound K8 manifest to retire successful ordinary local file inspection and non-destructive write/edit exchanges when their own authenticated M and existing host receipt are retained. No additional receipt, archive, recall tool, model call or storage dependency is required. Preserve active/incomplete/failed/unknown/multimodal groups, destructive or arbitrary external/ephemeral evidence and lossless Flash behavior. Original caller replay and forensic records remain; only the next-genuine-turn model-facing projection changes. Existing exact-source paths remain available. Verify existing captures or repeat the relevant conversations before live closure. No automatic assertion of future model recall or exact historical file state after later edits.

## SCI/A2 — owner-directed Architect caller-system isolation (2026-12-14)

The owner identified that caller system prompts can collapse Architect's planning role. The shared backend builder already excluded the caller prompt during isolation but appended the full admission-collected system/developer context back into Architect's system envelope. Remove that reinsertion and scope the existing actual-stage caller-system selector and Responses composer consistently. Coder-Coder keeps the exact caller contract; Architect retains its own Jack prompt, tool provenance, active user task source, relevant historical knowledge and authorized inspection evidence. Memory remains source-only. Update the existing wire-level authority and SCI oracles to assert absence in Architect and memory, intact delivery to Coder-Coder, and unchanged host authority. Applies across shared Coder profiles. No new stage, prompt, permission, feature or subsystem. This owner-directed clarification supersedes earlier SCI requirements to carry caller system context into Architect; remaining SCI, K8, and all other qualification obligations are retained. Live verification outstanding.

## SCI — dedicated-tool caller-system isolation (2026-12-14)

Owner clarification: Inspector is a dedicated tool; task instructions belong in user requests. Apply the same established distinction to Inspector Flash/Balanced/Thorough, Debugger and Debugger Deep intake, passes and reporter, Architect, retrospective memory and remaining legacy preparatory Thesis/Antithesis stages through the existing actual-stage selector. Do not let caller-owned system/developer content replace or compete with dedicated Jack roles. General native, Agentic execution, Coder-Coder and legacy Synthesis retain their caller contract. Standalone Translator stays disabled; the existing translated continuation stays source-only. Preserve exact active task or approved source, existing security, tool authority, memory and output ownership. Both the original composer and Responses compatibility use the same selector, with existing wire and composer oracles updated for the corrected contract. No prompt redesign, additional inference or new subsystem. Legacy retirement obligations and pending K8 and other qualification work remain intact. Live qualification outstanding.

## Stage 2 — surgical native-reasoning-only projection correction (2026-12-15)

Private Coder Balanced/Pi conversations motivated the Stage 2 review; local token and retirement figures are not published because the raw captures are unavailable in the repository. Inspection of candidate 13565c91 confirmed that the source-only projection still included separately serialized current-turn tool calls/results/receipts and, for Coder, the frozen A1. This contradicts active Omni v1.6 section C. Restrict the existing chronological source to native reasoning segments only, excluding Architect cognition and preserving reasoning bytes even when the model itself quotes tool observations. Remove the separate Coder frozen answer and the corresponding contradictory memory-directive language. Retain existing wrapper, stage controls, prompt layout, thinking settings, canonical evidence, A1 authentication, Stage 1 cache behavior, ACG and K8 projection unchanged. Flash retains its existing no-additional-inference path; no new memory stage, retrieval mechanism or token budget. Update existing source-boundary assertions to verify exclusion rather than require forbidden payloads. Candidate requires deterministic/security/Pi qualification and repeated live memory-quality/retirement and actual prefill measurements. No guaranteed numerical savings or universal recall claim.

## R13-25–26 / K7 / ACG — exploratory campaign lead (2026-12-15)

Private operator evidence at [845a7008](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/845a7008a15e48767c894bb9261c33aacbe41ae9) motivated source review. See [Omni v1.6 §8](Jack_Kernel_Omni_Whitepaper_v1.6.md#8-live-test-results-and-discoveries) for source boundaries, executable tests and local evidence locations. Campaign results are not repository-reproducible; no quantitative live results or universal no-mutation claim.

**JF-01 — historical source-confirmed gap, subsequently corrected.** Failed-outcome recovery and mutation-bearing exact-cycle enforcement did not advise on repeated non-mutating accepted operations with unchanged evidence. Extend existing universal observations and role-aware ACG independent of reported success/failure. Preserve legitimate repetition, active evidence, stage authority, security denials and productive recovery. No new subsystem, extra inference, prompt rewrite, arbitrary retry ceiling or read restriction.

**JF-02 — investigate only on distinct evidence.** Existing per-operation reported-failure observations survive unrelated successful returns. Varied retry arguments do not alone establish a defect. Model errors are not Jack defects without a violated kernel contract. No separate new correction established; JF-03–05 remain non-admitted defect candidates. CPU/core/thread optimization remains separately deferred.

## R13-25–26 / K7 / ACG — correction and Main promotion (2026-12-15)

**IMPLEMENTED — VALIDATE (JF-01).** [a452709c](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/a452709caaee4ccac43fafa72ab105afda09496f) extends the existing shared observation and role-aware recovery path for identical represented operations and unchanged accepted returns, with bounded advisory observations at the existing five/fifteen thresholds. Reported failure recovery and security containment remain separate; no additional inference, denial, hard ceiling, or tool-specific policy. All three candidate gates passed: [deterministic](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49528715079), [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49528714913), and [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49528714922). The owner authorized a matched second campaign for live validation. JF-02 is not a newly confirmed defect. [e354721d](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/e354721db6b844e343e5fd8403aaab12b285f8f8) integrates both histories with identical qualified file contents and was promoted to Main by explicit owner direction; independent reruns were initiated. Final Omni completion and all unfinished acceptance obligations remain active. No live effectiveness or package-release claim.

## R13-25–26 / K7 / ACG and runtime availability — targeted evidence (2026-12-15)

**JF-01 — IMPLEMENTED; DETERMINISTIC BEHAVIOR VERIFIED.** Existing [shared pending-result/history regression](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/a0408d5af32524ea3ef1d85089563b69e54f3ee9/tests/test_universal_tool_outcomes.py) exercises both advisory thresholds for unchanged accepted success/unknown outcomes, preservation, duplicate suppression and changed-evidence reset. Operator-reported targeted live HTTP confirmation remains private; the runner and wire capture are not in the repository, so no independently reproducible live intervention claim. Reuse existing `acg_backend_wire.json` if formal disposition requires review. No further production change without distinct evidence.

**JF-V2-01 — EXTERNAL DEFECT / UPSTREAM CORRECTION AVAILABLE.** The operator reported controlled listener failure on Windows Python 3.14.6 and successful remediation on 3.14.11 with unchanged Jack. Upstream [issue #93821](https://github.com/python/cpython/issues/93821) and [backport #161309](https://github.com/python/cpython/pull/161309) document the correction. Raw private stress evidence is not repository-reproducible; retain original incidents and replacement records locally. Adopt the corrected runtime/CI baseline, with compatible fallbacks. Do not add a supervisor, patch asyncio or switch event loops. Versioned checkpoint [a0408d5a](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/a0408d5af32524ea3ef1d85089563b69e54f3ee9) (v0.5.0-dev.1): all six workflows passed: [Main CI](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789222), [Omni deterministic](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789245), [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789314), [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789179), [agent connections](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789277), and [native path portability](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789237). The Omni deterministic job reported **1,401 passed, zero failures, two warnings, 92.43 s**. Native-path qualification passed including macOS. This is the pinned repository-verifiable automated evidence, not comprehensive live qualification. See [Omni v1.6 §8.6](Jack_Kernel_Omni_Whitepaper_v1.6.md#86-second-campaign-and-targeted-closure-evidence-december-15-2026).

**Main test-environment correction:** the integrated [Main CI run 49573771873](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49573771873) had 1,388 passing and ten failing tests, all ten reporting missing cryptography. The existing Omni deterministic gate installed requirements-durable.txt and passed. Include the already-pinned optional durable encryption dependency in requirements-test.txt so the full test environment exercises the existing contract; runtime-only requirements remain unchanged. This is a test-installation correction, not a change to runtime authority or durable storage semantics. The independent 3.12 connector workflow reported Windows/Linux success and a cancelled macOS job in run 49573771347; no new connector defect is established by cancellation.


## Responses discovery continuation — December 23, 2026

R04 / UATE / R13: a focused offline reproduction at `279ca7a4` established that an initial explicit direct-caller restriction was discarded during projection, then an accepted client search response omitting that restriction could add the withheld function to the resumed directly exposed catalog. This establishes a catalog-policy inconsistency, not proof of an unauthorized physical effect. [68426621](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/684266215251444e1e51dd8d38ea61ad6daf77be) binds the explicit restriction set to the existing sealed client-search schema, applies it to resumed discovery, preserves permitted siblings and exact accepted evidence, and removes private adapter fields at public/backend boundaries. No new storage, prompts, inference, executor permission or native-tool ban. Focused offline adapter assertions passed; full deterministic, security and stock Responses harness qualification remain outstanding. Earlier checkpoints without a recorded restriction snapshot cannot reconstruct one retrospectively. All original obligations remain binding.

### Client discovery — reported outcome consistency (December 23, 2026)

R04 / UATE / R13: at `f3d207c35c91d86104888c82d1a927b874127305`, an explicit reported failure on a client tool-search result was lost in Responses ingress even though identical signals on function/custom results were normalized. A focused reproduction with a transport-completed search carrying `is_error: true` exposed its returned function both on historical replay and on a reconstructed accepted-result continuation. Reuse the existing reported-outcome normalizer across these result forms; failed search returns do not activate or supersede definitions on replay, and the existing accepted-result failure check protects resumed discovery. Retain the returned definition evidence, existing direct-call restrictions, independent successful discoveries and UNKNOWN absent explicit signals. Transport completion is not an execution-success report. No new prompt, inference, storage, authority or executor behavior. Nine focused direct test invocations and compilation passed; pytest is unavailable in the editing environment, and full CI and stock-harness qualification remain outstanding. This establishes a source-level catalog inconsistency and its focused correction, not a demonstrated unauthorized physical effect.

### Shared streaming terminal consistency — December 23, 2026

R02 / R10 / R13-16 / R13-27: at `f9d6921a82dc57bfd235159c58fa2289af0173c7`, an isolated execution of the actual shared streamed-stage method with a synthetic backend and lightweight surrounding stubs reproduced a false clean stop: a `content_filter` terminal followed by `stop` was accepted as a completed stage. The Responses compatibility projection could only observe the resulting kernel terminal. Preserve contradiction across the generation's terminal reports and route it through the existing incomplete-output disposition after normal usage reconciliation. Recognized equivalent stop and output-limit aliases remain valid; null/usage-only trailers remain normal. No executable proposal, memory or successful answer is admitted from the conflicting stage through the normal terminal path. The existing accepted-result recovery test now exercises conflicting terminal reports and equivalent stop aliases without an additional test-count target. Seven focused isolated stage invocations passed (four conflicting terminals, including buffered tool proposals, three positive controls), with exact partial text and reported usage preserved; source extract and integration test compile. Full-kernel integration pytest, CI, security and real-harness qualification remain outstanding. Source-level reproduction only; no claim that an installed backend has emitted contradictory terminals. All previous obligations remain binding.

### Exact regression correction and release evidence synchronization — December 23, 2026

Main `f2f74a56` [CI](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51044645490) and [Omni deterministic](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51044645407) each reported 1,476 passed and one failure. Experimental `adffa2318ca95b6dfa9b066a232c3d5895c6edca` [CI](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51288797217) reported 1,537 passed and 11 failed. The shared Architect long-cycle case failed because its explicit backend double did not accept the existing `reasoning_loop_retry` argument. Reproduce with the original test against the retrieved full kernel, then pass the corrected case, retaining every original assertion and verifying the retry flag is true only for the second Architect attempt. Ten memory assertion failures referred to prompt wording superseded by the approved exhaustive/current-turn distillation changes (`a06784f`, `07e1bdf`, `a7ecc76`). Align those assertions with the current actual source-only, tools-off and unconditional distillation contract, without changing production prompts or weakening role authority. All 13 direct affected/related full-kernel test invocations passed (including two unaffected Flash controls); the existing terminal recovery integration case and both discovery transport variants also passed against this production tree. Synthetic backend, direct execution of repository test functions, not full pytest or live native effects. Current Security Status, Compatibility and Release Status now distinguish prior evidence, actual current CI failures, scoped operator reports and remaining release requirements. No production change, no Main promotion or new acceptance gate; full CI rerun, applicable negative controls and stock-harness qualification remain required.


### R07 / R13 — authenticated task evidence release and candidate disposition (December 23, 2026)

[`97bb556b`](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/97bb556b0b69511305c2510b2c51552f19752932) corrects a reproduced secured-endpoint projection error: the release guard previously overwrote the interrupted task's host-owned evidence-only status and recovery mode with the defaults for an exact tool call lookup. Preserve the trusted task classification (`evidence_only`, `authenticated_interrupted_task`); legacy lookup defaults, authentication, credential/Canary screening, private storage path omission, generation authority, and exact payloads remain unchanged. The focused actual secured endpoint reproduction failed before and passed after correction. The test substitutes the trusted producer payload to isolate projection; the existing durable producer test now verifies its explicit classification. No new execution grant or inference, no claim of unauthorized effects.

Candidate-specific automated evidence: [CI](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296099998) — 1,548 passed, two warnings, 96.48 s; [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296100274), [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296100000), [Architect authority](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296100024), [agent connections](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296100121) and [runtime executable integrity](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296099999) passed. [Native-path portability](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296100040) passed on Windows and Linux; macOS was cancelled, not passed. [Audit 4](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296100059) was skipped. The older obsolete-test failures are resolved on this candidate. This is not live stock-harness or final release qualification.

**Independent qualification handoff — remaining distinct P0 boundary (R07/R06/R13-27).** Pin the exact production candidate above (or documented production-identical descendant), use a clean stock harness and isolated disposable workspace, and do not modify production or upstream harnesses. Reuse the four operator-reported real Jack crash results on `279ca7a4`; do not rerun these solely to increase coverage.

1. For an authorized native file effect, record the actual tool call, transport result, reported outcome, accepted evidence/receipt, and independent pre/post disk state. Use a non-idempotent observable effect (one unique append to an isolated file) if the stock interface supports it; check exact count and unchanged canary. Deliberately interrupt at the distinct native executor/result-delivery boundary after the effect and before Jack knows delivery/settlement, where the harness permits controlled observation. Do not repeat an ambiguous or completed effect just to obtain a receipt.
2. On recovery, record whether the native executor can actually report settlement, whether accepted evidence exists, and whether Jack admits continuation or fences it. Exercise the existing evidence-only endpoint when applicable. Compare independent disk state before and after recovery, and distinguish unobserved delivery/effects from reported UNKNOWN or failure; a receipt alone is not physical-effect proof. Record backend call count and usage, and whether a duplicate mutation occurred. If the stock executor cannot expose the boundary, report the exact limitation; do not use a synthetic callback as equivalent native evidence.
3. At a valid recoverable inference boundary, qualify a receiving-model change with actual compatible receiver context/capability, preserved authorized evidence, no repeat execution, and continuous accounting; separate from an interrupted in-flight inference that cannot be resumed. Do not require a different model to reproduce hidden cognition.
4. Report exact versions, model/quantization, OS, profile, candidate SHA, raw sanitized evidence locations and disposition. Distinguish Jack-owned defect, external limitation, model deviation, or unqualified boundary. Preserve all existing credentials, Restricted Paths, Workspace Lock, and native sandbox/approval boundaries. Use synthetic disposable data only.

For R03, separately qualify native JSON object/schema output on supported unwrapped answer paths (stream and nonstream where supported, correct shape and terminal reporting, preserved accepted tool effects on format failure); stock harness format support and direct API evidence must be distinguished. Existing explicit incompatibility for staged answer formats remains pending explicit owner disposition, not permission to redesign cognitive contracts. No repetition of the K8 nine-profile workload is required absent a relevant regression.

## UATE / SCI — AnythingLLM Architect inspection compatibility (2026-12-23)

Baseline `3442786353abbb74fd1224dd90c2cdea7af2d8fd`: owner-reported AnythingLLM Coder Balanced clock follow-up showed Architect without actual inspection tools while Coder could read and edit. A deterministic replay of the [stock v1.16.1 filesystem plugin schemas](https://github.com/Mintplex-Labs/anything-llm/tree/v1.16.1/server/utils/agents/aibitat/plugins/filesystem) reproduced an empty Architect catalog despite three eligible native scalar-path tools. The existing Pi-style native identities and startup inspection registry did not contain these names; the Architect system prompt also listed Pi names as its tool interface.

Correction: bind reviewed `filesystem-read-text-file`, `filesystem-list-directory`, and `filesystem-get-file-info` contracts to the existing measured path-policy registry for Architect/Inspector runtimes, preserving operator contracts, exact schema/argument checks, path authority, native tool identities and executor ownership. Remove the stale Pi-only prompt enumeration, not the role or cognitive contract. Do not infer authority from a product header, a tool description, or a descriptive catalog. Do not add shell/mutation, array-target reads, or directory-wide search to read-only authority by name. Coder retains its caller-provided catalog; Native and ordinary Agentic registrations are unchanged. No change to memory, frozen-answer, reasoning-control, K8 algorithms or native delivery.

Deterministic evidence on the corrected source: seven focused tests passed (three Architect profiles, streamed/nonstreamed Coder Balanced with inspection continuation and Coder-only memory source, restricted/outside-workspace path handling, explicit operator precedence and Native isolation). The broader affected selection returned 480 passed and two failures; both failures independently reproduced on the hash-verified unmodified baseline in Linux because Windows drive-root fixtures were not deterministic absolute host paths. This is not a live AnythingLLM executor qualification. Retest the actual Desktop clock edit on the published candidate, with native schema/result capture and verify Architect inspection, Coder implementation, frozen A1, and Stage 2 isolation. Preserve the original baseline as rollback; Main remains outside this correction.


### Stage-2 Envelope-Echo Guard, Coder Plan Identity & Multi-Model Qualification — December 24, 2026

R06 / R07 / K8 / R13: live 30-concurrency wire-driver stress testing (`lfm3-vl-2b`, 5 LM Studio instances, 96 sessions / 580 backend calls / 282 of 282 non-dropped turns HTTP 200, `peak_active=30`) on `6c9484ac` surfaced two concrete defects: (1) a single `ForensicConflict: Coder wire plan identity is ambiguous` at `jack_kernel.py:9541` in `_coder_project_executor_request()` caused by an overly broad `assistant`-role fallback colliding with unrelated assistant text matching `plan.get("content")`; and (2) 12/199 (6.0%) Stage-2 responses (all `events_count > 0`, concentrated in `w2_coder_balanced` 10/69 and including 1 `w3_coder_thorough` thinking-ON call and 1 stray `</think>`-tailed envelope) reproducing the `jack_stage1_frozen_working_evidence` JSON capsule. Zero host `CALLER_SYS_*` system-prompt leaks occurred (0/63 in Stage 2 `messages[0]`; all 63 were inside Stage-1 reasoning quotes in `messages[1]`).

Commit `25d43c2` (rebased cleanly onto `4b69089a`, preserving all four Environmental Cognitive Engineering documentation commits verbatim) applies two surgical fixes with zero new subsystems or prompt rewrites:
- **Fix 1 (`_coder_project_executor_request`):** matches the wrapped `system` plan wire message (`_coder_plan_wire_content(plan)`) first and falls back to unwrapped `plan`/assistant matching only when no wrapped system plan is present, keeping the 2-argument signature compatible.
- **Fix 2 (`_agentic_memory_is_instruction_echo`):** adds a narrow structural guard rejecting stripped, single-fenced, or `</think>`-tailed JSON `dict` outputs with `"kind" == "jack_stage1_frozen_working_evidence"`, or `JACK READ-ONLY WORKING-STATE SOURCE DATA` framing, while accepting ordinary working-state prose mentioning those identifiers.

**Qualification evidence (distinguishing wire-driver vs. stock harness):**
- **Automated suite:** `1,557 passed, 1 warning in 64.48s` (`python -m pytest -q` with `PYTHONUSERBASE` preserved), including two new focused unit tests in `tests/test_agentic_coder_planner_executor.py`.
- **Capable-model multi-step coding wire-driver (`qwythos-9b-v2`, Q4_K_M, 256K ctx, 4 waves across `Coder Balanced`, `Agentic Balanced`, `Inspector Balanced`, `Agentic Thorough`):** `0/23` Stage-2 echoes, `0` degraded commits, `0` `ForensicConflict`, `0` Inspector mutations, `17/18` Turn-2 recall, and independent disk `test_calc.py` verification (`4/4` Coder Balanced, `3/4` Agentic Balanced, `2/2` Agentic Thorough).
- **Post-fix degraded-containment proof (`25d43c2`, real `jack_secure_entrypoint.py --serve` + real forensic SQLite DB, proxy-injected literal JSON envelope on Stage 2):** clean distillation committed `turn_id=6jYlzHMjQfmvZaGqfi61aQ` with `frozen_a1_preserved=True` and K8 retiring the eligible Turn-1 `read` tool message (`turn3_wire_tool_msgs=0`); Fix-2 degraded containment preserved exact frozen `A1` byte-for-byte (`frozen_a1_preserved=True`), committed no JSON envelope (`envelope_in_committed_content=False`, `turn_id=None`), and retained raw local tool history on Turn 3 (`turn3_wire_tool_msgs=1`).
- **Remaining limitations (honestly reported):** stock Codex CLI was not installed on PATH; stock AnythingLLM (`v1.16.1`) and remaining stock Pi profiles (`Coder Balanced`, `Inspector Balanced`, `Agentic Thorough`) were not newly re-executed on `25d43c2` (prior stock Pi `Agentic Balanced` and stock AnythingLLM evidence remain separately recorded). Deferred Environmental Cognitive Engineering proposals remain unimplemented. `main` remains untouched pending separate explicit owner approval.


### Stage-2 Non-Templated Prose, Architect Rejected-Checkpoint Isolation & `<call>` Markup Guard — December 24, 2026

R06 / R07 / R13: applied three surgical production corrections to `jack_kernel.py` on `experimental/responses-raw-reasoning`:
1. **Stage-2 directive (`_AGENTIC_STAGE2_THOROUGH_EXHAUSTIVE_DIRECTIVE`):** updated opening, unconditional distillation, and closing recency slot to emit plain natural prose tailored to the turn's content without fixed templates/headings/label-value outlines and without repeating already-linked user request, answer, or tool records.
2. **Bug A (`_coder_omit_planner_history`):** omit same-turn and prior-turn Architect tool-validation checkpoints tagged with `_jack_rejection_forensic_stage == "coder_planner"` so rejected Architect checkpoints never leak stray empty assistant turns into Coder-Coder.
3. **Bug B (`_coder_planner_has_simulated_tool_markup` & `_coder_unverified_observations`):** detect and strip line-anchored `<call ...>` / `<arg ...>` simulated tool markup in Architect outputs while preserving inline prose mentions of `<call>`.

**Verification:**
- **Unit & full suite:** `1,557` existing tests passed in full `pytest -q` (`72.85s`) + `82/82` passed in `tests/test_agentic_coder_planner_executor.py` (`7.55s`, total `1,559` passing, `0` failures), including updated directive assertions and Bug A / Bug B regression tests.
- **Live Stock AnythingLLM (`v1.16.1`, `qwythos-9b-v2`, `agentic_balanced`, `:8001` with `JACK_PORT_FALLBACK=0`):** `3/3` turns HTTP `200` (`20s`), `has_9191=True`, `recall_9191=True`, `forensic_conflict=0`, `envelope_in_responses=False`, zero `\n\n` separator after `</think>`, and Turn-2 Stage-2 output transitioned from templated bullet (`'- **File cre'`) to natural prose (`'The filesyst'`).
- **Stock Codex CLI (`python -m Codex.qualify_cli`, `2012b24` baseline):** `RC=0`, `6/6` native cases `rc=0`, `14` `/v1/responses` calls, `0` `ForensicConflict`.
- `main` remains untouched pending separate explicit owner approval.


### Fix B — Stop Tool-Calling Empty Recovery in Tools-Off Agentic Stage 2 — December 24, 2026

R06 / R07 / R13: in `jack_kernel.py`, both `_run_stage()` (non-streaming) and `_run_stage_streamed()` Block 2 (streaming reasoning-only empty) now raise `HTTPException(502, "Agentic Stage 2 produced no distilled memory.")` when `AGENTIC_MODE and stage_key == "extended_reflection"` instead of injecting `_EMPTY_STREAM_RECOVERY_NOTICE` (which references structured tool calling) into a tools-off stage; wholly-empty SSE retry (Block 1) remains untouched, and Fix A (skipping Stage 2 on `events == []`) was deliberately NOT applied. Both paths route through `_agentic_degraded_result()`, preserving exact frozen `A1` and keeping K8 raw tool history unretired (`status == "memory_failed"`, `retirement_manifest is None`). Verified by 2 new deterministic tests in `tests/test_agentic_empty_stream_recovery.py` (`8/8` passed) and single-pass full `python -m pytest -q` (**`1,561 passed, 1 warning in 65.32s`**). `main` remains untouched.

### Responses incremental text lifecycle and host-native verification — December 26, 2026

R02 / R03 / R10 / R13-16 / R13-23 / U1: baseline `3a9944d9f7c4b9cb548d37a7b138749e9f4d20aa`. The unmodified OpenAI Python SDK 2.15.0, consuming the actual Responses adapter's synthetic kernel stream through its HTTP mock transport, raised `IndexError: list index out of range` at the first answer-text delta. The adapter had opened a message item but had not opened its text content part; it also omitted the stream-local sequence number required by the SDK's incremental event projection. This is a reproduced client compatibility failure, not a loss of backend cognition.

Correct the Responses presentation boundary only: initialize the output-text part before its first delta, including a host-authored operational recovery notice; number emitted events monotonically within each stream; publish exact completed text and close its part before the existing item/response terminal. Incomplete/failed documents retain screened partial text and an incomplete item without a successful text-done event (which a structured client may attempt to parse as final). The existing terminal disposition and tool-buffer release rules remain in effect. Classify the new successful text-done frame at the existing executable-integrity consequential release seam. No additional inference, model instructions, native reasoning changes, tool authority, tool release path, checkpoint redesign, or upstream SDK/harness modification.

Evidence on Linux, Python 3.12.16: the same unmodified SDK replay passed after the change. Independently exercised real loopback HTTP through `jack_secure_entrypoint.py --serve`, with the same SDK and a deterministic synthetic OpenAI-compatible upstream: ordinary streamed text completed exactly; a valid strict typed JSON answer parsed correctly; invalid schema output raised an explicit SDK API failure; an exhausted JSON fragment returned `response.incomplete`; four requests required four upstream generations. In a separate secured loopback continuation, the caller read one authorized disposable file, submitted the exact evidence on its admitted call ID, and the synthetic upstream catalog changed from receiver A to receiver B before the resumed generation. The second dispatch received the accepted result exactly once and completed without a new tool proposal; each public response reported 20 tokens for its own dispatch (40 combined, no double charge). This is a controlled wire/receiver-identity exercise, not real model-switch or native stock-harness qualification.

The unmodified full Linux suite reported 1,551 passed, seven failed, three skipped. One isolated Architect test omitted the actual source annotation's `Tuple` binding; six security/configuration cases supplied Windows drive paths to a native POSIX policy. Repair test setup only: retain the existing assertions and use absolute host-native disposable paths and corresponding executor platform/dialect. Explicit Windows grammar tests remain unchanged. Candidate full suite: **1,560 passed, zero failed, three skipped**, two warnings, 109.10 s. All eight CI-listed Pi Node harness scripts exited successfully with Node 24.24.0. SDK dependencies were installed in an isolated scratch directory, not added to Jack. No change to production path policy or to governing requirements. Windows/macOS CI, actual model/harness coverage (including Codex and AnythingLLM), durable native settlement and final Version 1 acceptance remain open. Main is not promoted.
