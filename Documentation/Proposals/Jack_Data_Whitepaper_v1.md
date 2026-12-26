# Jack Data — Governed Out-of-Context Analytical Computation

**Whitepaper Version 1 | December 23, 2026 | Future-upgrade proposal**

**Programmable Cognition, Deterministic Control.**

**Status:** Proposed design and experimental qualification plan. No implementation, performance measurement or production adoption is claimed. This paper is outside the current mandatory Omni completion program.

The permanent [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md) and [current governing build documents](../Governing-Build-Documents/README.md) remain binding. This paper develops the data and statistical capabilities identified in the [Jack Native Tools Whitepaper](Jack_Native_Tools_Whitepaper_v1.0.md), not a competing execution architecture.

## Abstract

Language models can interpret analytical questions and synthesize findings, but they are inefficient engines for processing large datasets. Loading rows into an inference context consumes scarce tokens, complicates arithmetic and can destroy useful context continuity. Jack Data proposes an optional, provider-independent computational tool that operates on authorized data outside the calling model's context. Mature analytical engines perform filtering, aggregation, statistical inference and forecasting; the model receives compact results, supporting evidence and limitations. The central hypothesis is that separating data computation from language-model cognition can improve correct completed work while reducing input-context demand. That hypothesis requires direct comparison with competent existing harness workflows, not just a comparison against manually pasting a dataset into a prompt.

## 1. Problem and purpose

Real work frequently concerns tables: inventory, measurements, logs, research results, application records and spreadsheets. A model asked to examine a million-row dataset should be able to investigate it without reading a million rows into its conversation. Even small datasets benefit from exact aggregation, reliable grouping and explicit handling of nulls rather than approximate arithmetic in prose.

Historical forecasting competitions, including Kaggle's M5 sales forecasting challenges, illustrate the usefulness of structured computational methods and uncertainty evaluation. They are design inputs and potential licensed benchmark sources, not evidence that Jack Data is implemented or effective.

Jack Data is intended to make those capabilities available to local and frontier models without retraining them or requiring them to compose platform-specific scripts. It is neither a database server nor a replacement for a spreadsheet, a data warehouse, RAG, Jack Library or an existing capable harness tool. No automatic analytics, background ingestion, mandatory embedding, new agent profile or autonomous model-training service is proposed.

## 2. Architecture and separation of responsibility

| Participant | Responsibility |
| --- | --- |
| User/operator | Establish accessible data, authority, deployment and resource policy; clarify interpretation where necessary. |
| Calling model | Identify the analytical question, formulate the operation, evaluate evidence in relation to the user's request and communicate conclusions. |
| Jack | Discover qualified capabilities, admit and bind operations to actual task/stage authority, mediate results, account for use and retain evidence under existing policy. |
| Analytical provider | Execute supported operations against actual authorized inputs and report results, diagnostics and relevant numerical limitations. |
| Executor or data service | Enforce actual filesystem, database, network, credential and process boundaries. |

The [Native Tools architecture](Jack_Native_Tools_Whitepaper_v1.0.md) is the proposed shared foundation. Jack may invoke a qualified pure/local computation provider under its own actual authority; workspace access must remain bound to the correct executor. A remote model, Jack process and user's files need not reside on the same machine. Neither a path string nor an operation called read-only proves access or confinement.

Reuse qualified dispatch, UATE discovery, receipts, accounting, continuation and ACG; do not build another tool registry, task ledger, context manager or supervisor. Candidate adapters include DuckDB for relational processing, Polars for columnar transforms, NumPy/SciPy for numerical operations, and statsmodels for selected statistical and forecasting methods. They are candidates, not mandatory dependencies; qualify actual versions, platforms, licenses and callable capabilities before advertising them.

## 3. Capability surface

Group related operations into a small discoverable contract, with provider-specific details exposed only when needed. Illustrative names and operations are not an approved wire schema.

| Capability | Representative operations |
| --- | --- |
| Inspect | Schema, row count, types, units, missingness, ranges, distinct counts, bounded samples |
| Query | Select, filter, group, aggregate, join, order, window operations |
| Analyze | Descriptive statistics, quantiles, correlation, regression and explicitly selected tests |
| Forecast | Time-series baseline, backtest, forecast horizon, prediction intervals where supported |
| Detect | Duplicates, data-quality discrepancies, anomalies and change points |
| Transform | Typed derived columns, reshaping and optionally authorized export |

