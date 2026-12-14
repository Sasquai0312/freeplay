# Heap inspection concurrency

`genesis_heap_fits` is a leaf. Its 104 bytes contain no call and no `cpsid`. It reads `0x20039b54` and follows chunk links. It does not call `__malloc_lock`.

An interrupt can therefore arrive on any instruction of the walk. If that interrupt changes the free list, the walk resumes on the modified list. Nothing in the function restarts or detects that. A torn size or link fails closed when the metadata checks trip (return 0). A well-formed list that lost its large chunk between two loads returns 0 or 1 depending on which chunk the walk is on. Neither result is an allocation.

This phase did not observe a second context inside the walk. Every `fits` entry had IPSR 0, and the emulator does not inject an IRQ in the middle of a leaf. The absence is a limit of the run, not a proof that the walk is atomic.

## What the capacity readings are

| Reading | Image | What it supports |
|---|---|---|
| Largest chunk 54,108 bytes, 17 chunks, after entering Audio Lab | Hybrid prototype, emulator, A2J-H1D `follow.json` | At that moment a 600-byte chunk fit |
| Largest chunk 55,272 bytes, hardware line `n13 f57036 L55272Y` | Diagnostic image, P1B-R, commit `afdbe237a37d4a571b6c24dee870a6c4e4abb613` | At that moment a 1,264-byte chunk fit on that build |
| Emulator diagnostic line `n17 f57048 L54108Y` | Same diagnostic image, not the hybrid prototype | A different chunk count from the hardware line |

These are capacity samples. They do not show that the hybrid prototype was run on hardware, that the list is stable during the walk, or that a later 592-byte request must succeed. This phase took no new physical reading.
