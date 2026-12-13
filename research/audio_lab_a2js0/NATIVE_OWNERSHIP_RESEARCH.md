# Native ownership research

Scope is the acquisition interval only: from the `cfw_sample_get` inside `genesis_audio_begin` through the last PCM load in `genesis_audio_step`. The DTCM session chunk is not the sample buffer. `g->audio` names the session. `ch0` and `ch1` name SDRAM frames at `0x80xxxxxx` after a stock import. This phase does not infer the frame owner from the session allocator, and it does not dereference a PCM pointer.

## Mechanisms

| Mechanism | What is established | Can it run during a verified acquisition interval? |
|---|---|---|
| Sample pool allocation and release | Stock import uses `operator new` (`0x600ad664`, thunk `0x600aab65`). A2E counted 369 such calls while importing six WAVs and did not separate which call allocated the SDRAM frames. Delete Unused removes the pool entry. The free of the frames was not traced | User-driven import and delete go through the stock input handlers. While `ST_RUN`, `cfw_genesis_input` returns 1, and `POINTS` in `screen.c` returns before `fw_in_pad`, `fw_in_button`, `fw_in_knob`, and `fw_in_encoder`. That blocks those menu operations for events that hit the hooks. It does not prove the frames stay allocated |
| Sample replacement | A tuple change between chunks makes `same_source` return 0 and `step` stores `GA_ERR_CHANGED`. An in-place byte edit does not change the tuple | A replacement that updates the pool entry is detected before the next chunk. A replacement that writes the existing frames is not. The UI path to start a replacement is swallowed during `ST_RUN`. An in-progress import that began before analysis was not traced |
| Sample deletion | Removing the pool entry is a menu operation on the swallowed path. The SDRAM free behind that removal is untraced | Not from the Genesis input hooks during `ST_RUN`. Not proved absent on every other path |
| Native voice references | `cfw_voice_heads` treats `instrument + 0xd8` offset `0x1c` (`RD_DATA`) as the same address as the pool entry's left channel. `cfw_mod_block` runs in the audio IRQ and writes `RD_GAIN` (`reader + 0x68`). It does not write the s16 frames. `cfw_edit_lock` disables that IRQ. `genesis_audio_step` does not take the lock | Yes. A voice that is already sounding can run during `step`. Playback coexistence is untested on hardware. The alias is source, not a new trace of the stock sample-load instructions |
| Destructive PCM operations | No CFW function was found that stores into the pool frames. Sequencer undo (`fw_undo_push` at `0x600ecfb9`) and the dirty flags are sequencer state. Start/End writes step parameters 10 and 11 | No verified PCM writer runs during acquisition. Absence from the CFW sources is not a proof that stock code never stores |
| Project load and pool reinitialization | Saved projects live under `/Projects/<name>/`. The open project is `/workspace`. Delete Project removes folders under `/Projects` and does not replace `/workspace`. No harness gesture opens a project | Not executed. If a load does not go through the swallowed input hooks, this table does not exclude it |
| Ordering versus `genesis_audio_step` | Input hooks and `cfw_app_update` run on the main thread. `step` runs inside the tick, which runs inside `cfw_app_update`. Input does not preempt that call. The audio IRQ does, unless `fw_audio_irq_off` is held | Inside one `step` call, no user input runs. Between ticks, user input runs and is swallowed while `ST_RUN`. The IRQ can run in both windows |

## Address validity and content

A mapped buffer is not an unchanged buffer. `same_source` establishes that the pool entry still stores the same channel pointers, channel count, and frame count. It does not establish that those addresses are still mapped, and it does not establish that the s16 values are the ones begin copied the pointers from.

Stable pointers are not an atomic snapshot. This phase does not claim one.

## Smaller envelope

The envelope that the sources support is narrower than a full ownership proof:

- While the Genesis view is alive and `g->st` is `ST_RUN`, pad, button, knob, and encoder events that reach `cfw_lfo_input` are consumed before the stock handlers. Back cancels. The other events are ignored. SI10 confirmed Back during `GA_RUN` on the A2J-A image. The other keys are the same `return 1` in the patch and were not each pressed in that scenario.
- `same_source` before every chunk rejects a pool entry whose pointers or counts changed.
- The sample voice may already hold the same left-channel address, and it runs in the audio IRQ during the load.
- No CFW path was shown to free that buffer or to store PCM into it during the interval. The stock free and the stock sample-block load were not reconstructed here.

That envelope is a restriction on the UI, plus a tuple check. It is not an ownership guarantee. Instructions that ask the user not to edit the sample are not part of the guarantee. No native hook was added.

## What remains blocked

The acquisition read is blocked until one of these is shown from the stock image, without a speculative hook and without dereferencing the frames:

- The block named by the pool channel pointer cannot be released from the `begin` copy through the last load in `step`, including by a voice that still holds `RD_DATA`.
- No path stores into those frames during that interval.

Either result can be false while the UI swallow still holds. The swallow does not close the gate.