CSV, TSV, JSON/JSONL, Parquet and spreadsheet tables are candidate input formats. Existing read-only database connectors may be used where their authority and result semantics are qualified. Initial support should cover a few high-value formats rather than promise universal parsing; distinguish stored spreadsheet values and formulas from actual recalculation. Do not auto-download, install dependencies, train a model, modify a source or upload data merely to satisfy a call.

## 4. Calling convention and illustrative workflow

Use ordinary optional tools, much as a model selects a search tool. The caller should not have to learn library imports or shell quoting. An illustrative `jack_data` request:

```json
{
  "operation": "aggregate",
  "source": "sales.csv",
  "group_by": ["region"],
  "measures": [{"column": "revenue", "function": "sum", "as": "total"}],
  "null_policy": "exclude_and_report"
}
```

For an illustrative fixture containing revenue entries East=100, East=40, East=null and West=60, a corresponding compact result could be:

```json
{
  "outcome": "completed",
  "rows_scanned": 4,
  "null_revenue_rows": 1,
  "result": [{"region": "East", "total": 140}, {"region": "West", "total": 60}],
  "limitations": ["Missing revenue excluded; currency unspecified."]
}
```

This is an invented example for design clarity, not a live measurement. A real tool records actual provider execution and source identity. An aggregate is valid for the stated rows and null policy; it is not automatically complete business knowledge.

Follow-up queries can refer to authorized sources or a retained derived result without uploading the whole dataset to the model. Host-owned source references are bound to the appropriate task and scope, not arbitrary model-generated bearer credentials. A provider may retain an authorized snapshot, materialized intermediate or reusable query plan where beneficial. Do not require copying or persistence when direct bounded access suffices. If a source changes, distinguish the old result's snapshot from current data; do not claim repeatability with missing original bytes.

## 5. Statistical integrity and meaningful outputs

Provide actual method, scope, input quality and assumptions when material. Never let confident prose substitute for evidence.

- Distinguish exact counts and integer/decimal aggregations from floating-point estimates or approximate quantiles. Specify relevant precision, rounding and tolerances.
- Make consequential type conversion, missing data, duplicate keys, joins, units, time zones, date ranges and filters visible. Do not silently interpret ambiguous values, impute missing values or discard rows to make a method succeed.
- Distinguish observed association from causation. Return sample coverage, effect sizes and uncertainty as appropriate; statistical significance alone is not practical significance.
- Forecast with an explicit horizon, time ordering and held-out or rolling-origin evaluation where appropriate. Prevent future-data leakage; compare against simple baselines. Report the actual error metric and interval interpretation rather than claiming certainty about future values.
- Anomaly scores identify candidates under a stated method and threshold, not proof of fraud, failure or intent. Return the evidence needed to inspect a flagged record.
- A trained estimator, model fit or optimization routine may fail, overfit or be underdetermined. Return supported partial results and limitations rather than fabricate conclusions.

These are operation-specific reporting requirements, not a mandatory inference gate. A deterministic group-by does not need a statistical audit or a separate reasoning pass. Optional inferential methods must justify their own assumptions; Jack must not decide whether a medical, financial or legal conclusion is correct merely because a library returned a number.

## 6. Context economics and evidence retention

The model receives a small answer to the question, not an unconditional sample or dump. A result can include selected rows, a summary table, distribution statistics or a bounded artifact reference as appropriate. Return useful detail when requested and reachable; if results are large, disclose the amount returned and provide authorized paging, filtering or export instead of silently truncating unique evidence. A million-row capability is an architectural target, not a demonstrated capacity or universal performance guarantee.

The existing host receipt should bind source/version or authorized snapshot, actual operation and parameters, provider and version, filters, effective settings, row counts and material exclusions, outcome, relevant checks, result or artifact identity and measured resources. Avoid injecting repetitive receipts, private filesystem paths, internal markers or host IDs in ordinary model-facing text. Such administrative presentation encourages model mimicry and adds context cost. Provide meaningful references where necessary without asking the model to manufacture identifiers.

Keep large evidence recoverable where explicitly available and authorized. Hashes verify identity, not knowledge or truth. If the receiving tool/harness cannot recover the exact source, do not pretend a hash or summary can replace it. Existing retention, K8 and memory policy remain intact. Native mode does not gain Agentic pruning. Stage-2 memory continues to distill its own current-turn reasoning under its original contract, and no frozen answer is replaced with analytics output.

## 7. Authority, privacy and operational recovery

Read-only input inspection and output creation are distinct effects. A qualified read-only analysis may be available to authorized Architect, Inspector and report-only Debugger roles; a writable export requires existing appropriate authorization. No new permission is granted by the data tool. Memory-only stages remain tools-off; Native reasoning settings remain user-controlled and agent settings remain under their existing Jack contracts.

