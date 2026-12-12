# C2-S WP4: behavioural regression

Image under test for Audio Lab Apply: **c2noj_keep** (irint + global `-fno-jump-tables` + audio `gc_keep`), sha `4485aa14…`.

| Suite | Result | Scope |
|---|---|---|
| Targeted hardening Apply | **49/49 PASS** (915s) | stale note/source/destination, edges, replace, isolation |
| Full Native Apply | **263/263 PASS** (2347s) | A2I frozen matrix including rollover/identity cases |
| emu_slice / menu+Slice | **43/43 PASS** | C1, c2noj, c2noj_keep |
| Production `check_code` | **0 errors** | C1, c2noj, c2noj_keep |

## Executed vs unavailable

| Item | Status |
|---|---|
| Native Apply on primary **c2noj** (no gc_keep) | **NOT_TESTED** — harness requires named `genesis_audio_*` symbols internalized by irint |
| Physical MIDI / device | NOT_TESTED (offline only) |
| Full G5C/G6D Genesis host suites beyond Apply+emu_slice | NOT_RE-RUN this phase (inherited A2I PASS on C1) |
| LFO interactive behavioural suite | NOT_TESTED as a dedicated harness; LFO code covered by link+verify+size |

Logs: `results/apply_hard/`, `results/apply_final/`.
