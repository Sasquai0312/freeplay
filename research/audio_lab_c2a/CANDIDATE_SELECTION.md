# C2-A WP3: candidate selection

## Rule (from brief)

Select **c2noj** only if it achieves equivalent or stronger verified safety and behavioural coverage without unresolved regressions. Otherwise select **c2noj_keep** if reproduced. Capacity is subordinate to safety.

## Evidence summary

| Gate | c2noj | c2noj_keep |
|---|---|---|
| Clean rebuild size / hash | 62 984 / `85611cd2…` | 63 056 / `4485aa14…` |
| tbb/tbh | 0 | 0 |
| Production `check_code` | 0 errors | 0 errors |
| emu_slice | 43/43 | 43/43 |
| Apply hard (6 cases → 49 checks) | **49/49** (new) | **49/49** (C2-A re-run) |
| Native Apply full (27 cases → 263 checks) | **261/263** (2 FAIL) | **263/263** (2027s) |

## c2noj full-suite failures

Both failures are in `failed_analysis`:

1. Source invalidated during analysis — expected mid-run `RUN→ERR`; observed analysis already at `PREV`/`CFG` (completed before invalidation window).
2. Empty pool slot read failure — expected `ERR` UI; observed wrong state/labels.

Root cause (harness/static): under irint without `gc_keep`, `genesis_audio_step` is not a named symbol (absent from map/`nm`), so the Apply pacer hook cannot attach. Analysis finishes in one burst; mid-analysis fault injection races and fails the check. This is an **unresolved behavioural-coverage regression** relative to the keep candidate, not a capacity virtue.

## Selection

**Selected baseline: `c2noj_keep`**

- Same compiler flag story (irint + global `-fno-jump-tables`).
- Retains named Audio Lab symbols (+72 B) so offline Apply / future harness binding remain valid.
- Margin **+432 B** still far above C1’s +20 B.
- c2noj remains documented as a smaller binary that does **not** clear the full Apply gate under the current harness.

## Non-adoption note

Selection establishes the **offline development baseline** only. No production release, packaging, flash, main merge, A2J, or P2 activation.
