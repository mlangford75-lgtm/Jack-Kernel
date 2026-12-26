# Jack Optimize — Governed Constraint Solving and Mathematical Optimization

**Whitepaper Version 1 | December 23, 2026 | Future-upgrade proposal**

**Programmable Cognition, Deterministic Control.**

**Status:** Proposed design and experimental qualification plan. No implementation, solver qualification, measured improvement or production adoption is claimed. This paper is outside the current mandatory Omni completion program.

The permanent [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md) and [current governing build documents](../Governing-Build-Documents/README.md) remain binding. This is a detailed extension of the constraints and optimization family in the [Jack Native Tools Whitepaper](Jack_Native_Tools_Whitepaper_v1.0.md).

## Abstract

Language models are useful for interpreting objectives, identifying restrictions and proposing alternatives, but probabilistic token generation is not a reliable substitute for exact constraint satisfaction or mathematical optimization. Jack Optimize proposes a governed, optional tool through which a model formulates an optimization problem and an established computational solver searches for a solution. A compact result distinguishes verified feasibility, proven optimality, bounded but unresolved optimization, infeasibility and unknown outcomes. The proposed separation keeps judgment with the caller, computation with a qualified provider and authority and continuity with Jack. It is designed to reduce repeated trial-and-error and unnecessary reasoning while preserving mathematically honest limitations. End-to-end task benefit must be demonstrated.

## 1. Problem and significance

Many useful tasks involve choosing among combinations that grow rapidly with problem size: scheduling, route planning, allocation of limited resources, packing, configuration consistency and assignment of work. Even a capable language model may miss a constraint while producing a convincing schedule. A small model may repeatedly calculate and revise an infeasible proposal. A mature solver offers a different capability: systematic search according to explicitly stated mathematical conditions.

Kaggle has hosted optimization challenges including Christmas tree packing, traveling-salesperson-style routing and scheduling. These demonstrate problem families where computational optimization is central. Jack need not reproduce competition-specific code, leaderboard tactics, pretrained models or algorithms. It can give general-purpose models access to qualified engines for the same underlying kinds of problems.

The objective is to enable useful mathematical computation, not create an autonomous planner, new scheduler for Jack itself, business policy engine or execution authority. Optimize does not perform real-world actions such as assigning staff, ordering stock, publishing routes or changing configuration. A solution is an artifact of computation, not user authorization to implement it.

## 2. Architectural role

| Participant | Responsibility |
| --- | --- |
| User/operator | Supply actual objectives, non-negotiable constraints, acceptable preferences and execution/resource policy. |
| Calling model | Interpret the request, formulate the mathematical problem, evaluate the result against the original request and decide subsequent authorized work. |
| Jack | Qualify availability and authority, dispatch supported operations, bind outcomes and evidence to the existing task, account for work and mediate continuation. |
| Solver/provider | Perform supported computational search; report solution, mathematical status, relevant bounds and diagnostic evidence. |
| Executor | Enforce real execution, filesystem, resource and network restrictions. |

Reuse the Native Tools provider abstraction, UATE catalog, actual stage authority, host-owned receipts, existing context and ACG machinery. There is no separate optimization orchestrator or solver authority ledger. Candidate adapters include OR-Tools for constraint programming, routing and integer optimization; Z3 for logical constraints and satisfiability; HiGHS for linear and mixed-integer optimization; and SciPy for appropriate numerical methods. These are proposed options, not an assertion that each provider can solve every problem or a requirement that all are installed.

## 3. Problem classes and supported capabilities

| Family | Example |
| --- | --- |
| Satisfiability and feasibility | Find a consistent configuration or identify conflicting requirements |
| Scheduling and assignment | Staff coverage, shift availability, project precedence, task allocation |
| Routing | Minimize distance or cost given capacities and time windows |
| Packing | Fit objects into constrained containers or spaces using supported geometry |
| Linear and mixed-integer programming | Production allocation, budgets, inventory and capacity |
| Nonlinear optimization | Bounded numerical objectives with specified assumptions and tolerance |
| Multi-objective optimization | Compare tradeoffs under declared priorities, weights or Pareto criteria |

