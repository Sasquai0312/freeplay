# HISTORICAL_SUITE_RESULTS — A2J-H1G3A

| Suite | Result | Notes |
|---|---|---|
| emu_slice | **PASS** 43/43 | Corrected PPF; production harness |
| G5C-2 interact boot | **PASS** with matched snap; **FAIL** with historical snap | Fixture class, not expectation change |
| Scale/seed dedicated suite | **NOT_TESTED** | Only UI probe (G3A03 PARTIAL) |
| Native Apply 16/64 | **PASS** | Matched GAR snaps |
| Native Apply 32 | **PARTIAL** | No `s32.gar` historical fixture |
| Destination staleness | **PASS** | G3A12 |
| Eighth-lab (Audio) | **PASS** | G3A04–G3A07 |
| Recovery locking Fail-7 | **PASS** | G3A14 |
| Mod `vdev_mod` | **NOT_TESTED** | Missing `rebuild/export/functions.tsv` in G6D worktree |

Frozen historical expectations were not modified. Hybrid adaptations use existing H1F lifecycle gestures.
