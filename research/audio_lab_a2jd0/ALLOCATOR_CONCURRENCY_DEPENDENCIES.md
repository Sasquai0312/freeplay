# Allocator concurrency dependencies

Device allocation remains blocked. This phase does not patch the allocator and does not add interrupt masking. Quiet traces are not a proof.

## What is established

| Dependency | Status |
|---|---|
| Audio Lab allocation | One `_malloc_r` of 1,264 bytes, in thread mode, after `genesis_heap_fits`, reused for the life of `cfw_ram`. No Audio Lab `free`. |
| Native allocator | `_malloc_r` at `0x60150bf4`. `operator new` at `0x600ad664` halts after boot when the OOM flag at `0x20004c94` is set. Locks are empty. |
| Audio Lab analysis | `genesis_audio_step` does not allocate. |
| Exact interrupt edges to the allocator | None found. SysTick and the audio render path were in the exact set that does not reach it. |
| Over-approximate interrupt edges | Vectors 116 (GPT1), 128 and 129 (USB class layer). A2I left them unresolved. |
| Emulator during Apply | Allocation entries observed with IPSR 0. USB IRQs were not raised. GPT1 stayed unarmed in those runs. |

P1B-R’s hardware line `n13 f57036 L55272Y` and the emulator line `n17 f57048 L54108Y` both said a 1,264-byte chunk fit on the diagnostic image. The chunk counts differ. That comparison does not show the heap under playback, a large project, or an Audio Lab malloc on the device.

## PCM ownership is a different concurrency problem

The frames are in SDRAM. The session chunk is in DTCM. An interrupt that corrupts the DTCM free list can lose the session object. It does not, by itself, explain a stale preview of frames that were already reduced to `vel[]`. A voice that reads or writes the SDRAM frames during `alr_process` is a PCM race, and the DTCM lock would not detect it.

Solving the malloc race is not a prerequisite for deciding whether a finished `vel[]` is a snapshot. Solving the snapshot question is not a prerequisite for the malloc race. Both remain deployment blockers for different claims:

- “The one malloc cannot race an allocating interrupt” needs the vector 116 and USB residuals closed, or an owner acceptance of that residual. It is a stock property. Audio Lab adds one call beside roughly twelve hundred existing thread-mode calls.
- “The frames did not change while they were read” needs a statement about SDRAM writers and the multi-tick window. The empty malloc lock does not provide it.

The check-then-allocate gap in `genesis_heap_fits` is real and was reproduced by injection under A2G. It is not an observed native interleaving.
