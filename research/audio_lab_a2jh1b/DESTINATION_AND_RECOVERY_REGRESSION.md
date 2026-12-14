# Destination staleness and recovery

These sessions use the corrected image. Generate and Apply are button presses. Destination mutations and the pattern-id poke are the same fixture writes used in A2J-H1A, followed by the real Bottom control. Fail-4 and Fail-7 are the existing one-shot `diag_fail_at` values. Evidence: `evidence/stale.json`, `evidence/recovery.json`.

## Staleness

Each case rebuilds the preview, then changes the destination, then presses Bottom.

| Case | Preview hash after the following Generate | `applied` | Destination after Bottom |
|---|---|---|---|
| Note on an off step | 882377695 at the Generate before the poke; the next Generate, after the poke, is the velocity row | 0 | empty; the seven preview steps were not turned on |
| Velocity on an off step | 1338032867 | 0 | empty |
| Duration on an off step | 2412394681 | 0 | empty |
| Activation of step 5 | 222247198 | 0 | step 5 stays note 42, velocity 30, duration 20 |
| Pattern id | 3117964987 | 0 | step 5 unchanged |
| Track knob | preview cleared by the knob | 0 | caption `Generate first`; step 5 unchanged |

The velocity and duration hashes match the A2J-H1A readback. Bottom clears the preview binding (`dest_fp_hash` 0, `prev.valid` 0) and does not write. The snapshot stays `GA_DONE` because a stale Apply is not an acquisition failure.

## Fail-4

Bottom with `diag_fail_at` 4 restores the destination. It was empty before and empty after. `prev.valid` stays 1, `n_ev` stays 7, `recovery` stays 0, and the caption is still `Bottom: Apply`. The snapshot stays `GA_DONE`.

## Fail-7

Bottom with `diag_fail_at` 7 commits the seven notes, duration 30, notes 60, velocities 127 then 126, chord 0. `recovery` becomes 1. `prev.valid` becomes 0. The caption is `LOCK`.

| Later control | Opens | `recovery` | Destination | Status |
|---|---|---|---|---|
| Bottom | 0 | 1 | the seven notes, unchanged | `LOCK` |
| Generate | 0 | 1 | unchanged | `Recovery required` |
| Generate after the good record is written back | 0 | 1 | unchanged | `Recovery required` |
| Shift+Back | 0 | 1 | unchanged | `LOCK` |

The locked Generate returns in the button handler before `do_generate`, so the new failure-path `invalidate` does not run and does not clear the lock. A good record does not clear it either.
