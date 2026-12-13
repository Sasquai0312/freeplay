# Acquisition execution model

Source of the control flow: `research/audio_lab_a2i/src/genesis_integration/genesis_audio.c`, the Audio Lab UI patch, and the A2J-A session patch. No production file was edited in this phase.

## Path

1. The user changes sample, phrase length, or sensitivity. A2J-A retires a finished-but-unconsumed analysis before the existing invalidate. That retire does not read PCM.
2. Click calls `generate_audio`. If the phase is not `GA_DONE`, or A2J-A’s binding check fails, it calls `genesis_audio_get` (the one malloc, or the existing object) and `genesis_audio_begin`.
3. `begin` calls `cfw_sample_get` and copies the pool tuple. It checks rate 8000..192000, tempo 20..400, and steps 1..64. It sets `step_frames`, `limit`, zeroes `vel[]`, and `alr_init`. The first PCM sample load has not happened. On success the phase is `GA_RUN` and the UI state is `ST_RUN`.
4. Later main-loop passes call `cfw_genesis_tick`. While `ST_RUN`, it calls `genesis_audio_step` for at most 4 chunks. Each chunk is at most 256 frames. `alr_process` folds those frames into hop energy and emits onset events. The step quantises them into `vel[]`.
5. When the phase becomes `GA_DONE`, the same tick calls `do_generate`, which consumes `vel[]` into preview events and sets the phase to `GA_IDLE`. A2J-A re-checks the binding before that consume.
6. Apply checks the destination hash, pattern id, and `genesis_audio_source_matches`. It writes notes. It does not load PCM samples.

Regenerate uses the same `generate_audio` entry.

## Answers

| Question | Answer |
|---|---|
| When are PCM pointers first acquired? | `genesis_audio_begin`, from the current pool entry. |
| When are PCM samples read? | Only in `genesis_audio_step`, and only while the phase stays `GA_RUN` and `same_source` passed for that chunk. |
| Synchronous, cooperative, or asynchronous? | Cooperative. The work is sliced across main-loop ticks. It is not an audio-callback job and not a second thread. |
| Can an Audio Lab operation continue after cancellation? | The next step does not read. A call already inside `alr_process` is not aborted; `genesis_audio_cancel` does not set `alr_state.cancel`. Input and the tick are both thread-mode. Cancel is visible on the following tick. |
| Is there source access after `GA_DONE`? | Pool metadata, yes, in the binding check and in Apply. PCM samples, no. |
| Do Generate, Regenerate, or Apply dereference PCM pointers? | Generate and Regenerate read `vel[]` after the binding check. Apply compares pointer values from a fresh pool read. None of them load `ch0[i]`. |
| Does a completed analysis contain native references? | `vel[]`, `alr_state`, and the preview events do not. The session still stores `ch0` and `ch1` beside those derived values. |
| Can the source change during acquisition? | A tuple change between chunks becomes `GA_ERR_CHANGED`. A byte change is not checked. A free between `same_source` and the load is not checked. |
| Must the source stay stable across ticks? | Yes for the bytes the engine folds in. A 88,200-frame sample at 4×256 frames per tick spans many ticks. The code assumes the same buffers remain mapped for that whole `GA_RUN`. |

## Minimum lifetime the implementation already requires

The pool entry and the frames it names must remain mapped from `begin` through the last sample load of that `GA_RUN`. The current contract adds a weaker requirement after completion: the pool entry must still be readable at Generate and Apply, and the tuple must still match, or the analysis is retired. The frames themselves are not read again, so their bytes are not part of the enforced lifetime after `GA_DONE`.

That is why a snapshot of `vel[]` can be discussed separately from a fingerprint of the frames. The engine has already reduced the frames to velocities by the time the phase is `GA_DONE`. The current product then asks the pool to still match. Those are different requirements.
