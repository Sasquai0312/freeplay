# Recovery lock

The injection is the existing `diag_fail_at` byte, one shot, the same poke the production UI already exposes. The recovery contract was not edited.

## Failed write that restore can undo

`diag_fail_at = 4` (after the first native write) on a valid preview of an empty 64-step track.

Bottom returned to the preview. `recovery` stayed 0. `prev.valid` stayed 1. The seven events were still in the preview. The destination was empty again: the partial write was restored. `applied` stayed 0. The on-screen caption was still "Bottom: Apply".

That is the existing contract. A restore that succeeds returns an internal error and does not set the lock.

## Failed restore

`diag_fail_at = 7` (restore skipped after the writes commit) on the next preview.

| Check | Result |
|---|---|
| UI | Error, caption `LOCK` |
| `recovery` | 1 |
| Preview | `prev.valid` 0, `n_ev` 0 |
| Destination | the seven notes were committed (note 60, velocities 127 then 126, duration 30, chord 0) |
| Bottom again | still locked, destination unchanged |
| Generate | "Recovery required", file not opened, destination unchanged |
| Generate after the good record was written again | "Recovery required", file not opened, `recovery` still 1 |
| Shift+Back | `recovery` still 1, still in Genesis |

A valid rhythm record did not clear the lock. Generate returns before acquisition while the lock is set, so reloading the record is not available as a bypass. The snapshot happened to remain `GA_DONE` from before the failed Apply. It was not used.

Shift+Back does not clear the lock and does not claim the pattern was restored. The production UI has no unlock on this path. The contract was left as it is.
