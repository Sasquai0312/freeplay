# Cancellation and publication ordering

## Order on the current image

Main-thread order, from `screen.c`, `genesis_ui_audio_lab.patch`, and `a2ja_session.patch`:

1. An input hook runs `cfw_genesis_input`. During `ST_RUN`, Back calls `genesis_audio_cancel` and sets `ST_CFG`, then returns 1. Any other input returns 1 without cancelling.
2. Later, `cfw_app_update` reaches `cfw_genesis_tick`.
3. If the view is no longer Genesis, the tick cancels a `ST_RUN` session, and A2J-A then retires a `GA_DONE` session and clears the preview. It returns without calling `step`.
4. If the view is Genesis and `st` is `ST_RUN`, the tick calls `genesis_audio_step` for at most four chunks. Each chunk may load PCM. When `pos` reaches `limit`, `step` stores `GA_DONE` and returns it.
5. The same tick, still inside that `if`, calls `do_generate` when the return is `GA_DONE`. `generate_audio` reads `vel[]` and stores `GA_IDLE`.
6. Input cannot run between step 4 and step 5. Both are the same tick call. The next input runs only after the tick returns.

`alr_process` is not aborted. `genesis_audio_cancel` does not set `alr_state.cancel`. A cancel that arrives on a later input, after the tick has returned, is the normal case: the chunk already finished. A cancel cannot arrive from a button in the middle of `step`, because the button handler is not on the stack.

The audio IRQ can run during `alr_process`. That is a voice read or a gain update, not an Audio Lab cancel.

## Could a cancelled run become a snapshot?

Not on the current control flow, if publication is defined as `do_generate` after `step` returns `GA_DONE`.

- Back during `GA_RUN` stores `GA_CANCELLED` and `ST_CFG` before the next tick. The next tick does not see `ST_RUN`, so it does not call `step` or `do_generate`. SI10 observed this: phase `CANCELLED`, state `CFG`, and the following Generate was a new analysis.
- A leave during `GA_RUN` cancels on the tick that notices the view is gone, and does not call `do_generate`.
- `GA_ERR_*` sets `ST_ERR` and does not call `do_generate`.
- Partial `vel[]` can be non-zero when the run stops. Nothing publishes it.

The unsafe case would be a publisher that treated non-zero `vel[]` as a snapshot without `GA_DONE` in that same tick. The current tick does not do that. The contract must keep it that way.

## PCM reads after a cancel request

The next `genesis_audio_step` returns immediately because `phase` is not `GA_RUN`. It does not evaluate `ch0[pos]`. Paths that can still read PCM:

- A `step` call that is already inside `alr_process` when the phase store happens. On the main thread that overlap does not occur for a button cancel, because the button runs only when `step` is not running. It would occur only if another context stored `GA_CANCELLED` during the call. No such context exists in the current sources.
- The native voice, if `RD_DATA` still names the buffer. That read is not Audio Lab, and cancel does not clear it.

Distinguish the three:

| Thing | After cancel |
|---|---|
| Stored `ch0` / `ch1` | Still the addresses `begin` copied, unless a later implementation clears them. A stored word is not a load |
| Reachable Audio Lab dereference | The next `step` does not load. Render during `ST_RUN` reads `pos` and `limit`, not PCM |
| Native retainer | `cfw_voice_heads` shows the voice can hold the same left-channel address. Cancel does not release that reference |

## Publication boundary to implement later

Publish the snapshot only when `genesis_audio_step` returns `GA_DONE` inside the `ST_RUN` arm of `cfw_genesis_tick`, before `do_generate` returns and before that tick returns to the main loop. The published flag must remain after `generate_audio` stores `GA_IDLE`, so Regenerate can reuse `vel[]`. Clear the flag on a new analysis, cancel, failure, source change, relevant parameter change, Genesis exit, project transition, and reset.

Do not publish from a stored `GA_DONE` that survived into a later visit. The leave path already retires that phase. The snapshot flag has to be cleared there too.

Do not claim that Audio Lab cancellation releases native voice references.
