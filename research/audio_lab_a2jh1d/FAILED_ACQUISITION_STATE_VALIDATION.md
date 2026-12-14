# Failed acquisition state

A rejected preflight returns 0 from `a2jh1_read_rhythm` before `fw_file_open`. `genesis_audio_load` has already retired the snapshot, so the phase is `GA_CANCELLED` and the record is not published. `generate_audio` calls `invalidate` and sets `ST_ERR`. The visible text is the existing "No record" status.

UI rows are button presses. The 592-byte rejection in HD3, HD4, and HD8 forces `genesis_heap_fits(592)` to return 0. That injection is not heap exhaustion. HD2 and HD6 are direct calls and were restored before any click.

| Check | HD3 injected refusal | HD4 with confirmation pending | HD8 second refusal |
|---|---|---|---|
| File opens | 0 | 0 | 0 |
| FIL allocations | 0 | 0 | 0 |
| FIL frees | 0 | 0 | 0 |
| Phase | `CANCELLED` | `CANCELLED` | `CANCELLED` |
| Preview valid | 0 | 0 | 0 |
| Live events | 0 | 0 | 0 |
| Destination hash | 0 | 0 | 0 |
| Confirmation | 0, after it had been 1 | 0 | 0 |
| Recovery | 0 | 0 | 0 |
| Native pattern | still empty | step 2, note 40, velocity 20, duration 10 | unchanged |

HD4 entered `ST_CONFIRM` with `confirm_replace` 1 while step 2 was occupied. The refusal cleared the confirmation and the hash. The following Apply left that step as it was. The generated notes were not written.

HD5 armed the same injection while recovery was already 1. The button handler returned "Recovery required" before `generate_audio`. The 592-byte inspection was not called. Recovery stayed 1. The 7 steps left by the fail-7 path stayed in place. Apply while locked also left them in place.
