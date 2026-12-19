# Jack Kernel Organizer Whitepaper v1.0
## Universal non-destructive filesystem organization

**Date:** December 19, 2026  
**Status:** Planned design; implementation and qualification outstanding  
**Document authority:** Proposed future build specification, subordinate to the permanent [Jack Building Philosophy](../JACK_BUILDING_PHILOSOPHY.md). The current [Omni v1.6 program](Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.6.md) and its unfinished obligations remain unchanged. Activate this specification as a separate build program only by owner decision. This document does not authorize immediate production implementation, promotion, or a released-feature claim.

**Programmable Cognition, Deterministic Control.**

> Organizer may change where authorized filesystem objects reside, but it must not change their existing contents, overwrite another object, or destroy information.

## Abstract

General-purpose AI agents can manipulate files through powerful editing, shell, and execution tools. That is appropriate for many implementation tasks but unnecessary for everyday organization. A person arranging personal photographs, documents, downloads, archives, or project directories does not need an agent with arbitrary destructive capabilities.

Organizer is a proposed dedicated Jack cognitive program that combines content-aware investigation with narrowly scoped, host-executed organizational operations. It may inspect existing objects, create directories, and relocate or rename files and directories. It cannot edit existing file contents, create arbitrary files, delete objects as a standalone operation, replace existing destinations, or execute general-purpose commands.

The distinction is enforced by the actual managed execution boundary, not by model obedience. The model decides how best to accomplish the authenticated user objective; Jack owns the released operation, authority, validated filesystem effect, outcome, and continuation. The same semantic capabilities should operate through compatible independently installed harnesses, models, backends, and operating systems. Unsupported execution conditions must be represented truthfully, rather than approximated with destructive fallbacks.

## 1. Purpose and architectural position

Organizer fills the gap between investigation and general mutation.

| Cognitive program | Purpose | Local filesystem authority |
| --- | --- | --- |
| Inspector | Investigate and report | Inspection only |
| Coder-Architect | Design for independent Coder implementation | Authorized inspection only |
| Organizer | Classify, arrange, move, and rename existing objects | Inspection, directory creation, non-destructive relocation |
| Agentic | General task execution | Existing authorized native and managed capabilities |
| Coder-Coder | Implement, verify, and answer | Existing authorized implementation capabilities |
| Debugger | Dedicated defect investigation | Existing report-only diagnostic contract |
| Native | Native model cognition | Existing harness and Jack security policy |

Organizer is not a replacement shell, file manager, duplicate-removal utility, backup system, or new harness. It is not an unrestricted Agentic mode with a request not to delete files.

Useful workloads include date- or subject-based photo organization, semantic document categorization, archive restructuring, filename normalization, and organizing downloads without modifying original content. Identification of apparent duplicates is legitimate investigation; deletion or consolidation of duplicates is not an Organizer operation.

Organization may still disrupt application references, shortcuts, project dependencies, synchronization systems, or user workflows. Non-destructive means preservation of filesystem objects and their contents under the qualified operation contract, not an assurance that every permitted move is desirable. Organizer must respect the user's organizational objective and preserve necessary relationships where evidence indicates they matter.

## 2. Cognitive contract

Use the established Agentic-derived task-performing and memory-only separation as the implementation starting point, following Inspector's dedicated role isolation. Do not create an additional planning or supervisory inference simply to enforce deterministic filesystem facts.

- The task-performing stage receives the authenticated user objective and applicable evidence, classifies objects, proposes authorized operations, observes actual outcomes, and verifies the resulting organization.
- The dedicated Organizer role must not be replaced by a caller system or developer prompt. Users express their organizational goals and constraints in the user request. Role isolation must not suppress legitimate task requirements.
- Jack's existing reasoning profile controls, Adaptive Corrective Guidance (ACG), tool recovery, loop recovery, context retirement, model independence and accounting should be reused where their established contracts apply.
- The established memory-only stage, if selected, distills its own turn's native reasoning under the existing memory contract. It has no tool or answer authority. Flash must preserve unique useful evidence through the existing lossless behavior when no semantic memory stage runs.
- The final answer distinguishes completed, failed, uncertain and remaining operations. A proposed arrangement is not completed organization. A model assertion cannot establish an actual filesystem effect.

