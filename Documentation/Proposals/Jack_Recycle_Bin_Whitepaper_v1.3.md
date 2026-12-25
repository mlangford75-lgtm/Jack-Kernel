# Jack Kernel Technical Whitepaper
## Jack Recycle Bin — Transparent Pre-Execution Shadow Recovery

**Version:** 1.3 | **Date:** December 25, 2026  
**Status:** Owner-directed future upgrade candidate — post-Version 1; implementation authorization pending  
**Classification:** Kernel System Services / Filesystem Recoverability  
**Governing authority:** [Jack Building Philosophy v1.2, §6.2](../../JACK_BUILDING_PHILOSOPHY.md#62-kernel-responsibility-principle)  
**Release scope:** Not an active Omni requirement

*Jack Kernel — Programmable Cognition, Deterministic Control.*

## Executive summary

The Jack Recycle Bin is an optional, model-independent filesystem recovery service intended to preserve existing files against accidental deletion, destructive overwriting and unintended modification during authorized agent operations.

The model provides cognition. The harness provides interaction and native execution. Jack provides deterministic control.

Pre-execution shadow recovery preserves eligible original filesystem state before authorized operations execute, without moving active files or replacing native execution. Jack reconciles the preserved state against observed filesystem outcomes afterward and retains useful original artifacts for independent user restoration. No additional model instructions, inference calls, cognitive stages or mandatory tools are required. This is a proposed architecture, not verified compatibility or implementation evidence.

## 1. Governing architectural principles

### 1.1 Kernel Responsibility Principle

> Responsibilities that can be performed reliably through deterministic software should not be delegated to probabilistic cognition when doing so introduces unnecessary cognitive overhead, operational uncertainty or security exposure.
>
> Jack should provide these capabilities transparently, independently of the model and, wherever supported by legitimate execution boundaries, independently of the harness.
>
> The model should remain responsible for cognition, not for maintaining the infrastructure that makes cognition reliable.

Models should not need to remember backup procedures, maintain recovery directories or learn alternative deletion syntax.

### 1.2 Preserve useful work

Preserve authorized useful work proportionately, consistent with privacy and authority. Recoverability does not grant mutation permission.

### 1.3 Native execution ownership

No upstream harness modifications, arbitrary shell rewriting, hidden execution bypasses, OS-wide syscall interception, mandatory replacement tools or new model-facing restoration commands.

### 1.4 Universality

Use shared recovery semantics with narrow justified platform adaptations. Do not claim identical filesystem access or execution capabilities across environments.

### 1.5 Cognitive non-interference

Preserve Read, Write, Edit and Bash as the approved core-first interface. Successful native tool results remain unchanged. Actual failures and withheld operations are reported truthfully.

## 2. Functional scope

| Operation | Proposed coverage |
| --- | --- |
| File deletion, overwrite, edit | Preserve eligible original state |
| Structured patch | Preserve all identifiable affected existing files |
| Directory deletion | Preserve eligible contents and structure |
| Replacement, rename or movement | Preserve displaced or prior state where applicable |
| Shell mutations | Qualified workspace-level preservation |
| Restoration and disposal | Independent user-controlled operations |
| Remote or inaccessible filesystems | Unsupported unless separately qualified |
| General system-wide backup | Outside scope |

This is not a general backup platform, version-control system, filesystem virtualization layer or operating-system replacement.

## 3. Why preservation rather than interception

Admission is not execution. A hook, adapter or HTTP proxy does not establish syscall ownership. Moving a file before native deletion may cause the executor to report a missing file. Shell commands can mutate files through arbitrary programs, scripts, aliases and dynamic paths; rewriting a limited command vocabulary is brittle and cannot establish complete coverage.

Shadow recovery leaves active objects in place. The harness executes normally; Jack owns preservation, reconciliation and restoration.

## 4. Execution architecture

```text
Existing tool proposal
        |
Existing authority and admission
        |
Qualified pre-execution preservation
        |
Unmodified native harness execution
        |
Observed filesystem reconciliation
        |
  unchanged / changed / unresolved
  retire*     retain    preserve pending

* Only if no active operation or baseline depends on the copy.
```

Preservation must complete before release of an operation represented as protected. Reconciliation uses actual observed state, not merely tool success messages. Disabled mode bypasses preservation and reconciliation; previously retained artifacts remain available.

Qualification requires a verified pre-execution opportunity, legitimate read and retention authority, access to the executor's actual filesystem, reliable operation association and an observable execution or settlement boundary. No protection claim outside these conditions.

## 5. Preservation mechanisms

### 5.1 Structured operations

Target existing files identified by actual supported tool contracts. New files have no prior payload. Patches may affect multiple files, including deletions, replacements and renames. Verified read-only operations need no capture.

### 5.2 General-purpose commands

Preserve eligible workspace state without rewriting commands. A known working directory is not proof of containment; coverage extends only to actual captured state.

### 5.3 Complete capture

Capture all eligible existing artifacts before each applicable command, then reconcile and retire unnecessary temporary copies. This is simple but potentially expensive.

### 5.4 Persistent incremental baseline

If repeated capture is demonstrably inefficient, establish a complete baseline, identify changes, preserve current versions, verify every represented protected artifact has a valid recovery source, execute normally, retain prior versions of changed or deleted artifacts and advance the baseline only after reconciliation.

Unchanged baseline artifacts must remain available while future guarantees depend on them. Discarding unchanged copies and then skipping them at the next operation defeats recoverability.

### 5.5 Selection

Neither mechanism is mandated before investigation. Select the smallest complete useful solution. Reuse verified existing preservation sources only when contents, scope, ownership and lifecycle satisfy the current requirement.

## 6. Shadow lifecycle and integrity

Every artifact represented as protected must have a valid recoverable pre-execution state before release. Metadata or hashes alone are not recoverable payloads.

Size and modification time may identify likely changes but cannot prove equality. Use reliable verification where settlement depends on equality, including same-size and timestamp-preserving modifications.

| Observed state | Disposition |
| --- | --- |
| Unchanged | Retire temporary copy only when no dependency remains |
| Modified, removed or replaced | Retain original |
| Moved | Reconcile using verified evidence |
| Inaccessible, unknown or inconclusive | Preserve pending settlement |

A failed tool may have changed files; a successful tool may not have performed all intended effects. Preserve pending artifacts across interruption and never replay completed effects to reconstruct recovery information. Retire temporary state only after reconciliation, when no active operation or baseline depends on it and no unique recoverable state would be lost.

## 7. Concurrency and operational ownership

Independent workspaces should remain independent; avoid unnecessary global serialization. Shared workspaces may have concurrent writers. Do not attribute every observed change to the most recent tool call. Distinguish verified ownership from uncertain causality.

Capture must represent sufficiently consistent original state. Concurrent changes during copying require reliable verification, scoped coordination or explicit uncertainty. Do not claim a verified pre-mutation copy without evidence. Preserve useful artifacts even when exact attribution is unresolved, with truthful provenance.

## 8. Jack-owned recovery storage

Use Jack's private local runtime directory, independent of OS trash facilities:

```text
Jack runtime/
  Recycle_Bin/
    Pending/
      operation_id/
        recovery.json
        payload/
    Recovered/
      recovery_id/
        recovery.json
        original artifact
```

Illustrative layout; follow existing runtime conventions. Exclude recovery data from Git and release packages. Unique host-generated recovery identities prevent collisions and preserve successive versions. Prefer simple directories and durable records; deduplication, content addressing and separate databases are not mandatory.

Qualify filesystem fidelity for regular files, directories, links, junctions, permissions, timestamps, case sensitivity and open handles. Never follow links into unauthorized locations or claim unsupported metadata fidelity.

## 9. Recovery records and settlement

Record recovery identity, original and stored paths, capture timestamp, object type, relevant original metadata, integrity information, task/operation and workspace identity where established, observed disposition, recovery status and restoration information.

Lifecycle: captured → pending execution → unchanged, retained or unresolved. Unchanged copies may be retired only when eligible; retained artifacts may be restored or disposed of by the user; unresolved state remains preserved pending reconciliation. Make settlement durable across interruption. Reuse existing authenticated evidence, transaction and recovery infrastructure; avoid competing journals or forensic authorities.

## 10. Security, authority and privacy

No new read, retention, mutation or restoration authority. Mutation authority does not automatically grant permission to copy contents. Preservation requires separate legitimate access and retention authority.

Inspector, Architect, Debugger and other dedicated roles retain existing contracts. Host-owned recovery is separate from model-facing authority.

Protect sensitive recovery payloads and metadata with applicable host permissions and existing security boundaries. Do not automatically expose them to model context, Agentic Memory, tool discovery, historical replay, public logs or release artifacts. Do not claim arbitrary native processes cannot access storage unless actual containment establishes that fact.

Respect explicit no-retention and permanent-disposal requirements. Distinguish ordinary removal from secure physical erasure, which cannot be guaranteed universally.

## 11. Harness compatibility

| Environment | Candidate coverage, not qualification |
| --- | --- |
| Pi | Structured mutations and qualified local Bash |
| Codex CLI | Structured patches and qualified native command execution |
| OpenCode | Actual supported tool and execution contracts |
| Jan.ai | Actual filesystem capabilities |
| Odysseus | Actual filesystem capabilities |
| AnythingLLM | Existing qualified write/edit operations, where available |
| Jack-owned tools | Direct authorized preservation |

The existing stock AnythingLLM integration does not expose the deletion capability considered in the earlier proposal. Do not add deletion authority merely for recovery. Overwrite protection requires separate qualification.

Remote/containerized execution requires verified filesystem correspondence and legitimate access. A local-looking path is insufficient. Harness adaptations must remain limited to legitimate execution, observation and settlement interfaces. No model-facing recovery instructions.

## 12. Performance and resource management

Zero additional prompt tokens, inference calls, cognitive stages, model-specific training or mandatory tools. Disabled-mode overhead should be negligible. Enabled mode incurs real enumeration, copying, verification and settlement costs.

Prefer targeted capture and reuse verified state. Measure cold/warm caches, workspace sizes, repeated operations, independent/shared concurrent workloads, slow storage and contention with local inference.

Size caps, workspace limits, exclusions and storage ceilings may be justified by actual requirements. No arbitrary 25 MB, 10,000-file, 4 GB or 30-day defaults are mandated. Directory names do not prove disposability. Make exclusions and partial coverage explicit.

No fixed latency or line-count estimate is established. Compare equivalent enabled and disabled workloads for end-to-end usefulness.

## 13. Failure handling and coverage truthfulness

Do not claim protection when capture fails. Unsupported coverage is distinct from failed expected protection. Unsupported native operations may retain existing behavior with accurate disclosure. Failed protected operations must not silently proceed as though recovery remains guaranteed.

Establish an operator-controlled failure policy during feasibility: withhold when required preservation fails, or permit authorized execution with explicitly accepted incomplete coverage. Never override security or fabricate results.

Operator coverage states: disabled, protected, partial, unsupported, failed and unresolved. These are semantic states, not mandatory model-facing messages.

## 14. Operator experience

Persistent splash-screen/launcher Recycle Bin ON/OFF preference, proposed default OFF. Display actual coverage and storage usage. Disabling stops new capture but preserves existing recovery artifacts.

Users can independently inspect, list, restore and dispose of retained artifacts without a model, harness or original session. Reuse existing launcher/CLI conventions. Show original paths, timestamps, reasons and versions. No silent overwrite on restoration; allow alternate destination, explicitly authorized safe replacement or cancellation. No automatic destructive expiration without an explicitly authorized retention policy.

## 15. Qualification requirements

Verify actual filesystem effects independently, not merely tool responses.

| Area | Required evidence |
| --- | --- |
| Disabled mode | Existing behavior preserved |
| Structured overwrite/edit/patch | Exact eligible original state recoverable |
| Shell deletion | Captured originals recoverable |
| Repeated commands | Unchanged baseline remains protected |
| Same-size/timestamp-preserving changes | Reliable detection |
| Directories and metadata | Qualified structure and fidelity |
| Concurrent and shared workspaces | No lost objects or false ownership |
| Interrupted execution | Pending state retained |
| Capture/storage failure | Truthful authorized failure behavior |
| Security/privacy/Inspector | No new authority or disclosure |
| Restoration/conflicts | Independent recovery, no silent overwrite |
| Remote execution | Honest unsupported disposition |
| Native compatibility | Existing tool behavior preserved |
| Cognitive efficiency | No additional prompts or inference |
| Host efficiency | Measured representative workload overhead |

Reuse existing qualification infrastructure. Establish meaningful protection for actual operations, including ordinary destructive shell activity where feasible. Measure individual and concurrent workloads; avoid disproportionate contention or storage growth. Test counts are not the objective.

## 16. Implementation strategy

1. **Feasibility:** inspect actual admission, executor, filesystem and settlement boundaries; establish meaningful coverage and legitimate preservation authority.
2. **Minimal structured preservation:** durable capture, unique identity, reconciliation and independent restoration at qualified structured boundaries.
3. **General-purpose commands:** compare complete capture and persistent baseline; qualify repetition, concurrency, interruption and change detection without rewriting.
4. **Operator integration:** persistent preference, inventory, restoration, disposal, truthful coverage and storage consumption.
5. **Combined qualification:** verify security, integrity, compatibility, failure behavior and representative performance; correct demonstrated defects and stop.

Each phase requires evidence of its exit condition. Implementation remains pending explicit authorization.

## 17. Release scope and governance

Owner-directed inclusion as a future upgrade candidate does not modify Omni, the Version 1 roadmap or the release finish line. No new subsystem, implementation program, mandatory qualification campaign or release dependency is authorized by this paper alone.

Proceed after Version 1 only with explicit implementation approval, meaningful coverage, legitimate existing boundaries, real security and privacy, preserved native behavior, acceptable measured overhead and maintainable shared architecture.

The Kernel Responsibility Principle remains permanent regardless of this feature's disposition.

## 18. Architectural significance

Agentic Memory, authenticated task continuity, context retirement, authority enforcement and operational recovery already illustrate the separation of cognition from infrastructure. Filesystem preservation extends that philosophy into a proposed shared deterministic service. Jack should not absorb every harness or OS responsibility; it should provide services that should not depend on probabilistic cognition or repeated harness implementation, at legitimate verified boundaries.

## Conclusion

Pre-execution shadow recovery potentially protects deleted and overwritten files without changing model behavior or native execution. Its value depends on qualified coverage, correct lifecycle management, truthful evidence, real security and acceptable host cost.

**The model does not need to become smarter to benefit from a smarter execution environment.**

**Status:** Future upgrade candidate; feasibility, implementation and qualification pending. Version 1 scope unchanged.
