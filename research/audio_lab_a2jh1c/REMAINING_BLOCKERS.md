# Remaining blockers

This diagnosis does not close a deployment blocker. The nonreturning path is now explained. It is still present, and the allocator is unchanged.

| Blocker | State |
|---|---|
| Nonreturning `operator new` | Open. After boot a null 592-byte FIL allocation reaches `b #0x600ad6a0` and does not return to `fw_file_open`. No patch was applied |
| Native FIL allocation safety | Open. The request is still 592 bytes. The failure path never stores a FIL and never frees one |
| Check-to-allocate race | Open. A caller-side `genesis_heap_fits` refusal was not added. The race A2G recorded would still be nonreturning |
| DTCM allocator concurrency | Open |
| Empty allocator locks | Open |
| Vectors 116, 128, and 129 | Open |
| Early warm reset | Open |
| Persistent pointer validity across those events | Open. The session is still 84 bytes |
| Millis rollover | Open |
| Long-uptime leakage | Open |
| Physical storage completion | Open. `disk_read` in these runs is the emulator card fill |
| DMA destination lifetime | Open |
| SD card removal | Open |
| Filesystem concurrency | Open |
| File-content consistency | Open |
| Project-transition invalidation | Open. Exit retires the snapshot. File > Open Project was not reached |
| Physical allocation and hardware readiness | Open |

The A2J-H1B preview correction remains in the image. It runs only when `generate_audio` returns. The allocation failure studied here does not return, so that correction does not clear the preview on this path. The successful Generate on this image still produced a valid preview.

A2J-S1, A2J-B, A2J-C, and P2 were not implemented. P2 remains BLOCKED. Hardware, flashing, and production merge were not authorized.
