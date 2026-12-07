# Retired reasoning-mode qualification

This opt-in suite contains the original tests for the retired TAS, Deep Reasoning and Ultra reference programs. These are not current launcher selections; some legacy selectors remain reachable. Run from the repository root with the pinned dependencies:

```powershell
.\run-tests.bat legacy_tests
```

Default regression collects `tests/` only. The legacy tests retain their names, content, relative repository depth and intra-suite imports. Direct shared streaming tests remain in the default suite. Legacy qualification is necessary before changing or claiming support for these selectors. No blanket skips or xfails. Original [baseline tree](https://github.com/mlangford75-lgtm/Jack-Kernel/tree/c10325ec3c49f0a78e2522c7c2968a660b79431d/tests).