Support a modest qualified initial set. A capability descriptor distinguishes supported variable types, constraint families, objectives, exact or numerical arithmetic, solver status semantics and resource behavior. Avoid advertising a generic solve operation as support for arbitrary functions or an arbitrary programming interface. A missing provider or unsupported class produces an honest limitation and keeps existing authorized alternatives available.

## 4. Model-facing contract

Illustrative operation name: `jack_optimize`. The actual schema should be compact and designed from qualified provider capabilities and evaluated model behavior. Use typed mathematical objects, not arbitrary Python, shell commands, executable callbacks or unrestricted solver language extensions.

A request declares the variables and domains, hard constraints, optional preferences, objective direction and coefficients, relevant units, and any explicit resource or accuracy setting. An optimization request can be feasible without an objective; do not invent an objective or convert mandatory constraints into optional penalties. For complicated repeated problems, typed scheduling or routing structures may be preferable to a generic algebraic representation. Extend only where real tasks justify the extra schema burden.

Illustrative integer allocation example: choose units of A and B, with a shared capacity of 10, minimum production of two A, maximum production of four B and respective values 3 and 5.

```json
{
  "variables": [
    {"name": "A", "type": "integer", "min": 2, "max": 10},
    {"name": "B", "type": "integer", "min": 0, "max": 4}
  ],
  "constraints": [
    {"terms": {"A": 1, "B": 1}, "relation": "<=", "rhs": 10}
  ],
  "objective": {"direction": "maximize", "terms": {"A": 3, "B": 5}}
}
```

Illustrative result:

```json
{
  "outcome": "completed",
  "solution_status": "optimal",
  "assignment": {"A": 6, "B": 4},
  "objective_value": 38,
  "objective_bound": 38,
  "feasibility_check": "passed",
  "limitations": ["Optimal for the supplied integer formulation."]
}
```

The example is mathematically checkable: the objective is 3(A+B)+2B, which cannot exceed 30+8=38 under the stated constraints, and the returned assignment attains it. The example is not a report from a live solver. Real results must reflect actual solver output, independently recomputed feasibility/objective and the strength of available optimality evidence.

## 5. Verified feasibility and truthful solver status

Execution completion and mathematical outcome are separate. A solver can run successfully and prove infeasibility, or stop without producing a solution. An actual provider rejection before launch is an operational failure, not a mathematical proof.

| Mathematical disposition | Required meaning |
| --- | --- |
| Optimal | Qualified solver establishes optimality for the stated problem under reported exactness/tolerances; available incumbent and bounds agree as required. |
| Feasible | A candidate satisfying the declared hard constraints is established; optimality not established. |
| Infeasible | Qualified method establishes that no feasible assignment exists for the declared formulation. |
| Unbounded | Qualified method establishes unbounded objective behavior for the declared model, where that disposition is supported. |
| Unknown | Neither the requested conclusion nor its negation is established; distinguish unsupported, interrupted, inconclusive or missing evidence. |

Provider status names vary. Map only qualified semantic equivalents and preserve original status and diagnostics. A solver stopping at a resource limit may return a feasible incumbent with a meaningful bound, or nothing established. Do not label it optimal because the candidate is excellent, or infeasible because no solution was found. Numerical local optimality is not global optimality. An infeasible-or-unbounded ambiguous status remains ambiguous. A proof certificate or independent bound supports a stronger claim than merely an optimistic solver report; do not invent a certificate that was not returned.

Where feasible, recompute hard constraints and objective using the actual declared formulation and returned assignment. Handle integrality, numeric tolerances, units, residuals and domain restrictions explicitly. Verify constraint violations by value or compact reference rather than by model reassurance. Qualified engine evidence may establish an optimality claim; describe whether optimality was independently certified or is solver-reported. This deterministic evaluation belongs with the supported operation, not a second mandatory model inference.

