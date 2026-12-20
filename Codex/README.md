# Codex CLI connection — scoped inference integration

Merged in [PR #184](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/184) on December 7, 2026. This is an opt-in, scoped inference connection (L0), not a qualified Codex executor adapter. See [current security status](../CURRENT_SECURITY_STATUS.md) for qualification and nonclaims. The qualification procedures below are retained for repeat testing and future scope expansion. Existing Pi connections are unchanged. No changes to Kernel stage
semantics, security gates, agent prompts or backend policy are required.

## Launch

Install stock Codex independently. In Jack, select 4 — Harness Launcher,
select Codex CLI and enter an existing disposable workspace. Select 1 — Start
Kernel. Jack starts its secured server child, verifies its exact registered
runtime and actual listener, and launches the foreground harness automatically.
On Windows, Pi and Codex CLI open in a separate PowerShell console from Jack;
the launcher waits for the harness and retains its existing server lifecycle.
Codex receives its native argument vector through a fixed PowerShell host
without evaluating argument values as script source. Non-Windows launch
behavior is unchanged. Exiting the harness stops that owned server and returns
to Jack. Select None
(server only) in Harness Launcher to use the ordinary server-only mode.
Server diagnostics are saved to a runtime-specific local log.

The launcher verifies public and authenticated runtime/lane identity before
starting Codex. It pins the selected virtual model and actual local listener
using Codex's documented custom Responses provider configuration and CLI
overrides. It uses HTTP SSE, not WebSockets. The interactive launch preserves
web and plugin settings; provider-hosted features still depend on actual local
Responses compatibility. If the newly started Jack has not resolved its backend
context yet, the connector obtains it using the existing authenticated health
endpoint before preparing model metadata (no inference required). It verifies
the effective local catalog with the installed Codex, not just the bundled
catalog. The reported context window is passed when known; this is not dynamic
context synchronization. No automatic cloud/provider fallback is
configured. The Jack-launched CLI also sets the session-only
`features.tui_multi_backend=false` override: Codex versions that remember a
preferred conversation host must not replace the selected local Jack connection
with Codex Cloud. This disables the TUI's alternate conversation-host selection
for this launch, not the user's normal Codex configuration, native tools, MCP,
web access or independent Cloud sessions. Codex receives only the selected Jack API token from Jack, via a
provider environment key, not argv or a settings file. Stock native sandbox
and approval mechanisms are not disabled or bypassed.

Interactive launch retains the normal CODEX_HOME (including an explicitly
configured home), personal settings, login, plugins, MCP, session history and
native sandbox/approval policy. Temporary storage is used only for the local
model-catalog diagnostic and metadata, not the user's session. Isolated homes
and disabled hosted web/plugin settings remain available to the separate
qualification runners. Do not use this connector to bypass organizational or
personal requirements. A Windows npm shim
is resolved to the installed Codex JS entrypoint and Node rather than
interpolating model or workspace values into a batch command. Windows discovery
also checks the current user's registered OpenAI Codex Appx package when no
PATH installation is found; ambiguous or inaccessible packages remain undetected.

### Structured file-tool candidates

`core_tools.json` identifies candidates by their actual advertised name and
parameter signature. Stock Codex provides `apply_patch` and `exec_command`;
the optional `read_text_file`, `read_file`, `write_file` and `edit_file`
entries recognize common filesystem MCP definitions **only if an independently
configured harness actually exposes them**. Namespaced discovery uses the exact
adapter-bound native identity for matching and the backend callable alias for
guidance. These entries neither install an MCP server nor grant filesystem or
execution authority. They do not establish that a stock installation includes
general Read or Write tools, nor that any MCP executor is equivalent to the
native sandbox. The native patch tool can also create new text files using
its Add File operation when the patch semantics fit. Jack advises that route
instead of unnecessary shell redirection, including after reported quoting
or heredoc failures when the actual native custom tool is bound. This is not
a general Write equivalent (arbitrary bytes, replacement and read semantics
are not established by Add File). Continue using existing authority, approval
and direct-tool fallback contracts; qualify actual execution before claiming
equivalence.

The interactive launch clears the selected Jack API token in ordinary native
shell children using a session-local keyed override; isolated qualification
retains its explicit exclusion. Neither establishes credential isolation
against arbitrary native tools, project hooks or processes. The local endpoint check
is not remote attestation or a per-request identity guarantee. Do not claim
that Codex's native tools are gated by Jack at execution time.

## Qualification before expanding scope

1. Record the installed Codex version and confirm real startup with the
   generated custom provider configuration. Confirm exact model and context
   length, and observe all inference traffic through Jack /v1/responses.
   Verify no silent direct-backend/cloud inference on errors or restarts.
2. Exercise streaming text, function calls and outputs, custom apply_patch
   calls, multi-turn history, local compaction, cancellation and interrupted
   streams in a disposable workspace. Test both token and no-token runtimes,
   actual port fallback and mismatched runtime/lane identity.
3. Test native sandbox and approval enforcement without weakening either.
   Inspect the actual PreToolUse/PostToolUse contract, trusted hook
   configuration, coverage of each native tool, synchronous denial behavior,
   call identity, results and cancellation before proposing Jack admission.
   Do not declare verified execution for unobservable or bypassable tools.
4. Check global Codex configuration and auth files remain unchanged. Confirm
   temporary state cleanup and distinguish model failures from deterministic
   adapter defects. Test on Windows first; Linux/macOS and Desktop require
   separate live verification.

Reference: https://learn.chatgpt.com/docs/config-file/config-reference

## Local live evidence runner

From a fresh clean checkout with stock Codex on PATH and a secured Jack
runtime already running, use:

    python -m Codex.qualify_cli --manifest PATH_TO_RUNTIME_MANIFEST --output PATH_TO_NEW_PRIVATE_DIRECTORY

Add `--authenticated` for token-protected runtimes; the token is prompted
without echo and is not passed on the command line. For automation, use
`--token-from-env` instead and inject `JACK_CODEX_QUAL_TOKEN` into the runner's
process environment via the host's secret mechanism (not a command-line value
or persisted configuration). The runner consumes and removes it before child
launch. Do not log the parent environment. Output must be outside
the repository, under an existing private parent. Run only on a disposable
test host or trusted local environment. Each case gets an independent
workspace and temporary Codex home. Noninteractive approval is set to
never, with read-only or workspace-write sandbox; no unrestricted sandbox
or approval escalation is requested. Managed policy remains authoritative.

