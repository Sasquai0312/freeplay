# Cancellation dependency audit

## What was observed

SI10 sampled the session and pressed Back only after `phase == RUN` and `st == RUN`. Back stored `CANCELLED`, left `wmode` at 7, and kept session `0x2004e3d0` with `bound_src` 17. The following leave kept `CANCELLED`, added 0 extension allocations, and did not move `sbrk`. The next Generate produced a new preview. The cancelled run was not consumed.

SL6 sampled `GA_RUN` and then destroyed the view. The leave tick stored `CANCELLED`. The reopen Generate reached `PREV`.

The 15 ms click in SI9 and SL12 had already reached `PREV` / `IDLE` before leave. Those runs do not show an in-flight exit.

## What the code does

`genesis_audio_cancel` is a phase store. It does not clear `ch0`, `ch1`, `pos`, or `vel[]`. `cfw_genesis_tick` calls it when the view is no longer Genesis and `ST_RUN` is set. The input handler calls it on Back during `ST_RUN` and stays on the view.

Because `genesis_audio_step` loads PCM only in `GA_RUN`, Audio Lab’s next tick does not load the stored addresses. The addresses are still in the object. Storage is not an access path.

`vel[]` may already hold onsets from earlier chunks. Generate will not turn those bytes into a preview while the phase is `CANCELLED`. A partial run does not become `GA_DONE`.

## What cancellation does not establish

- That a stock sample voice has dropped a pointer to the same SDRAM frames.
- That the frames are still mapped, or that they have been released.
- That `alr_process` can be interrupted mid-chunk. The cancel is observed between ticks.
- That a project change happened. Cancel is a view and input event.

## Dependency

Cancellation safety for Audio Lab’s own reads is established at the phase gate. Cancellation safety for every native holder of the same frames is not. A snapshot design still needs the phase gate: only a run that reaches `GA_DONE` may be published. Cancellation does not make the acquisition that already happened byte-atomic, and it does not answer who else holds the buffer.
