# Snapshot data independence

The 1,256-byte session was classified with Clang 18.1.3 for `thumbv7em-none-eabi`, soft-float, Cortex-M7. `sizeof` is 1,256. Offsets are in `SESSION_FIELD_CLASSIFICATION.tsv`. No field was moved.

## What Generate and Regenerate need

`generate_audio` already builds preview events from `vel[i]`, `g->root`, `gate_ticks(g)`, `g->vmin`, `g->vmax`, and `g->len`. It does not read PCM on that path. The onset grid is `vel[64]`. Root, gate, and the velocity range are preview rendering of that grid. Changing them does not require a new acquisition. Changing length, sensitivity, the source slot, or the tempo that produced `step_frames` does.

`vel[64]` plus the captured scalars `src`, `steps`, `pad`, and `step_frames` are sufficient for every legitimate Generate and Regenerate of this transcription. `alr_state` and `ev[4]` are working memory for the run that produced `vel[]`. `alr_process` does not store the input pointer. Nothing in `alr_state` is a native sample address.

`channels` and `frames` are already scalars. They can describe the acquisition. They must not be refreshed from the pool after publication. Rate and tempo are not stored separately. They are folded into `step_frames` at begin. A later check that wants the current rate calls `cfw_sample_get`, which reads the pool entry and the channel-pointer vector. That is a native-object read, not a PCM load, and this contract does not use it after publication.

## Continuing native references after GA_DONE

`ch0` and `ch1` remain stored after `GA_DONE`, after cancel, and after the consume path stores `GA_IDLE`. Generate and Apply do not load those addresses. They do re-enter the pool through `audio_binding_ok` and `genesis_audio_source_matches`. That re-entry compares the stored pointers with the current pool entry. It is a native reference dependency, and it is the live-bound check this contract retires. This phase does not remove it.

The UI field `g->audio` is a pointer to the DTCM session. It is not a pointer to the SDRAM frames. The session allocator and the sample buffer are different objects. Ownership of the frames is not inferred from the session chunk.

## Retiring ch0 and ch1

After publication, cancellation, or failure, `ch0` and `ch1` can be logically retired: no later Audio Lab path may load them, and the snapshot validity check must not consult them. Storing nulls at that boundary is the implementation that keeps a later bug from loading a stale address. This phase does not store those nulls.

A stored channel pointer is not a reachable dereference. Cancellation stops the next Audio Lab load because `genesis_audio_step` returns immediately unless `phase` is `GA_RUN`. The sample voice can still hold the same address. See `NATIVE_OWNERSHIP_RESEARCH.md`. Audio Lab cancellation does not release that voice.

## Preview and destination

The preview (`prev`, `events`, `n_ev`) and the destination binding (`dest_fp_hash`, `pattern_id`, `track`, `recovery`) live on `genesis_ui`, not in the 1,256-byte session. They are derived from the snapshot at preview time, or they name the pattern Apply will write. They are not independent of the destination. Leave already clears `prev.valid` and `dest_fp_hash`.

No extra heap object is required to hold the snapshot. `vel[64]` is already inside the session.
