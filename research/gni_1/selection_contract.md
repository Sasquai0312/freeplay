# Selection and editing contract

Euclidean uses the native Fill screen and the second Fill press. Stock undo snapshot, dirty flags, and pad refresh run in the caller around `cfw_fill_apply`, before and after the generator. The hook is the existing `0x600cf6aa` call.

`cfw_sel_each` walks selected steps, but it does not give a per-track pattern index. Euclidean repeats the same selection rules and then places pulses per track.

## Selection cases

| Case | Behavior |
|---|---|
| Explicit step pairs | Only those steps of each track are the target. Pairs are taken in ascending step order, including a noncontiguous set. Pattern length is the number of selected steps of that track. Unselected steps keep on/off and stored parameters. |
| Selected tracks, no pairs | Every step of each selected track, from step 0 through the track length. Pattern index equals step index. |
| No pairs and no selected tracks | The knob-page track, every step of its length. Tapping a step clears the stock selection, and this fallback is the path that then runs. |
| Several selected tracks | Each selected track is filled on its own length. Unselected tracks are unchanged. |
| Duplicate pairs | The step bitmask keeps one copy. |
| Step index at or past the track length | Ignored. |
| Track length 0 or greater than 64 | That track is left unchanged. |

STEPS is not a separate control. It is the effective target length above.

## Parameters

- A step that stays on keeps its stored parameters.
- A step that turns off keeps the parameters already stored on it.
- A step that turns on receives stock Fill defaults, the same call the other FreePlay fills use for a newly enabled step.
- Euclidean writes no pitch and no chord of its own.
- Re-enabling a step that was off applies those defaults, so a note stored while the step was off is replaced.

Measured with the step setter and the locked getter:

- Sample track 1: a step that stayed on kept note 62, Sample Start 40, and filter lock -12, including the lock mask.
- Sample track 1: a step turned off kept note 67 and filter lock 9.
- Filling every step then re-enabled that step and replaced note 67 with the stock Fill default.
- Synth/MIDI track 9: a step that stayed on kept note 64 and chord 3. A step turned off kept note 67 and chord 4. Re-enabling replaced the stored note.

## Lengths and track types

Measured on the virtual Play+:

- Default length 16: 0, 1, 5, 16, and 40 pulses. 40 clamps to the length.
- Length 32: 5 pulses. Steps at or past 32 keep the triggers stored by the previous 64-step fill.
- Length 64: 7 pulses, including steps past 16.
- Sample track 1 and synth/MIDI track 9 both accepted the fill. Track 9 used its own length.
- A later pad tap still toggles a filled step.

## Native edit cycle

- Dirty flags are set by the stock Fill caller.
- Pad LEDs followed the filled steps after the apply.
- One Euclidean apply, then Shift+Back, restored the pattern from before that apply.
- Fills that leave some steps on also undid in the probe sequence 5, then 4, then 1 pulse.
- After the track is fully off, undoing the next Fill restored the empty start rather than the all-off pattern. Turning every step off with the pads and then applying Bassline produced the same undo result. See `logs/undo_probes.txt`.

## Not in this phase

No live preview. No rotation control. No independent step-length control. No new project field.