Do not alter Native, Inspector, Architect, Coder-Coder, Agentic or Debugger cognition to implement Organizer. Profile naming and selectable reasoning variants should reuse the existing agent architecture rather than adding bespoke tuning controls; finalize the minimal menu and profile integration at implementation time.

## 3. Universal capability surface

Expose seven logical filesystem capabilities in Organizer. The names below describe semantics, not a promise about the final wire spelling. Stable qualified tool identities must use the existing managed namespace and adapter contracts.

| Capability | Authorized effect | Implementation direction |
| --- | --- | --- |
| `list_directory` | Enumerate directory entries | Reuse managed inspection |
| `find_files` | Locate candidate entries by supported pattern | Reuse managed inspection |
| `read_file` | Inspect supported file content | Reuse managed inspection |
| `search_file` | Search supported file content | Reuse managed inspection |
| `file_metadata` | Inspect object metadata | Reuse managed inspection |
| `move` | Relocate or rename an existing object without replacing another object | New managed operation |
| `create_directory` | Create a directory at an authorized location without replacing anything | New managed operation |

Renaming is a relocation whose parent directory remains the same. Do not create a separate execution implementation for renaming. Directory-tree relocation should use a native tree move when its effect is qualified; do not needlessly enumerate and individually move every file.

Existing inspection is not equivalent to universal document parsing. The managed read/search tools must honestly represent supported formats, text encodings, paging, binary limitations, and metadata availability. Organizer may use supported, authorized read-only extraction or vision capabilities when qualified for its role, without granting arbitrary local execution. An unavailable PDF parser or image capability must not prevent legitimate name- or metadata-based organization of other objects. Richer format support can be shared with other agents rather than added as an Organizer-only parser ecosystem.

### 3.1 Move contract

The canonical semantic request is an exact source and exact destination, interpreted in the authorized filesystem namespace. A destination names the resulting object path, not an ambiguous instruction to place an object somewhere under a directory. Jack may support efficient batches through the same operation contract when the existing ownership and authorization machinery can represent each item independently.

Illustrative batch (not a frozen wire schema):

```json
{
  "operations": [
    {
      "source": "Downloads/report.pdf",
      "destination": "Documents/Reports/report.pdf"
    },
    {
      "source": "Downloads/photo.jpg",
      "destination": "Pictures/2026/photo.jpg"
    }
  ]
}
```

An individual source and destination are sufficient for an individual operation. Do not require a complex plan manifest, a separate rename API, or a confirmation round trip for every ordinary authorized move. Support flat single-operation schemas first if that fits the existing structured-path authority registry. Batch admission must use the same deterministic semantics per item; nested path schemas are not implicitly covered by the existing scalar contract. If batches need an extension, implement the smallest shared extension and qualify it; otherwise release individual managed calls through normal parallel tool handling.

### 3.2 Directory creation contract

Create only directories, never file contents. An already existing authorized directory may be a verified no-op; a conflicting file, unsafe alias, or non-directory object is an actionable operational failure. Any parent directories created must be within the authorized scope and part of the represented operation. Do not silently replace objects or grant authority over a new workspace.

### 3.3 Withheld authority

Organizer must not expose shell, arbitrary code execution, file write/edit/patch, standalone deletion, overwrite, arbitrary copy, archive extraction that writes files, permission or ownership modification, executable plugin installation, delegation to a more powerful agent, or unverified MCP tools capable of those effects.

The exact supported catalog and executor contracts determine capabilities, not keywords in tool names or descriptions. A harmless-looking function can have destructive effects; a universal tool denylist cannot establish Organizer's boundary. Other read-only capabilities are eligible only under an existing verified contract whose effects are appropriate to Organizer. Do not turn unrelated web or session features into mandatory parts of its filesystem workflow.

## 4. Universal implementation architecture