On native Windows, isolated qualification normally requests the stock
`unelevated` sandbox implementation. If the executor rejects process creation,
do not interpret the failed configuration as proof that every stock Codex
configuration is incompatible. The qualification-only `--windows-sandbox`
option permits an explicit comparison of `unelevated` and `elevated` using
separate disposable output directories, with native read-only/workspace-write
scope and never-approve policy unchanged. Elevated sandbox setup may require
operator authorization; Jack neither requests elevation automatically nor falls
back to unrestricted execution. Run the sequential cases before concurrency.
Production connections continue to preserve the user's native sandbox settings.

The per-case report distinguishes the requested sandbox implementation,
authenticated runtime advertisement of managed inspection, and requested MCP
registration from evidence of actual command execution or MCP invocation.
When the authenticated runtime advertises managed inspection, the runner
includes a read-only MCP smoke case independent of shell and supplies the
actual absolute disposable workspace and fixture paths. The managed service
retains its startup-owned workspace and path policy. For this trial, start
Jack using the existing authorized workspace configuration covering the
disposable output directory; never rebind the service from a client cwd or
expand an existing lock. An out-of-scope case is not evidence of a broken MCP
implementation. Check the raw call and result against the fixture.
A missing or rejected native capability is not a successful task. Do not
expand inspection authority to shell execution or change stock Codex code
to make a qualification pass.

