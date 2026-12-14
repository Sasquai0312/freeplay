# Successful path

All of these are Genesis button presses on the corrected image, except the tempo float, which is not a Genesis control and is the same fixture poke as A2J-H1A. Evidence: `evidence/happy.json`, `evidence/tempo.json`, `evidence/len16.json`, `evidence/len32.json`, `evidence/occupied.json`, `evidence/shift.json`.

## Same-visit reuse

| Action | Opens | Snapshot | Preview |
|---|---|---|---|
| First Generate, phrase 64, sensitivity 55, tempo 120 | 1 | `GA_DONE` | valid, 7 events, steps 2 4 6 8 10 12 14, note 60, velocities 127 then 126, duration 240, hash 882377695 |
| Second Generate | 0 | `GA_DONE` | the same events |
| Root 67, then Generate | 0 | `GA_DONE` | notes 67 |
| Velocity max 100, then Generate | 0 | `GA_DONE` | every hit velocity 100 |
| Gate 80, then Generate | 0 | `GA_DONE` | duration 384 |
| Gate 25, then Generate | 0 | `GA_DONE` | duration 120 |
| Sample slot +1, then Generate | 0 | `GA_DONE` | events kept; the slot does not reload the record |
| Restore root 60, velocity max 127, gate 50, then Generate | 0 | `GA_DONE` | the reference events again |

Generate does not write the destination. The before and after occupied lists are empty.

Shift+Click after that first Generate opens the file 0 times and republishes the same seven events. A following Click also opens 0 times. Evidence: `evidence/shift.json`.

## Tempo

A tempo poke to 110 leaves the existing snapshot `GA_DONE` and the preview valid. The next Generate, with the exported 110 record on the card, opens the file once and publishes steps 2, 4, 6, 7, 9, 11, 13. A later missing record in that same session clears `prev.valid`. Putting the 120 record back and Generating publishes the reference grid again.

## Native Apply

| Destination | Preview duration | Native duration | Hash | Result |
|---|---|---|---|---|
| Empty 64 | 240 | 30 | 882377695 | seven steps, notes 60, velocities 127 then 126, chord 0 |
| Empty 32 | 240 | 30 | 1041684543 | the same seven steps |
| Empty 16, gate 100 | 480 | 60 | 1813530031 | the same seven steps |
| Occupied step 2 (note 40, velocity 20, duration 10) | 240 | | 2790610664 | first Bottom says `Apply=replace  Back=cancel` and does not write; second Bottom replaces with the preview |

The 64, 32, 16, and occupied hashes match the A2J-H1A readback. Successful Apply clears `prev.valid` and `n_ev` and does not retire the snapshot.

## Exit and reentry

On the 16-step visit, Back from the preview clears `prev.valid` and the destination hash and leaves the snapshot `GA_DONE`. The next Generate does not reopen the file. A second Back leaves Genesis. The tick then sets the snapshot to `GA_CANCELLED` and the preview binding is clear. Reentry Generate opens the file once and builds a valid preview. The pattern written by Apply is still present after leave.

File > Open Project was not reached. After leave, the menu came back into Genesis. Project-transition invalidation stays open.
