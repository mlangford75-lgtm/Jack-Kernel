# Getting Started with Jack Kernel

This quick start describes the experimental candidate when checked out on PR #188; the default clone is Main. Inspector and One-Shot Max require the experimental branch. The [Operation Guide](Documentation/OPERATION_GUIDE.md) covers installation, configuration, runtime lanes, worker orchestration, diagnostics and security.

## Requirements

- Windows 10/11 and Python (qualified Windows baseline: 3.14.6).
- A compatible inference server with a loaded model, such as LM Studio.
- Git to clone the source. Install your chosen harness independently if needed.

See [Compatibility](Documentation/COMPATIBILITY.md) for platform and backend limitations, including scoped POSIX operation.

## Start Jack

```powershell
git clone https://github.com/mlangford75-lgtm/Jack-Kernel.git
cd Jack-Kernel
.\start.bat
```

The launcher bootstraps its repository-local environment on a fresh clone. If incomplete, rerun `.\setup.bat`.

1. **2 — Model Selection:** select the inference server and model.
2. **3 — Agents:** select a cognition program ([profiles](Agents/README.md)); the experimental candidate includes Inspector and One-Shot Max.
3. **4 — Harness Launcher:** select Pi or Codex CLI and an existing workspace, or None for server-only mode.
4. **1 — Start Kernel.**

The experimental interactive launcher preserves normal harness configuration, extensions/plugins, MCP and session history. Only the selected Jack connection is session-local. Isolated worker/test profiles remain explicit and separate. See [Harness Launcher](Harness_Launcher/README.md) for scope.

Preferred inference endpoint: `http://127.0.0.1:8001/v1`. Virtual model: `jack-kernel`. Verify the actual listener and runtime identity if fallback is enabled. The backend's endpoint is distinct; LM Studio defaults to `http://127.0.0.1:1234/v1`.

Select **K — Security Center** to review optional policies. Core protections remain mandatory.

## Developer qualification

```powershell
.\setup.bat
.\run-tests.bat
```

Running tests is not a prerequisite for ordinary use. See [Release Status](Documentation/RELEASE_STATUS.md) for retained-suite qualification and limitations.

[Operation Guide](Documentation/OPERATION_GUIDE.md) · [Troubleshooting](Documentation/TROUBLESHOOTING.md) · [Security Center](docs/security/SECURITY_CENTER_GUIDE.md) · [Harness Launcher](Harness_Launcher/README.md)
