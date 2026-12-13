# Native edit lock

## Functions

`cfw_edit_lock` and `cfw_edit_unlock` in `cfw/src/slice.c`. The counter is `fw_edit_lock_depth` at `0x2001daf4`. The first lock calls `fw_audio_irq_off` at `0x600b1120`. The last unlock calls `fw_audio_irq_on` at `0x600b1114`.

`fw_audio_irq_off` loads `0xE000E100` (NVIC ISER0) and stores `1` at offset `0x80`, which is ICER0. That clears interrupt 0, exception vector 16. A2G identified that line as eDMA channel 0 into the audio render hook at `0x600ad379`. `fw_audio_irq_on` sets ISER0 bit 0. USB, the GPT at vector 116, and the other eDMA channels are not this bit.

The stock image also increments and decrements `0x2001daf4` at `0x600de8cc`. The nesting is real: depth starts at zero, lock adds one, unlock subtracts one, and the IRQ changes only on the transition through zero.

## What the lock covers

While the depth is above zero, the audio render interrupt does not run. That interrupt is the path into the 128-frame sample reader. The lock therefore keeps that reader off the CPU for the hold.

It does not change the bump cursor. It does not stop the main thread, which is the thread that imports, deletes, and edits. It does not stop USB or the timer. It is not a lock on PCM bytes, pool metadata, or the arena.

Audio Lab does not take this lock. `genesis_audio_step` runs on the main thread with the audio interrupt still enabled. Inside one call the main thread is the only thread, so a single chunk does not race itself. The audio interrupt can still run between chunks and between ticks.

## Holding it across analysis

Analysis lasts many UI ticks. Holding the lock from the first PCM read until the last would leave interrupt 0 masked for that whole interval. The render path would not run. That is an audio dropout for the length of the analysis, and it is not a lifetime guarantee for the buffer: the main thread, which holds the lock, is also the thread that can import and delete. The lock does not exclude those.

A hold around one chunk would mask the reader only for that chunk. The main thread is already exclusive inside the call. The useful exclusion would be the interval between chunks, which a per-chunk hold does not cover. This phase does not recommend either hold. The lock was not acquired. Interrupt masking was not changed.

## Callers and hold length

The CFW callers are the slice and modulation paths that already bracket a short parameter update. Their hold is the body of that update, not a UI tick. No wall-clock hold was measured this phase. The stock site at `0x600de8cc` calls a vtable between the increment and the decrement. Its duration was not measured.

## Use for acquisition

The lock can silence the sample reader. It cannot, by itself, keep a buffer allocated or keep its bytes stable against the main thread. It is not a strategy for the acquisition interval.