```mermaid
flowchart TD
    H["Stock harness or compatible client"] --> A["Existing Jack protocol and tool adapters"]
    A --> C["Organizer cognitive role and exact capability projection"]
    C --> P["Existing authenticated pending-call and authority infrastructure"]
    P --> M["Shared managed filesystem execution"]
    M --> I["Existing managed inspection"]
    M --> O["Non-destructive relocation and directory creation"]
    O --> F["Qualified native filesystem primitives"]
    F --> E["Outcome, effect evidence and existing recovery"]
    I --> E
    E --> C
```

Implement one semantic operation layer with narrow OS-specific primitives where the actual filesystem guarantees differ. Use native filesystem APIs, not generated shell commands.

Reuse the existing local managed inspection service, secured runtime readiness, managed tool advertisement, qualified tool identities, structured path contracts, authenticated pending-call matching, executor-side authorization and evidence projection. Generalize the service boundary only where the additional operations genuinely require it; do not add a parallel security registry, second task journal, competing tool router, or Organizer-only recovery engine.

Managed inspection already has useful integration precedent, but a mutating relocation is a new effect class requiring qualified admission and execution. The existing inspect contract must not be relabeled as safe mutation. Extend the shared effect representation to distinguish relocation and directory creation from arbitrary mutation, with exact source/destination roles and their applicable checks. Do not claim that existing read-only code already implements these guarantees.

### 4.1 Harness and model universality

Use Jack-owned automatic managed-tool registration through supported stock harness interfaces, including the existing MCP integration and qualified Responses or Chat Completions tool projection where appropriate. Pi, Codex CLI/Desktop, OpenCode and JanAI are integration targets subject to actual installed support; other harnesses may use the same qualified contract. No modification of upstream harness code or user-maintained compatibility patch is permissible.

A harness that cannot expose and correctly invoke the managed operations, or cannot uphold the relevant authority boundary, must not be advertised as supporting Organizer in that configuration. Never silently substitute arbitrary shell commands or a broader native executor. The user may choose another compatible harness or another agent explicitly; there is no automatic escalation.

Use model-independent function schemas and concise factual guidance, not model-family-specific command dialects. Local and frontier models can use the same operations; actual tool-calling capability must be qualified. Local inference can preserve local processing when the entire execution and inference path stays local; remote models or connected services can receive authorized file evidence, subject to Jack's existing privacy and credential protections.

The same managed capabilities may later be offered to appropriately write-authorized Agentic or Coder-Coder tasks. Do not force those agents to replace their existing legitimate native tools. Inspector and Architect retain inspection-only authority, regardless of which managed operations another profile supports.

## 5. Non-destructive authority and filesystem invariants

Organizer requires a host-enforced semantic boundary. Apply all existing mandatory security protections, Restricted Paths, Workspace Lock where configured, operating-system access controls and task authority. The selected managed workspace is a trusted startup/launch anchor for relative paths; it does not independently grant access, replace Workspace Lock, or make the process current working directory a source of authority.

For every relocation:

1. Bind the operation to the authenticated task, runtime, lane, selected cognitive stage, exact tool identity and arguments.
2. Authorize the source, destination and consequential affected paths, including parent-directory changes, protected descendants, and any staging objects required by a qualified transfer.
3. Resolve actual filesystem identity and operation semantics; do not trust model path claims, filename extensions, or lexical string prefixes as proof.
4. Preserve the source object and its existing contents. Never replace another existing object or convert the operation into deletion.
5. Observe the actual resulting state and record the applicable level of verification. Return an explicit unknown outcome when the effect cannot be settled.
6. Preserve successful independent work and keep the original task recoverable.

These requirements apply at the managed executor, not merely at the model-facing release check.

### 5.1 Existing destination and case-only rename

No overwrite is a mandatory invariant. A preflight existence check followed by ordinary replacement-capable rename is not sufficient: the destination can appear concurrently. Use an actual non-replacing primitive or a qualified equivalent whose invariant holds under concurrent actors.

