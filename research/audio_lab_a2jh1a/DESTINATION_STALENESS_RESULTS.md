# Destination staleness

Apply was the Bottom button. The destination was changed with the stock step setters, or, for the pattern word, by a fixture write of the playing-pattern field. Those writes are not Apply. The hash helper was not called from the harness. The preflight inside Bottom is what ran.

The track was internal 8. The pattern id at preview time was 0. A successful Apply sets `applied` to 1. Every stale Bottom left `applied` at 0, cleared `prev.valid`, and left the mutated destination in place.

| Mutation | What changed | After Bottom |
|---|---|---|
| Note | step 0 note set to 50 while the step was off | no preview notes written; preview cleared |
| Velocity | step 1 velocity set to 40 | the next preview's destination hash changed (`1338032867` instead of `882377695`); Apply wrote no notes |
| Duration | step 3 duration set to 15 | hash at the next preview was `2412394681`; Apply wrote no notes |
| Activation | step 5 turned on, note 42, velocity 30, duration 20 | after Bottom, step 5 was still 42/30/20 |
| Pattern | playing-pattern word set from 0 to 1 | step 5 unchanged; `applied` stayed 0; pattern id stayed 1 |
| Track knob | internal track moved from 8 to 9 | the knob itself clears the preview and shrinks the phrase to that track's length (16). Bottom then says "Generate first". Step 5 on track 8 was unchanged |

The pattern control is swallowed while Genesis is open, so the pattern case is a write of the field `pattern_now` reads, followed by the real Bottom preflight. The track case is the real Track parameter. That parameter retires the preview before Apply, which is why the preflight's track comparison is not the path that ran.

Empty-only on an occupied step is a separate protection and is in the Apply readback. The first Bottom on a destination that already had step 2 occupied entered confirmation (`Replace?`) and did not write. The pattern bytes stayed at note 40 until the confirming Bottom.
