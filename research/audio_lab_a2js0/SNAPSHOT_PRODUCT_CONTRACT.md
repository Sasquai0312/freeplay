# Snapshot product contract

This is the intended contract under `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED`. The current image does not implement it.

## What a snapshot is

A valid snapshot is the transcription produced by one acquisition interval that reached successful completion. It is the audio observed while `genesis_audio_step` was in `GA_RUN`, reduced to `vel[64]` and the scalars captured for that run. It is not a promise that the pool sample still contains those bytes, and it is not a destination preview.

`GA_RUN` is not a snapshot. `GA_CANCELLED`, `GA_ERR_READ`, `GA_ERR_CHANGED`, and `GA_ERR_ENGINE` are not snapshots. A partial `vel[]` from a run that did not return `GA_DONE` is not a snapshot.

## What may consume it

Generate and Regenerate consume a valid snapshot. They do not require the original PCM to remain unchanged, and they must not load `ch0` or `ch1`.

Apply consumes a preview that was built from a valid snapshot. Apply does not read PCM. Destination-pattern staleness, preview configuration, destination binding, and the recovery lock stay in force. A snapshot does not make a destination valid across a project change.

## What invalidates it

A new analysis invalidates the previous snapshot and its preview before the new run starts. Cancellation discards the incomplete run. Failure publishes nothing. An explicit selection of a different source slot invalidates the snapshot and the preview. A relevant analysis-parameter change requires a fresh analysis: phrase length, sensitivity, and the project tempo used to build `step_frames`. Genesis exit, project transition, and reset invalidate the snapshot and the preview.

Editing PCM after successful completion does not inherently invalidate the snapshot. Replacing the sample after successful completion does not inherently invalidate it either. The user-visible copy has to say that the transcription is the audio from the analysis that finished, not a live view of the sample.

## What must stay explicit

The UI must not present a completed snapshot while acquisition is still running, after a failure, or after a cancel. It must not present a snapshot as proof that the native buffer is still mapped or unchanged.

## First release

Snapshots are not retained across Genesis visits or projects. There is no persistent snapshot store. Project invalidation is required policy. It is not implementable until a native project transition has been shown to reach an Audio Lab invalidation point. The leave tick is the only verified boundary today, and it runs when the Genesis view magic, mode, or alive check fails.

## Publication

A snapshot becomes valid only in the `cfw_genesis_tick` call that sees `genesis_audio_step` return `GA_DONE`, before that tick returns to the main loop. The publication flag must outlive the later preview build. Today `generate_audio` stores `GA_IDLE` as it consumes `vel[]`, so the next Generate starts a new analysis. Under this contract the published transcription remains available for Regenerate until an invalidating event, even after that phase store.

The publication flag is one byte of state inside the existing 1,256-byte session or the existing UI object. This phase does not assign the byte.