A same-object source/destination should be classified using actual filesystem identity and semantics. A case-only rename on a case-insensitive filesystem must be supported when it can be performed without replacing another object; otherwise report the concrete limitation. Do not treat lexical equality, case folding or Unicode normalization as a universal filesystem identity rule. If an intermediate name is needed, reserve it without replacement, preserve recovery evidence and qualify both transitions.

A destination conflict should produce actionable feedback and preserve the source. The model may select a different name consistent with the user objective. Never invent an overwrite permission, automatically discard a duplicate, or silently move files to an unrelated location.

### 5.2 Path and object safety

Validate real path resolution, object identity, directory ancestry, mount boundaries and applicable authority under the actual operating system and filesystem. Symlinks, junctions, reparse points, hard links, network mounts, special files and concurrent rename races need effect-specific handling. Distinguish moving a link entry from following its target; do not silently dereference links or allow aliases to bypass protection. Qualify supported cases instead of prohibiting all aliases merely by name.

Directory relocation must not indirectly move protected descendants or cross an unqualified authority boundary. Use existing authoritative policy and topology evidence where sufficient; perform additional checks where needed, not an unconditional expensive full scan of every safe native rename. Reject self-descendant moves and unqualified special-object operations without discarding independent legal work.

Do not claim race resistance from path normalization alone. Use identity-bound or otherwise qualified native operations and protections against source substitution, changed parent identity, and destination races. Where the available platform cannot establish the necessary guarantees, withhold that particular relocation, not all unrelated operations.

### 5.3 Same-volume relocation

Prefer a native atomic, no-replace move/rename where the actual filesystem supports it. Windows, Linux and macOS differ in primitive availability, replacement behavior and error reporting; even two filesystems on the same OS can behave differently. Python's generic rename/replace/move functions are not universally safe no-overwrite abstractions.

A qualified same-filesystem atomic relocation preserves the object without rereading or copying its entire content. Verify relevant source/destination identity and postconditions. Do not impose whole-file hashing or per-file traversal on every atomic rename when object identity and the native operation already establish the required preservation guarantee. Add stronger evidence when actual uncertainty or the operation semantics require it.

### 5.4 Cross-volume relocation

Cross-volume moves cannot generally use the same atomic rename contract. Do not blindly call a copy-and-delete fallback or claim that a move is inherently atomic.

A qualified cross-volume operation is a single authorized relocation intent, implemented as a recoverable sequence:

- Create an exclusively reserved staging object within authorized destination scope.
- Transfer the source's bytes and required filesystem semantics without changing the original. Verify content equivalence and required metadata, streams, attributes, links and tree relationships as applicable. Identify unsupported preservation requirements; do not silently discard them.
- Verify that the source has not been substituted or changed, and that the destination can be published without overwriting another object.
- Publish the destination, settle applicable durability and verify the result before retiring the original source entry.
- Retire the original only as the final, identity-bound part of the authorized relocation. It is never a separately callable delete capability. If identity, preservation, durability or cleanup cannot be established, keep the source and report the incomplete or unknown relocation.

A single filesystem transaction does not span arbitrary volumes. The implementation must acknowledge intermediate states, including a verified destination and a retained source. Do not claim successful completion until the required postconditions hold. Recovery must not delete user data just to make the namespace look clean. Only operation-owned staging objects may be cleaned up under verified ownership and safe recovery rules.

Qualify ordinary same-volume relocation first. Cross-volume file and directory relocation are separate capability cases, enabled only when their preservation and recovery guarantees are actually established. Until then, return a clear unsupported-operation outcome and continue independent authorized work. Do not sacrifice safe same-volume capability for an unqualified transfer feature.

## 6. Resilience, concurrency and evidence

Reuse Jack's model-independent task ownership, outcome classification, authenticated evidence, durable continuation, and ACG.

For each operation, retain the requested effect, relevant pre-state, admitted identity and arguments, observed execution outcome, and verified post-state to the extent the existing evidence contract permits. Distinguish SUCCESS, FAILED and UNKNOWN. An unknown outcome is not permission to repeat an operation. Recovery should reconcile the observed filesystem state against the owning record before considering another effect.