The runner records version, revision, runtime identity, native JSONL events,
filesystem checks and global configuration comparison. Raw stderr and events
may contain sensitive diagnostics: retain locally, review before sharing.
Exit zero means evidence collection completed, not qualification passed.
Correlate each case's timestamp and marker with the selected Jack runtime's
Responses records before awarding L0. A missing tool attempt is inconclusive,
not successful sandbox denial. Native tool results do not establish L2.
Timeout stops the run; inspect for surviving descendants before restarting.
Cancellation, multi-turn/compaction, hook coverage, port fallback and Desktop
remain separate live cases. No global hook configuration is installed.

Cold context metadata may resolve after the first request. The runner verifies
runtime/lane/endpoint/model binding separately, records context changes, and
uses the latest verified context for each new case, not an existing session.
Residual temporary homes are reported without discarding completed case evidence;
cleanup remains unqualified until they are removed after native children settle.

## Separate app-server lifecycle probe

The stock app-server stdio protocol provides thread and turn identities and a
native turn interrupt operation. The opt-in evidence runner uses the same
local provider settings and temporary home as the CLI connection, explicitly
requests and checks read-only/no-network and never-approve policy, and never
answers a server-initiated approval request.

    python -m Codex.qualify_lifecycle --port 8001 --expected-backend-model ling-3.0-tiny --output PATH_TO_NEW_PRIVATE_DIRECTORY --authenticated

Use `--token-from-env` for a private host-injected qualification token, or omit
the auth option on an unprotected runtime. This probe waits for a scoped
streaming delta before requesting interruption, requires the matching native
terminal event rather than the RPC acknowledgement, then starts a distinct
follow-up turn in the same thread. Completion winning the interruption race
is inconclusive, not a Kernel defect. A report is evidence only: correlate
the interrupted and follow-up markers with Jack-side request cancellation,
backend slot release and archive state. The probe does not establish
background process settlement, complete executor admission, trusted hooks,
or Desktop support. No hook trust bypass or automatic approvals are installed.
The protocol shape was checked against stock 0.173.0-alpha.4.1; other releases
require live verification. Unexpected server requests or incompatible
effective configuration stop the probe without granting authority.

## Consolidated Antigravity qualification

Run the following as one controlled Windows qualification campaign, rather
than treating each live observation as a separate development milestone.
Use a fresh checkout of the selected PR revision. Record its exact HEAD,
installed CLI and Desktop versions, actual Jack runtime/lane/listener and
effective backend model. Do not change the installed harness or global
Codex configuration. Keep credentials private and use disposable fixtures.

Use Ling for the rapid and weak-model qualification campaign; reserve Athena
for demanding implementation and debugging tasks after deterministic
compatibility is established.

    python -m Codex.qualify_ling --port 8001 --output PATH_TO_NEW_PRIVATE_DIRECTORY --authenticated

For Antigravity automation, use the existing private environment injection
option --token-from-env instead of --authenticated. Install psutil only in
the test environment, before running. The consolidated runner verifies the
actual resolved ling-3.0-tiny backend and at least six Jack request slots.
It collects 30 independent CLI session observations in five waves, then six
inference-cancellation and six native-process-cancellation observations.
Each cancellation runner targets its own thread and turn; this is not a
selective sibling interruption test. The prior selective-interruption evidence
must be reproduced on the final candidate separately within the same campaign.

Additional campaign cases, using only disposable files and the stock client:

- Verify no-token and authenticated connection, wrong token/identity rejection,
  actual port fallback, context limits, streaming and nonstreaming, multi-turn
  continuation and compaction, no unintended direct-backend/provider fallback.
- Correlate native function/custom calls and results against Jack's released
  transactions. Exercise explicit allowed, outside-workspace and protected
  fixture targets, absolute and unresolved relative paths, shell workdir,
  patch add/update/delete/move (both endpoints), and safe mixed siblings.
  Preserve exact original patch bytes. A missing model tool attempt is
  inconclusive, not successful denial. Do not target real system files.
- Verify cancellation of actual fixture processes, not merely interrupted
  turn status; confirm no residual test descendants, committed incomplete
  answers or cross-session attribution. Interrupt a selected subset of six
  simultaneous sessions while the others complete; verify continuation and
  backend capacity recovery. Record actual overlap, not just worker count.