## 6. Formulation fidelity and tradeoffs

A perfectly solved mathematical formulation may misrepresent the user's actual problem. Jack cannot prove natural-language intent merely by validating a schema.

- Preserve the original user task and distinguish supplied constraints from model assumptions. If a consequential ambiguity cannot be resolved from evidence, ask or present clearly conditional alternatives rather than silently decide for the user.
- Separate mandatory constraints from preferences. Never silently relax legal, physical, safety, access or user-imposed constraints to obtain a solution.
- Represent multiple objectives via explicitly selected priorities, weights or an appropriate tradeoff method; do not choose hidden weightings solely because they simplify a solver call.
- Distinguish hard feasibility from optimality, mathematical cost from real-world cost, and a result under forecast assumptions from guaranteed future behavior.
- When an infeasible problem can be diagnosed using a supported conflict set, return that set with its actual evidentiary strength. Do not claim it is a minimum conflict set unless established. The caller may propose alternatives, but changing a hard requirement requires appropriate user authority.
- For numerical models, identify relevant tolerances and approximation limitations. A fine-grid geometric packing formulation does not prove optimality for the unrestricted continuous geometry problem.

The caller evaluates the result against the request. A qualified Verify tool may independently evaluate alignment if chosen, but Optimize does not require it or change established Coder, Architect, Inspector, Debugger or Agentic roles.

## 7. Scope, authority and resilience

Pure computation is a natural candidate for read-only stages when their actual contracts and executor permit it. Reading private datasets, launching a worker, requesting network access, persisting a schedule or exporting a file are separately governed effects; they are not automatically authorized because the task is mathematical. Do not allow arbitrary code, provider extension loading, remote solver upload or use of existing databases without qualified permission and scope. Prefer locally available engines when they satisfy the task and deployment policy. A temporary workspace is not itself a sandbox.

Combinatorial search can be expensive and nondeterministic in runtime, even if its results are mathematically checkable. Use actual operator settings, available capacity, solver cancellation and fair resource handling; avoid arbitrary per-model loop or search ceilings. Support meaningful intermediate incumbents, measured progress and safe cancellation where the qualified provider permits. Distinguish solver search progress from repeated unproductive model tool calls. Do not interfere with productive work just because search takes time.

An interrupted solve may be resumed only if supported and appropriately bound to the same problem and task; otherwise preserve established partial evidence and describe limitations. Do not promise transferable solver state or recreate paid computation silently. Existing ACG addresses real unsupported requests, parameter errors and failures with actionable guidance; no extra supervisory model is required. Memory-only stages remain tools-off, Native parameters and context behavior stay unchanged, existing Agentic Memory and K8 contracts are preserved, and no internal metadata replaces or contaminates committed answers.

## 8. Evidence, context and model independence

Return a compact assignment or summary, objective value, evidence of hard-constraint satisfaction, mathematical disposition, material bounds/gap, assumptions and unresolved issues. Large schedules, routes or candidate sets may be delivered as authorized structured artifacts rather than repeating data in model context. Result size and paging are explicit; useful evidence must not be silently discarded. A model can request appropriate details without repeating the whole solve. A missing artifact must not be reconstructed from its hash.

Use the existing receipt mechanism to bind actual problem identity, solver/version/method, admitted operation and scope, parameters, input references, actual outcome and diagnostics, evidence of verification, bounds, resource usage and output identity. Keep administrative IDs, solver logs and receipt internals host-owned; do not provide recurring textual markers that a model will imitate. Make source and result references usable where actually supported without treating model-generated identifiers as authenticated.

The semantic problem and accepted evidence should remain usable across interchangeable models and harnesses within qualified continuation. Provider-specific state may not be portable. A model change does not expand authority or reset accounting. Preserve existing policy for context retirement and qualified exact recall; no new pruning or memory-stage responsibilities are introduced.

