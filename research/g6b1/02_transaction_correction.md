# Transaction correction

Exact restoration of locked velocity 7600 through `setParam` is not available. The MIDI descriptor clamps parameter 0 to 0..127, and the write lands as 127. Apply therefore refuses that destination before the first native mutation.

## Gate

`region_restorable` runs in `genesis_midi_apply_ex` after the empty-only occupancy check and after `GEN_FAIL_BEFORE_SNAP`, and before the snapshot and `genesis_midi_begin`. The return is `GEN_MIDI_ERR_STATE` (−13).

A step is examined when the apply would change it:

- every event step, occupied or not
- a replace-region step that is on
- a replace-region step that is off and holds a locked chord id other than None

An off step with an unlocked chord, or with locked None, is left alone by replace and is not required to round-trip.

For each examined step the gate reads note, velocity, and duration. `field_round_trips` accepts a value when it is negative (the unlocked sentinel the snapshot already uses) or when it is within the setter's range: note 0..127, velocity 0..127, duration 0..3840. Anything else rejects the whole apply. Chord ids outside 0..20 still fail in the existing read path before this gate.

`do_apply` does not set the recovery lock on −13, does not call `gen_evo_apply_result`, and does not invalidate the preview. The toast is `Can't restore`. Turing's committed phase stays where the preview left it. Markov's pending model is not published by the refused apply. The same `do_apply` path serves all seven labs.

The recovery lock is unchanged for `GEN_MIDI_ERR_RESTORE` (−11). That path is still what a restore failure after a real write returns. The gate is not a substitute for it, and the lock is not a substitute for the gate.

## What restore writes back

| Field | Restored form | Why that is safe |
|---|---|---|
| Occupancy | Toggle via the stock on/off path | The on bit is the high bit of step byte `0x29`. Empty and occupied match the snapshot. |
| Note 0..127 | `setParam` parameter 6 | The setter stores that halfword. Readback matches. |
| Velocity 0..127 | `setParam` parameter 0 | Same. 0, 1, 100, and 127 were read back on the diagnostic image. |
| Duration 0..3840 | `setParam` parameter 1 | The setter's maximum is 3840. |
| Locked chord 0..20 | `setParam` parameter 10, then the lock is set | Playback loads the halfword when the lock bit is set. |
| Unlocked chord | Store 0, then clear the lock | Playback loads the halfword only when the lock is set, so the previous halfword is not audible. This is semantic restoration. The old halfword is not preserved. |
| Unlocked note, velocity, duration | clear-lock | `getParam` returns false. The halfword may remain. Playback follows the lock. |

A fresh toggle also locks parameter 4 = 16, parameter 11 = 32767, and parameter 15 = −1. Apply does not call `setParam` for those indexes, so the gate does not have to round-trip them. The snapshot does not include them.

`field_round_trips` treats every negative value as the unlocked sentinel. The observed unlocked velocity is `getParam` false, recorded as −1. A locked negative velocity was not observed. Parameter 15's locked −1 is not a velocity and is not rewritten.

The inexact branch inside `genesis_midi_restore` is still there. If a write has already started and the saved velocity is outside 0..127, restore puts note and duration back, leaves velocity, and returns −11 so the recovery lock still catches a surprise. The preflight exists so that branch is not how a known 7600 step is handled.

## Failure injection

Diagnostic fail points 11, 12, and 13 return after the first event's note, velocity, or chord store. The edit lock is released before the return, then restore runs. On a restorable step each of those, plus readback failure (10) and a page-edge failure (8), returned the original note, velocity, duration, chord id, and chord lock. A mixed span with one restorable step and one 7600 step was rejected with both steps byte-identical. An unrelated track's occupancy was unchanged.

There is no native Undo, and a power loss during the write is not atomic. The recovery lock remains the response when restore itself fails after a mutation.