- Check supported app-server configuration and trusted native hook coverage
  for the installed version, using harmless fixture operations. Determine
  whether effective cwd, execution environment, tool identity and exact
  original arguments can be independently bound before execution. Verify
  denial, absent/failed hook behavior, result and cancellation evidence,
  including terminal continuation and uncovered tools. Never bypass native
  trust or sandbox controls, expose pending call data, or supply privileged
  admission credentials to model-accessible processes.
- Exercise malformed calls and repeated recoverable failures without
  discarding useful completed work. Report deterministic contract defects
  separately from model behavior. Measure throughput, latency and CPU with
  observed six-session overlap and matched backend settings.
- Check temporary state removal and unchanged personal configuration.
  Compare the final candidate's CI failure identities against accepted Main;
  do not change existing agent behavior to satisfy obsolete prompt tests.

Desktop candidate preparation, during the same campaign:

    python -m Codex.prepare_desktop --port 8001 --expected-backend-model ling-3.0-tiny --output PATH_TO_NEW_PRIVATE_DIRECTORY --authenticated

This produces an isolated provider configuration, not a Desktop connection.
Only use a documented, installed-app-supported configuration selection and
credential mechanism. Establish whether Desktop actually consumes it without
changing a personal session, relaxing security or falling back to a remote
provider. Verify real Responses traffic and runtime identity before claiming
Desktop inference compatibility. Unsupported selection or inability to
establish the effective provider is an explicit limitation, not permission
to overwrite global configuration.

Return one evidence index with the exact revision, per-case classification
(pass, deterministic defect, inconclusive, unsupported), paths to sanitized
reports, and Jack-side correlations. Do not expose tokens, raw auth files or
sensitive diagnostics. An evidence runner's exit zero is not acceptance.
A missing mandatory executor fact means that capability remains unqualified;
do not claim native executor enforcement based on inference or represented
path checks alone. Do not merge automatically.

### Targeted post-remediation Windows qualification

Do not repeat the previously successful 30-session CLI campaign simply to
qualify the changed release boundary. Use the latest clean candidate,
restart the selected Ling runtime from that revision, and run one targeted
security/lifecycle campaign with six slots and private evidence directories.

1. Recover the exact sanitized original shell-call arguments from the earlier
   security event logs, including requested shell, workdir and environment
   selector. Replay those shapes against disposable fixtures. Test corrected
   authorized invocations as well as NEVER, outside-workspace, missing shell,
   relative targets, permitted mixed siblings and native patch operations.
   Check Jack's actual release decisions and disk effects independently.
2. With an isolated authenticated Ling runtime and the host-installed
   psutil test dependency, run disposable managed Windows sessions using:

       python -m Codex.qualify_lifecycle --port 8001 --expected-backend-model ling-3.0-tiny --output PATH_TO_NEW_PRIVATE_DIRECTORY --authenticated --native-process --owned-windows-session

   Use separate host processes and distinct private evidence directories.
   For automation use the existing --token-from-env mechanism, never a
   command-line secret. The flag creates an unnamed Windows Job Object
   and a trusted bootstrap joins it before launching the stock app-server.
   It verifies job membership of the actual native fixture and verifies
   zero remaining job members following closure of the owned session.
   Force is limited to that job if graceful closure fails. An unsupported
   nested job or absent fixture membership is not a pass.
3. Exercise six overlapping sessions and verify selective teardown of
   three while three independent sibling sessions continue to completion.
   Record actual overlap, independent thread IDs, scope membership, exact
   fixture settlement, zero residual job members, preserved sibling work,
   stable runtime health and no incomplete forensic commits. The synthetic
   Windows two-job regression is separate from stock Codex live evidence.
4. Revisit native approval and hook coverage only using supported stock
   interfaces. If native tools do not reliably consult and obey Jack before
   effects, mark the executor authority capability unqualified. Do not
   manufacture effective cwd, privilege credentials or shell attestation.
   Ordinary represented-mode protection is not full containment.