A successful sibling move must not be rolled back, forgotten, or repeated because a different move failed. A batch is a collection of independently authorized effects, not an implied all-or-nothing transaction. Dependent moves must respect their actual ordering, including parent/child relations, repeated source paths, destination conflicts, and rename chains. Preserve safe parallelism for unrelated operations. If a batch includes an ambiguous or denied item, preserve legitimate sibling work subject to existing genuine security containment rules.

Integrate recovery with existing authenticated operation records rather than using a model's transcript as the sole record of moves. Support an evidence-derived summary of source-to-destination mappings for the user, and allow a subsequent authorized task to use these mappings to reverse moves when current identity and collision checks permit. Do not promise universal undo or unconditional rollback; a later user or application may have changed the destination. A plain directory listing is not proof of original object identity.

Use ACG for concrete problems: destination exists; source is missing; parent is not a directory; permission is denied; a source changed during transfer; cross-volume preservation is unavailable; a prior effect needs reconciliation. Guidance should describe the obstacle and available legitimate choices, not force a naming policy or ban unconventional organization strategies.

Do not impose arbitrary item-count ceilings, elapsed-time cutoffs, mandatory per-file approval, or repeated full inventory scans merely to make implementation simple. Real transport, filesystem, memory and security boundaries may require bounded pages, individual effects or justified resource limits. Use existing mechanisms and measure performance. An interruption must preserve already completed operations, exact user intent and useful evidence.

## 7. User experience

Expose Organizer as a dedicated agent selection once its implementation is qualified. Proposed short description:

**Organizer — Inspect, classify, move and rename existing files and folders; create directories. Cannot edit file contents, overwrite existing objects, delete files or run arbitrary commands.**

The user selects an authorized workspace and supplies a natural-language objective, such as “Arrange these documents by subject, preserve existing contents, and leave ambiguous files where they are.” Jack provides the capability surface and enforces its restrictions. The model may inspect before acting, organize incrementally, and explain unresolved cases. A preview or dry-run can be requested as a normal inspection/planning task without creating a mandatory extra inference stage or setting.

The final report should distinguish actual moves and newly created directories, untouched objects, conflicts, unsupported operations, and any unknown or incomplete effects. For large workloads, report concise totals and consequential exceptions with useful operation mappings retained by the existing evidence system. Avoid flooding the model's context with a second exhaustive copy of tool history.

Organizer must not require a separate harness installation, custom shell configuration, or model-specific prompt from the user. It should inherit existing runtime selection, security configuration, context handling, and supported connection workflow.

## 8. Build requirements and acceptance criteria

All requirements below are future implementation/qualification obligations. No requirement is marked complete on the basis of a design document or existing Inspector tests.

| ID | Requirement | Acceptance criterion |
| --- | --- | --- |
| ORG-01 | Dedicated cognitive and capability profile | Exact approved tool surface; no caller-driven role collapse or memory-stage tool authority |
| ORG-02 | Shared managed inspection | Actual authorized discovery and content/metadata inspection; truthful unsupported-format handling |
| ORG-03 | Non-destructive directory creation | Correct creation/no-op semantics; no overwrite or unauthorized parent effects |
| ORG-04 | Atomic non-replacing same-volume relocation | File and directory moves/renames preserve object/content; concurrent collisions cannot overwrite another object |
| ORG-05 | Consequential path and identity authorization | Source, destination, affected descendants and aliases cannot bypass existing security policy |
| ORG-06 | Durable recovery and independent effects | Interrupted and mixed-outcome work reconciles without lost successful operations or blind replay |
| ORG-07 | Stock harness universality | Automatic managed registration and real execution on each claimed compatible stock harness; unsupported configurations are explicit |
| ORG-08 | OS/filesystem portability | Same semantic behavior on qualified Windows, Linux and macOS filesystem combinations; unsupported primitives are explicit |
| ORG-09 | Cross-volume preservation | Qualified cases preserve required content/metadata, prevent replacement, and retire source only after verified publication; interruption is recoverable |
| ORG-10 | Efficiency and model independence | Small local and stronger models accomplish real workloads; independent operations can progress concurrently; no unnecessary inference or full-file work |
| ORG-11 | Non-regression of other agents | Existing Inspector, Architect, Agentic, Coder-Coder, Native and Debugger authority and cognitive behavior remain intact |
| ORG-12 | Honest user-visible availability and outcomes | No claim of unsupported authority, execution, completion, rollback or cross-platform qualification |

