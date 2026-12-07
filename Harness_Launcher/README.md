# Harness Launcher

Jack connects independently installed harnesses through supported interfaces. A harness is not a Jack cognitive program.

## Current connections

| Harness | Operating guide | Scope |
| --- | --- | --- |
| Pi | [Pi integration](../Pi/README.md) | Portable integration and authenticated worker control |
| Codex CLI | [Codex CLI integration](../Codex/README.md) | Opt-in Responses inference; stock native execution remains harness-owned |

Codex Desktop and other detected harnesses are not qualified as Jack integrations.

In Jack, select **4 — Harness Launcher**, select the harness, then an existing workspace, and select **1 — Start Kernel**. On Windows the harness opens in a separate PowerShell console. Select None for server-only operation. Refer to [Getting Started](../GETTING_STARTED.md) and [Current Security Status](../CURRENT_SECURITY_STATUS.md).

## Repository organization

The intended layout places Pi and Codex under this section, not as independent product areas:

```text
Harness_Launcher/
  Pi/
  Codex/
```

The physical implementation relocation is deferred until the launcher, PowerShell scripts, Python imports, CI, test fixtures and relative links are migrated together. The existing root Pi and Codex directories remain the qualified implementation locations in this documentation-only change. Do not copy or run two versions of an adapter.
