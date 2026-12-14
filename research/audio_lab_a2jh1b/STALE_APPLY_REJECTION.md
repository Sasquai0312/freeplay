# Stale Apply rejection

After each failed acquisition the harness pressed Bottom, the existing Apply control. It did not call `do_apply` or the native writer directly. Evidence is `evidence/matrix.json` and `evidence/confirmfail.json`.

## After each supported failure

For HB1 through HB12, Bottom ran while the UI was `ST_ERR`. Opens stayed 0. The destination before and after Bottom was empty. `prev.valid` stayed 0, `n_ev` stayed 0, `confirm_replace` stayed 0, the destination hash stayed 0, and `recovery` stayed 0. The Apply caption was not shown. The visible status was `ERR`.

`prev.event_count` stayed 7 and the event words stayed in memory. They are not eligible: Bottom applies only from `ST_PREV` with `prev.valid` and `n_ev`, or from `ST_CONFIRM` with `confirm_replace`. The Apply preflight also rejects a clear flag or a zero count. HB1's leftover bytes begin `c00300003c7f0000`, which is tick 960, note 60, velocity 127, the first reference event. The flag and the live count are 0.

## Pending replacement confirmation

`confirmfail` is a separate UI session. Step 2 was occupied with note 40, velocity 20, duration 10 before Generate, so the preview hash matches that destination. The hash read back is 2790610664, the same occupied-destination hash recorded in A2J-H1A.

| Step | State | `prev.valid` | `n_ev` | `confirm_replace` | Destination hash | Destination | Recovery |
|---|---|---|---|---|---|---|---|
| Generate | `ST_PREV` | 1 | 7 | 0 | 2790610664 | step 2 note 40 | 0 |
| Bottom | `ST_CONFIRM` | 1 | 7 | 1 | 2790610664 | unchanged | 0 |
| Failed missing record | `ST_ERR` | 0 | 0 | 0 | 0 | unchanged | 0 |
| Bottom again | `ST_ERR` | 0 | 0 | 0 | 0 | note 40, velocity 20, duration 10 | 0 |

The confirmation caption was `Apply=replace  Back=cancel`. The failed Click showed `ERR`. The second Bottom did not replace the step with the preview's note 60. No file was opened on either Bottom. The snapshot phase after the failure was `GA_CANCELLED`.

A first attempt that occupied the step after the preview had been built was rejected by the existing destination-hash check instead of entering confirmation. That is staleness protection, not this correction. The session above is the one that actually held a pending confirmation.