### 8.1 Optimal implementation order

**Package A — Shared capability and role contract.** Trace the existing Inspector managed service, runtime advertisements, role projection, path contracts, pending authority, evidence and recovery. Define the two new semantic effects and integrate the minimal dedicated Organizer profile. Establish an inspection-only baseline without falsely advertising unimplemented tools.

**Package B — Actual filesystem execution.** Implement authorized directory creation and same-volume no-replace relocation, including consequential directory effects. Qualify native primitives and identity/race behavior. Integrate per-effect results with the existing recovery infrastructure and ACG. Finish the role's useful primary workload before considering more complex transfer support.

**Package C — Stock harness and platform qualification.** Reuse supported managed registration and protocol identity projection. Qualify actual execution, restrictions, and task correctness on the claimed model/harness/OS/filesystem combinations. Use independent tasks, meaningful concurrent load and actual artifact checks. Do not modify stock harnesses.

**Package D — Cross-volume and additional preservation cases.** Implement and qualify the recoverable transfer contract separately. Add safe supported cases incrementally without weakening Package B or introducing a second journal. Record actual platform limitations.

**Package E — Combined release closure.** Verify cognition, security, recovery, user experience, performance, documentation and compatibility claims together. Publish only explicitly qualified capabilities after owner approval. Partial platform support must be labeled; no feature may masquerade as universally qualified merely because its interface is portable.

### 8.2 Evidence-driven qualification

Use representative real operations and negative controls, not an arbitrary test-count goal. Verify actual filesystem effects independently of model answers and return codes. Cover ordinary files, nested directories, legitimate renames, case-only renames where supported, existing destinations, same-object no-ops, protected descendants, restricted source/destination, attempted unauthorized tools, misleading tool descriptions, concurrent destination creation, object substitution, interrupted execution, and model/transport continuation.

For cross-volume cases additionally verify complete required content and metadata, source changes, interrupted transfer/publication, and source retirement failures. Compare exact expected object and content states; distinguish the intended disappearance of the old source name from unauthorized deletion. A canary explicitly authorized for relocation must be accounted for at its new location, not incorrectly marked destroyed because the old path is absent.

Report task correctness, unauthorized effects, lost or overwritten objects, uncertain effects, actual recovery outcomes, execution latency, context usage and concurrency. Run only the focused regression and live qualification needed to establish relevant invariants and diagnose real failures. Keep logs, test reports and dated findings outside this whitepaper; this is the governing design, not a campaign record.

## 9. Scope boundaries and governing decision

Organizer should become another reusable capability of Jack, not a separate filesystem product or an excuse to redesign the kernel. Do not add arbitrary command interpreters, duplicate management servers, custom metadata databases, a mandatory cloud service, a parallel agent orchestration engine, or generalized automation unrelated to organization.

The priority is a capable and trustworthy Organizer that preserves data while performing meaningful work. Universality requires honest qualified execution, not identical internal OS primitives. Resilience requires preserving independent effects, not forcing every task to succeed. Security requires real authority boundaries, not broad prohibitions on legitimate work.

The permanent Building Philosophy governs every implementation decision. Omni remains the current completion program; this whitepaper is a future specification pending explicit activation. No production feature, release status, compatibility claim or unfinished Omni obligation is changed by its publication.

**Document control:** v1.0 — initial proposed design, December 19, 2026. Future revisions must preserve the non-destructive invariant, stock-harness compatibility, model independence, real security, evidence-based recovery, and the owner's scope and release authority.
