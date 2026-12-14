# Remaining deployment blockers

The preview correction does not close any of these. Offline emulator results do not authorize hardware, flashing, or production adoption.

| Blocker | State |
|---|---|
| Nonreturning `operator new` | Open. This phase did not call it and did not patch the allocator. A2J-H1A recorded that a failing allocation does not return |
| Native FIL allocation safety | Open. The observed request is still 592 bytes and it was freed on the tested failure paths. That does not make the allocator failure path safe |
| DTCM allocator concurrency | Open |
| Empty allocator locks | Open |
| Vectors 116, 128, and 129 | Open |
| Early warm reset | Open |
| Persistent pointer validity across those events | Open. The session is still 84 bytes |
| Millis rollover | Open |
| Long-uptime leakage | Open |
| Physical storage completion | Open. `disk_read` in these runs is the emulator card fill |
| DMA destination lifetime | Open. The record is consumed after `fw_file_read` returns. Physical DMA into that slot was not shown |
| SD card removal | Open |
| Filesystem concurrency | Open |
| File-content consistency | Open |
| Project-transition invalidation | Open. Exit retires the snapshot. File > Open Project was not reached; after leave, Menu returned to Audio Lab |
| Physical allocation and hardware readiness | Open |

Also unchanged:

- The checksum is not authentication. HB12 is a structurally illegal record whose checksum field matches its bytes. The reader rejects it. That is not authentication.
- `/AudioLab/source.gar` is the only record source.
- Native pattern readback is not external MIDI transmission.
- `cfw_sample_get` remains the Sample caption.
- A2J-S1, A2J-B, A2J-C, and P2 were not implemented.
- The encoder is not swallowed while the UI is `ST_ERR`. The matrix leaves that state with Back before the next knob. Fixing that was not authorized.