Use typed operation schemas or a genuinely restricted query environment. Unrestricted SQL can access files, network endpoints, extensions or state-changing commands. Do not evaluate arbitrary expressions, executable spreadsheet formulas, macros or untrusted code in the kernel. Restrict execution at the actual provider/executor boundary, including external access, credentials and data transfer according to policy. Treat source strings, column labels and cell contents as untrusted data rather than instructions. Preserve task isolation even when multiple sessions access similarly named files.

Use available resources and operator policy for memory, CPU, temporary disk, concurrency and cancellation. Favor streaming or columnar operations where supported, not arbitrary global row caps. Report real resource exhaustion, unavailable capabilities, ambiguous data and query failures. Route established operational friction to existing ACG, preserving successful results and sibling work. Do not replay a completed export merely because its acknowledgment failed; distinguish known and unknown effects through existing lifecycle handling. Ordinary harness tools remain available.

## 8. Relationship to other proposed tools

- **Native Tools:** shared qualified provider and evidence foundation; Jack Data is its specialized analytical family.
- **Jack Optimize:** solves declared objectives and constraints; Data can prepare authorized coefficients and measurements. Neither tool requires the other.
- **Jack Research:** investigates sources and provenance; Data computes over explicitly supplied authorized inputs.
- **Jack Experiment:** investigates empirical uncertainty; Data can supply the calculation or measured result without creating a mandatory experimental stage.
- **Jack Verify:** can independently evaluate analytical claims against actual evidence; deterministic checks can also be part of Data itself.
- **[Jack Library](Jack_Library_Whitepaper_v1.0.md) / [Endless Context](Jack_Endless_Context_Whitepaper_v2.0.md):** support knowledge discovery and continuity, not guaranteed access to raw datasets or replacement of analytical engines.

No mandatory chain of tool invocations, additional cognitive receiver, prompt expansion or reasoning requirement is established.

## 9. Experimental development and qualification

After existing release obligations and explicit owner approval, begin with the smallest useful prototype: one qualified local tabular provider, read-only inspection and exact aggregation over authorized CSV/Parquet fixtures, compact result projection and evidence. Add query/join semantics, authorized export and statistical methods incrementally according to demonstrated value. Forecasting and optional learned estimators follow only as independently justified. Existing native analytics routes remain valid alternatives.

Compare matched direct/harness workflows with and without Jack Data using the same task, model, settings, authority and dataset. Include weak and stronger models; use a competent shell/SQL baseline, not a deliberately inefficient comparison. Example workload families:

| Workload | Independent acceptance evidence |
| --- | --- |
| Large tabular aggregation | Known totals, groups and null counts; resident prompt and engine resource cost |
| Messy joins and transformations | Expected row lineage, cardinality, types and output bytes/semantics |
| Statistics and anomalies | Reference calculation, assumptions and uncertainty; deliberately ambiguous examples |
| Forecast | Held-out results versus baseline, leakage checks and interval calibration when relevant |
| Continuation and isolation | Correct result retrieval, source-change handling, concurrent task isolation and cancellation |
| Authority and recovery | No unauthorized file/database/network effects; truthful missing-provider and partial-failure behavior |

Measure correctness first, then prompt tokens per request, cumulative tokens, context use, latency, throughput, CPU/RAM/I/O, schema overhead, setup cost and actual completed-work quality. Test legitimate external limitations and hostile input at the boundaries the provider owns. Use synthetic fixtures with known truth plus appropriately licensed representative real datasets (the M5 competition may be evaluated as one candidate). Do not assume one fixture, one backend or one successful model run establishes universality. Adopt only where benefits are demonstrated with no unacceptable regressions; stop once the specific requirement is established.

## 10. Conclusion

Jack Data separates computation over potentially large datasets from language-model cognition. Its defining advantage is not a new analytical library, but a stable governed interface through which different models can obtain exact or explicitly approximate analytical evidence without putting the raw dataset into their context. The model still owns the question and judgment; providers execute calculations; Jack mediates authority, capability and continuity. A tool that does not materially improve actual work should remain optional or unimplemented.

## Design references

- [Kaggle M5 Forecasting — Accuracy](https://www.kaggle.com/competitions/m5-forecasting-accuracy) and [Uncertainty](https://www.kaggle.com/competitions/m5-forecasting-uncertainty) — examples of real analytical problem families; no benchmark result is claimed.
- [Jack Native Tools Whitepaper](Jack_Native_Tools_Whitepaper_v1.0.md), particularly the data, statistical and security design sections and their provider references.
- [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md) — permanent governing charter.
