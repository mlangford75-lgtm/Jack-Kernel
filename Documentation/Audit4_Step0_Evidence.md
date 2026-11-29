# Audit 4 — Step 0 evidence checkpoint

**29 November 2026 · PR #179 · automated baseline passed; live Pi comparison outstanding.**

Production baseline: `7f0016613b8241bcc844629e21198575d389f89e`.
Qualification revision: `ae1e098cc1219bdadb13518940b7f74a7cf34766`.
The GitHub compare from baseline to qualification revision contains exactly three added files: the Step 0 workflow and the two qualification scripts. No production source changes. Do not treat completion of the implemented automated suite as coverage of every proposed workload or release authorization.

## Evidence

- [Original regression baseline](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/46208698976): ordinary and isolated Windows suites each 2,110 passed, 59 failed, 2 warnings; the 59 failing identities are identical.
- [Original combined security qualification](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/46208699025): launcher assertion expects retired label Agent Mode rather than Agents. Retain this failure in baseline comparisons.
- [Full-rate qualification](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/46262971922): all three jobs succeeded; eight R1–R4 reproduction/control tests, five structured tool rounds with exact response verification. W3 collision originated in the fixture counting remaining tool messages rather than latest tool frontier. Production collision protection and history retirement unchanged.
- [Extended Agentic qualification](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/46264592298): all three jobs succeeded; 12 verified Agentic turns across 64/128 KiB submitted initial context and diagnostics on/off, including one structured read continuation per three-turn sequence. Public memory and A1 verified, not independently timed durable journal commits.
- [Event-loop qualification](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/46265370239): all three jobs succeeded; eight defect reproductions/controls, full and quick performance suites.

## Full-rate baseline measurements

Synthetic deltas per second, not real tokenizer tokens. Full-rate run 46262971922:

| Offered rate | Direct | Secured Jack | Isolated unsecured test |
|---:|---:|---:|---:|
| 50 | 50.0 | 49.9 | 50.1 |
| 100 | 100.0 | 59.3 | 100.1 |
| 200 | 200.5 | 60.6 | 200.4 |
| 300 | 299.9 | 61.6 | 300.5 |
| 500 | 499.7 | 62.2 | 500.5 |
| Burst | 105263.2 | 62.3 | 12837.0 |

Short burst rates are not sustained production capacity claims. One-Canary median runtime integrity sweep: 7637.7 us; disk-only 5997.5 us; slot-only 1318.5 us; handlers 89.5 us; routes 15.8 us. Component medians are independent samples, not an exact additive decomposition. The first measurement run reported 8321 us total, 6265.3 us disk and 1419.4 us slots. Both support the same optimization priorities. Full-rate run also measured 594.9 words/s for the 36k-word reasoning workload, 42.2 fragments/s on Responses, 61.1 fragments/s at 64 configured Canaries, and 30.7 fragments/s per concurrent stream.

Full event-loop run 46265370239 (10 ms scheduled timer, delay beyond deadline):

| Active load | p50 ms | p95 ms | p99 ms | max ms | Instrumented aggregate fragments/s | Control fragments/s |
|---|---:|---:|---:|---:|---:|---:|
| 1 stream | 10.511 | 18.546 | 26.313 | 60.818 | 45.66 | 46.39 |
| 2 streams | 29.746 | 36.193 | 49.513 | 93.651 | 48.32 | 46.74 |

The probe wraps the Uvicorn serving coroutine in a separate test-only process. It changes no protected production source or registered security boundary. Measurements include normal OS scheduling effects; runner variability is not a precise instrument overhead estimate.

## Remaining qualification and gate

The implemented automated suite is complete. No production remediation has started. Live Pi terminal rendering has not been measured, and existing Pi bridge tests are not rendering tests. Coverage limitations include no full Off/X-High cross-product at every rate, no complete Responses rate matrix, no W5 adversarial split/exact-policy matrix in this performance run, no dedicated W7 hard-cancellation measurement, no repeated distribution across all host environments, and no complete independent receipt-to-release timing decomposition. Existing security tests remain required. Record these limitations rather than claiming full paper coverage.

For the owner-side Pi comparison, use a fresh unmodified experimental clone and isolated synthetic backend (the existing benchmark worker) or a fixed live backend with exact model/settings logged. Compare a direct backend client, secured Jack client and the real Pi terminal with the same workload; record offered/received fragment counts, backend and client elapsed times, TTFT, time to last rendered output, mode, backend model/version and hardware. Use a new Pi session, no tool calls, no secret content, and repeat matched runs. Do not disable security on the ordinary endpoint. If using the synthetic worker, configure a loopback-only custom endpoint and use the request below, with separate request identities for repeated runs:

```
BENCH_SPEC={"req_id":"pi_baseline_300","rate_tps":300,"reasoning_words":0,"content_tokens":1000}
```

Expected output: 1,000 ordered synthetic text fragments, tok0000 through tok0999. Distinguish network receipt, Pi application receipt and visible rendering; manual terminal timing is only an end-to-end observation, not an isolated renderer measurement. The mock backend's /bench/stats contains synthetic request timings and trace, not authoritative Pi render timing.

Owner approval and the live comparison gate remain recorded in the governing paper. Source scope changes require particular qualification of dynamic loading and consequential boundary checks. Preserve both streaming boundaries. Continue only on PR #179; no Main merge authorization.

## T1 owner decision — 2026-11-29

Owner directed continuation after the specific authorization request and explanation of the T1 detection-cadence trade-off. The experimental secured composition uses one exact source inventory, periodic verification targeting one second (not a maximum detection guarantee), synchronous consequential verification and scoped state admission on ordinary streaming fragments. Both live executable release checks remain mandatory. Standalone executable source registration is unchanged. Qualification and measured throughput remain pending; this decision is not a claim of completed qualification.
