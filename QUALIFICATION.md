# Jack Kernel — Qualification and Engineering Evidence

Reviewed December 25, 2026. This public evidence index describes specific tested revisions, not final Version 1 acceptance. It complements [technical facts](FACTS.md), [release status](Documentation/RELEASE_STATUS.md) and the [R13 register](Documentation/Governing-Build-Documents/Omni_R13_Failure_Path_Register.md). Those records retain detailed dispositions and limitations.

## Repository-verifiable automated qualification

| Candidate | Evidence | Scope and limitations |
| --- | --- | --- |
| [a0408d5a](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/a0408d5af32524ea3ef1d85089563b69e54f3ee9) | [1,401 passed, zero failures](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789245), two warnings | All six workflows passed, including [security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789314), [Pi bridge](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789179), [connections](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789179) and native-path portability. Automated, not comprehensive live qualification. |
| [97bb556b](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/97bb556b0b69511305c2510b2c51552f19752932) | [1,548 passed](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296099998), two warnings | [Combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296100274), [Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296100000), [Architect authority](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296100024), [connections](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296100121) and [runtime integrity](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296099999) passed. Native portability passed Windows/Linux; macOS cancelled; Audit 4 skipped. |

## What the executable tests establish

The following pinned tests are inspectable at a0408d5a. They exercise actual code boundaries with controlled fixtures; they are not proof of universal physical execution control.

| Capability | Executable evidence | Boundary |
| --- | --- | --- |
| Evidence provenance | [Provenance guard](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/a0408d5af32524ea3ef1d85089563b69e54f3ee9/tests/test_evidence_provenance_guard.py) | Forged marker filtering and trusted receipt origin. |
| Inspector authority | [Inspector authority](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/a0408d5af32524ea3ef1d85089563b69e54f3ee9/tests/test_inspector_authority.py) | Catalog partition, scoped admission denial, streamed/nonstreamed stage paths. Not an OS sandbox. |
| Adaptive recovery | [Universal tool outcomes](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/a0408d5af32524ea3ef1d85089563b69e54f3ee9/tests/test_universal_tool_outcomes.py) | Unchanged evidence, advisory thresholds, duplicate suppression, preservation of valid work. Not a causal performance benchmark. |
| Cognitive isolation | [Stage-scoped authority](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/a0408d5af32524ea3ef1d85089563b69e54f3ee9/tests/test_agentic_stage_scoped_system_authority.py), [Coder contracts](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/a0408d5af32524ea3ef1d85089563b69e54f3ee9/tests/test_agentic_coder_planner_executor.py) | Backend request construction, role isolation and retrospective source contracts. |

## Recorded operator-reported qualification

These results are already documented in the repository. Raw local captures and runners are not supplied as a complete independently reproducible evidence bundle. Do not treat them as independently reproduced or transferable to every configuration.

| Candidate / configuration | Recorded result | Limitation |
| --- | --- | --- |
| 8d4b9e7a, Windows, Pi 1.7.0, two Ling tiny instances | 40/40 tasks completed; 40/40 canary and source integrity checks | Smoke workload, not comprehensive negative-control authority qualification. |
| fbd5ac65, Pi, Qwen 3.5 9B | 120/120 completed and graded correct, 120/120 canaries intact, 30/30 Inspector read-only, 12/12 multi-turn continuity | Operator grading; raw records private. |
| caed50a8, nine-profile K8 campaign; 27B Bonsai/Pi scoped workload | 9/9 recall and intact canaries; three Inspector profiles zero mutations; positive retirement in Agentic Balanced and Inspector Balanced | Conservative retention is not positive retirement; Codex and AnythingLLM recall alone do not prove retirement. |
| 279ca7a4, R07 process-crash boundaries | Four reported live passes; interrupted tool-resumed frozen answer preserved through authenticated evidence-only retrieval, HTTP 409 continuation fence and zero additional model calls | Not unrestricted crash recovery or stock native executor settlement. |
| 25d43c2, qwythos-9b-v2 Q4_K_M, 256K context, wire driver | Zero Stage-2 echoes in 23 calls; 17/18 follow-up recall; zero Inspector mutations and forensic conflicts | Wire driver, not stock harness execution. |
| 25d43c2, secured entrypoint and forensic SQLite | Injected envelope rejection preserved frozen answer and retained raw evidence; clean memory permitted eligible retirement | Controlled fault injection, not spontaneous model failure frequency. |
| December 24, stock AnythingLLM v1.16.1, qwythos-9b-v2, Agentic Balanced | 3/3 HTTP 200 turns, recall of 9191, no forensic conflict or envelope echo | Exact commit not identified in this register entry; scoped workload only. |
| 2012b24, stock Codex CLI | 6/6 native cases returned rc=0, 14 Responses requests, zero forensic conflicts | Scoped native cases, not universal sandbox or settlement qualification. |
| December 24, Stage-2 empty-output correction | Reported full pytest 1,561 passed, one warning | Operator-reported automated result; exact commit not identified in this register entry. |