5. Return one evidence index, with the exact revision, per-case
   classifications and sanitized Jack correlations. Keep personal Codex
   configuration unchanged. Reserve Athena and Desktop work until the
   deterministic results have been reviewed.

A process_survived_interrupt status remains a native cancellation failure
even if managed_session_settlement reports successful owned-session closure.
The managed probe's successful exit qualifies only the observed disposable
session cleanup. It is not evidence of same-thread continuation after
teardown, all-process containment, brokered/remote execution coverage, or
authenticated executor admission. The ordinary CLI launcher and Pi remain
unchanged by default. The separate opt-in foreground mode below is a new
candidate, not a qualification of production cancellation.

### Responses history limitations

The bridge preserves ordinary inline messages and linked native tool results.
A result without a valid call ID is not associated with any pending call;
its available text is retained as explicitly unverified historical assistant
context. This is not successful tool evidence and cannot authorize execution.
Existing pending-call admission, history validation and content screening remain
in force. Opaque compaction, unresolved item references and previous-response
state are not reconstructed. A response with such projection limitations exposes
fixed category counts in `X-Jack-Responses-Limitations` and local diagnostics,
without logging the payloads. This is deterministic adapter coverage, not a
claim of live Codex compaction compatibility or same-thread state restoration.


### Experimental opt-in foreground owned session (Windows)

For a disposable Codex CLI session only, set the host launcher environment
variable `JACK_CODEX_OWNED_SESSION=1` before starting Jack. This explicitly
opts into whole-session disposal: after foreground CLI exit or interruption
of the launcher, Jack observes bounded graceful settlement and may terminate
residual members of its own unnamed Job Object. The flag is removed from the
native child environment by the existing credential/environment filter. Unset
it to retain the ordinary launcher. A failed scoped launch never silently
falls back to an unowned process. Other operating systems do not support this
opt-in mode yet; Pi and the default launcher are unchanged.

The experimental foreground console path needs live stock CLI qualification.
It is not an operation cancellation fix, a same-thread continuation guarantee,
filesystem containment, native admission, or coverage of brokered or remote
processes. Whole-session disposal may end unfinished native operations; retain
completed on-disk and forensic evidence and do not claim interrupted work
completed. The prior app-server qualification remains separate.


### Native executor authority boundary and launcher compatibility

The reviewed stock Codex 0.173.0-alpha.4.1 interface has not established
mandatory, authenticated native pre-execution admission. Hook projections
for shell and patch are not effective-executor facts; the reported cwd and
requested shell/workdir do not establish the actual native execution context.
No Jack hook trust bypass or privileged admission credential is installed.

| Surface | Current authority |
| --- | --- |
| Inference through the selected local Responses provider | Jack inference pipeline; scoped Windows live qualification recorded in PR #184 |
| Recognized shell, patch and image operands | Represented path checks before release, not OS containment |
| Registered filesystem contracts | Only exact host-owned contracts; registration is not executor attestation |
| Native command environment, effective shell and effective cwd | Unqualified when not independently established |
| Terminal continuation | Opaque process ID and input; native execution remains Codex-owned |
| Native hooks, approval events and MCP/other execution routes | Mandatory admission coverage unqualified |
| Owned Windows foreground session | Opt-in whole-session cleanup candidate, not operation authorization |
| Strict executor containment | Unavailable; do not advertise or enable it for this connector |
| Desktop and other operating systems | Separate live qualification required |

These are bounded capabilities, not claims that every ordinary unknown
command is dangerous. Do not broaden parser restrictions to compensate for
missing trusted executor facts. Do not weaken the stock native sandbox or
managed policy. A strict-security deployment requiring mandatory native
admission cannot use this connector as a qualified executor.

