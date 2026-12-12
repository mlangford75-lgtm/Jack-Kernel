# Troubleshooting

Preserve useful work. Diagnose actual environment and authority facts before retrying.

| Symptom | Checks |
| --- | --- |
| Startup/import fails | Use repository-local environment; rerun setup.bat if incomplete. |
| Backend unavailable | Verify loaded model, server endpoint and authentication. Jack and backend ports differ; do not forward credentials to another endpoint. |
| Wrong runtime | Verify actual listener and runtime/lane identity. A registry or preferred port alone is not identity. |
| Pi context stale | Update/reload the manual provider extension; see [Pi](../Pi/README.md). |
| Codex tool unavailable | Native sandbox/approval and hosted feature limitations apply; see [Codex](../Codex/README.md). |
| Operation denied | Inspect stage, actual path, workspace and policy. Never bypass a denied target. |
| Tool failure | Distinguish reported outcome from verified effect; correct the operation or choose an authorized method; avoid repeating uncertain effects. |
| Context failure | Check loaded capacity and actual backend error; preserve work. Do not assume rolling support. |
| Worker remains busy | Check run identity and physical settlement before submitting another controlled task. |
| Regression fails | Reproduce pinned revision and environment; see [Release Status](RELEASE_STATUS.md). Stochastic variation is not a deterministic defect. |

Report exact SHA, OS, harness/backend versions, profile, expected and actual behavior, minimal reproduction and redacted evidence. Never disclose credentials or sensitive prompts, files or forensic archives. Use [security reporting](../SECURITY.md) for vulnerabilities.

[Operation Guide](OPERATION_GUIDE.md) · [Security Center](../docs/security/SECURITY_CENTER_GUIDE.md)