## 9. Relationship to other tools

- **Native Tools:** provides the shared provider architecture; Optimize specializes its existing mathematical optimization and constraint capability.
- **Jack Data:** can supply authorized input tables, measurements and coefficients. It is not necessary for a self-contained mathematical problem.
- **Jack Experiment:** compares empirical alternatives; optimization addresses a declared mathematical problem, not all possible real-world alternatives.
- **Jack Verify:** can independently assess results and alignment with the user's request. A separate model pass is not required to recompute a linear constraint.
- **Jack Vision / Research / [Library](Jack_Library_Whitepaper_v1.0.md):** may supply relevant observations when already authorized, not hidden requirements for every solve.

Each tool remains independently selectable. No automatic chaining, mandatory tool use, prompt expansion, new agent or change in Omni obligations follows from these relationships.

## 10. Experimental development and acceptance

After current governing obligations and separate owner approval, start with the smallest useful prototype: a qualified constraint or integer solver adapter with typed bounded declarations, exact deterministic candidate checks where supported, truthful status mapping and existing task-bound receipts. Add scheduling and routing formats once demonstrated useful; specialized nonlinear, geometric and multi-objective adapters remain conditional. Do not build all solver families to establish the value of one.

Compare matched tasks across models of different capabilities and at least independent qualified harness configurations before making universal claims. Use the same task, environment, reasoning controls and authority, and competent conventional workflows (including existing solver use where available) as baselines.

| Workload | Primary independent check |
| --- | --- |
| Small exact allocation | Exhaustive known optimum or independently certified bound |
| Feasible and infeasible schedules | Every mandatory constraint, objective and authentic infeasibility disposition |
| Routing or packing | Geometry/capacity constraints, recomputed cost and valid optimality or approximation claim |
| Conflicting or ambiguous requirements | No silent relaxation or fabricated objective |
| Partial and interrupted search | Valid incumbent where available, bounds and honest unresolved status |
| Numeric and unsupported problem classes | Precision, local/global distinction, error semantics and safe fallback |
| Concurrent operation, failure and authority | Task isolation, resource accounting, no unauthorized effects, preservation of established evidence |

Evaluate actual task correctness and solution quality, feasibility, achieved objective or gap, rate of false optimality claims, model and tool latency, prefill and output tokens, CPU/RAM, concurrency, setup and schema overhead. Include varied representative user tasks rather than one benchmark-specific model. Historical Kaggle optimization datasets may be used only where licensing and rules allow, with contamination and differences in task semantics documented. Use independent reference results and actual qualified solver traces; a successful HTTP response or the model's statement of optimality is not qualification.

Promotion depends on demonstrated incremental value without unreasonable friction, security regression, role collapse or new release obligations. Stop when the justified capability has an evidenced disposition, not when an arbitrary number of tests has been accumulated.

## 11. Conclusion

Jack Optimize gives the language model access to computational search and mathematical evidence rather than asking it to reason its way through every combination. The model formulates the problem and judges relevance; mature solvers perform computation; Jack maintains authority, evidence, cost and continuity. A feasible solution should remain useful even when it is not proven optimal, and an inconclusive outcome should remain honest. This clean division of responsibility is intended to improve both local and frontier models without altering their cognition or requiring a competing agent architecture.

## Design references

- [Kaggle Santa 2025 — Christmas Tree Packing Challenge](https://www.kaggle.com/competitions/santa-2025) — illustrative optimization problem family, not evidence of Jack performance.
- [Kaggle optimization competition catalog](https://www.kaggle.com/competitions) — representative historical routing, allocation and scheduling problems.
- [Jack Native Tools Whitepaper](Jack_Native_Tools_Whitepaper_v1.0.md), including its references to Z3, OR-Tools and numerical providers.
- [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md) — permanent governing charter.