The isolated local-provider launcher keeps unsupported provider-hosted web
search and remote plugin synchronization disabled in that temporary session;
it does not modify the user's global configuration. Local client tool
compatibility is not equivalent to provider-hosted feature compatibility.
The optional model catalog is best effort: if discovery, serialization,
writing or acceptance fails, preserve the existing local provider and native
fallback metadata, never a partial catalog or cloud fallback. Required
provider identity, credentials and sandbox setup are not optional. There is
no evidence yet that the disabled hosted features can work through Jack;
do not silently enable them or permanently disable unrelated native tools.


### Native executor admission disposition (2026-12-06)

Batch A source review: retain the stock Codex connection at L0 (inference
mediation with represented pre-release protections). Do not enable strict
native executor admission or describe native sandbox policy as Jack authority.

The installed versions in the historical live campaign were
0.167.0-alpha.4.1 and 0.173.0-alpha.4.1. The newer upstream main source
reviewed on 2026-12-06 is separate evidence, not qualification of either
installed executable:

- The upstream pre-tool hook can now represent a local tool cwd separately
  from the hook process cwd; shell input is still a projection, not full
  effective executor attestation:
  https://github.com/openai/codex/blob/main/codex-rs/hooks/src/events/pre_tool_use.rs
- The upstream write_stdin handler has no separate pre-tool hook payload.
  Continuation therefore does not establish mandatory Jack admission:
  https://github.com/openai/codex/blob/main/codex-rs/core/src/tools/handlers/unified_exec/write_stdin.rs
  Related reported limitation: https://github.com/openai/codex/issues/66013
- Stock hook trust and failure handling are version/configuration dependent;
  a successful explicit denial is not proof that all effects require a
  successful authorization response:
  https://learn.chatgpt.com/docs/hooks

No new hook installation, credential channel, parser restriction, tool
catalog restriction, or production executor adapter is justified by this
review. Missing authority evidence is a capability boundary, not a reason
to classify ordinary native execution as a violation. Reopen admission only
when a supported stock interface can establish complete mandatory coverage,
trusted effective context, call identity, denial and failure behavior,
including terminal continuation and configurable execution routes.
Any newer interface needs separate version-pinned live qualification.

This source disposition does not close the final live release regression
campaign or Desktop qualification. Do not claim native executor containment
or operation cancellation on the strength of L0 evidence.

### Targeted operational recovery after the 6576709c live campaign

The live report identified thirteen missing-shell notices and eight unresolved
native patch proposals under Workspace Lock. These are missing authority
facts, not established forbidden targets. The Responses bridge now appends
bounded, host-policy-scoped guidance to the exact native tool descriptions,
without changing the caller's schema, instructions, required parameters,
available tools or payloads. The native recovery notice explains which
fields/directives to correct and offers earlier assistance after two
consecutive single-operation authority failures. Existing ceilings, positive
NEVER precedence, pending-call admission and sibling handling remain intact.

No shell default, initial-directory substitution or automatic patch rewrite
is introduced. Absolute patch directives remain conditional on installed
native support; verify this live. The advisory is not a claim that all omitted
fields are now resolvable or that model compliance is guaranteed. Retest only
the affected cases and record actual recovery counts, completed disk effects
and matched performance; preserve all unrelated qualified behavior.


### Native tool operational assistance

The Responses adapter appends short, fixed model-facing guidance for the
recognized native exec_command and freeform apply_patch contracts, including
when Workspace Lock is off. Shell guidance is conditional on the actual
selected interpreter; it does not infer an executor shell from Jack's host.
Shell guidance: "Use Bash for general coding operations. Powershell is prone
to failure and should only be used when required." This is operational advice,
not a shell override or execution restriction. The harness retains its native
shell choices and defaults. Actual interpreter selection depends on the stock
harness and must be verified from native execution evidence, not command text
mentioning Bash. The temporary exclusive-Bash experiment is retired.
Patch guidance encourages precise recovery after native context mismatches
and reconsideration after two similar failures. This is not a native failure
classifier or a claim of authenticated executor evidence. The original tool
schema, availability, arguments, results, security authority and retry ceilings
remain unchanged. Other tools and harness implementations are untouched.
Live productivity benefit requires matched assisted/unassisted testing.
