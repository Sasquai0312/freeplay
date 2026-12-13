# Acquisition interval validation

The interval that matters for Architecture B starts before Audio Lab copies the channel pointer and ends after the last PCM read. That interval was not executed. The session image is not on disk, and this phase does not link a replacement.

What was executed is the native side of the same span, outside Audio Lab.

| Check | Result |
|---|---|
| Source extent at the start of the native observation | Pool slot 0, name `probe`, frames `0x800`, vector at `0x200454e8`, channel pointer `0x804d900c`. The pointer is the base of the boot allocation of `0x1b25e74` bytes. |
| Frame bounds | 2048 frames, 4096 bytes, matching `probe.wav`. |
| Reclaimed or reassigned during playback | The bump cursor stayed at `0x81ffee80`. The checksum of the 4096 bytes stayed `23ab465ea251756cf54279da7002ad0f35e84cb8ff1531bb4211b48e20061445`. |
| Overwrite by import | Import is the writer. It ran before playback, not during it. |
| Pool invalidation during playback | Slot 0 kept the same pointer through the follow-up, including the unfinished Open Project dialog. |
| Cancel during `GA_RUN` | Not run. |

The cursor advancing during acquisition would not, by itself, invalidate an existing span. In these runs it did not advance after boot. A rewind or a store into the span during the Audio Lab interval would fail the unrestricted claim. Neither was observed, because that interval was not running.

Cancellation ordering stays the A2J-A2 SI10 result. It was not repeated.