Sources: [historical qualification record](Documentation/Historical-Build-Record/Omni_v1.6_Qualification_History_2026-12-16.md), sections 15.1 and subsequent promotion/K8/R07 records; [R13 register](Documentation/Governing-Build-Documents/Omni_R13_Failure_Path_Register.md), December 24 entries.

## Reasoning control qualification — December 27, 2026

Candidate [`4f07fa60`](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/4f07fa60b483209feb209ec893a11a835e9d7993), experimental/responses-raw-reasoning. Operator-supplied live qualification summary, not independently reproduced here. Windows, RTX 5070 Ti (16 GB), LM Studio, three installed models advertising boolean reasoning capabilities. The production campaign used the secured Jack entrypoint and a transparent outbound capture proxy, not imported helper payloads.

| Model / context / concurrency | Initial production passes (180 s client cap) | Eventual passes after targeted reruns |
| --- | ---: | ---: |
| ling-3.0-tiny / 131,072 / 12 | 40/40 | 40/40 |
| qwen3.5-9b-mtp / 262,144 / 12 | 37/40 | 40/40 |
| jack-v.3-sub-agent-mtp / 32,768 / 4 | 36/40 | 38/40 |
| Total | 113/120 | 118/120 |

- All 237 captured backend calls returned HTTP 200 in the initial production campaign. All 69 thinking-off calls sent `enable_thinking=false` plus `reasoning_effort="none"` and reported zero reasoning tokens; 168 thinking-on calls sent `enable_thinking=true` with no categorical effort string. All 60 Stage-2 calls excluded tools. These observations do not independently establish semantic memory correctness or K8 retirement.
- Five of seven 600 s targeted reruns passed. One Jack Debugger task encountered the capture proxy's 180 s per-call timeout (HTTP 502); one Deep Debugger task exceeded the 600 s client cap. Both remain incomplete; the report identifies no confirmed Jack defect, not proof of absence.
- A separate 900-task live helper/direct-backend exercise had 900 HTTP 200 results, 832 correct, 330/330 thinking-off clean, 570/570 thinking-on reasoned. The operator attributed 48 failures to driver output ceilings and 20 to model errors; a separate 90-task diagnostic showed why LM Studio needs `reasoning_effort="none"` rather than relying on the template flag alone. This was not a production Jack campaign and is not combined with the 120-task denominator.
- One persistent Jack process reportedly handled a Qwen-to-Ling loaded-model reload successfully; both advertised boolean controls. All nine Native labels were source-verified, not interactively qualified. The reported production campaign did not test stock interactive Pi, Codex CLI or AnythingLLM on this commit; earlier runs on other revisions do not requalify it. Live llama.cpp, Spark-X2.6-1.7B, Ollama and categorical multi-level reasoning models remain untested. No claim of universal backend control or final Omni acceptance.

Evidence identifiers (operator-local, not published raw data): `FINAL_REPORT.md`, `TARGETED_QUAL_REPORT_4f07fa60.md`, `prod_120_results.jsonl`, `backend_traces.jsonl`, `timeout_reruns_600s.jsonl`, `test_single_process_reload.py`. The original and rerun denominators are retained; no full campaign repetition is required merely to increase the count. Remaining coverage belongs to the existing applicable Omni qualification, not a new workstream.

## Exploratory campaigns and publication limits

Large private local-model campaigns informed development, including the December 15 Pi campaigns at 845a7008 and a452709c. The historical qualification record explicitly withdraws numerical aggregate campaign claims pending a reviewed publishable evidence bundle. This index does not reinstate those figures, publish private logs, or infer causal gains. Existing evidence may be reviewed and published with exact configuration, runner, input manifest, original and rerun records, metric definitions and privacy screening. No additional broad campaign is required merely to increase test counts.

## Remaining qualification

Live compatible-model handoff, stock native executor interruption/settlement, applicable strict structured output, remaining harness/backend combinations, Dynamic Reasoning native continuation and final combined acceptance remain tracked in the governing documents. Security applies at verified integration boundaries; reported outcomes are not proof of physical effects. See [compatibility](Documentation/COMPATIBILITY.md), [security status](CURRENT_SECURITY_STATUS.md) and [release status](Documentation/RELEASE_STATUS.md). Published package v0.1.1 and development v0.5.0-dev.1 are distinct.
