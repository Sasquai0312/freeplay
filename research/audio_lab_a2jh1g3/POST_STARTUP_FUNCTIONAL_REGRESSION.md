# POST_STARTUP_FUNCTIONAL_REGRESSION — A2J-H1G3

| Suite | Result | Notes |
|---|---|---|
| Production `check_code` / verify static | **PASS** | `verify.py` Result PASS (~14 min static) |
| Production emu_slice | **PASS** | `43/43 passed` |
| Unexpected stock bytes | **0** | |
| Emulator compatibility (cave) | **PASS** | via emu_slice |
| G5C-2 historical | **NOT_TESTED** | harness snap fault `invalid instruction … at 0x387a` with available fixtures |
| Scale/seed suite | **NOT_TESTED** | not executed this phase |
| Seven Genesis labs + eighth | **NOT_TESTED** | UI harness fixture failure (same snap) |
| Native Apply / project Open-Save | **NOT_TESTED** | fixture/harness |
| Hybrid Generate/Regenerate | **NOT_TESTED** | `evidence/generate_smoke.json` fixture error |
| `vdev_mod.py` | **NOT_TESTED** | missing `rebuild/export/functions.tsv` in G6D worktree |
| Cold-start path to main + check | **PASS** | synthetic boot traces |

Musical/feature behavior beyond startup ownership was not regressed via Genesis UI fixtures this phase; production slice emulator suite passed.

## Gates

| Gate | Result |
|---|---|
| HG3-A13 cold-start | **PASS** (boot/check) |
| HG3-A15 musical | **PARTIAL** — emu_slice PASS; Genesis UI suites NOT_TESTED |
