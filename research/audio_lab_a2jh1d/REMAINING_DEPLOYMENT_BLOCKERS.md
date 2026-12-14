# Remaining deployment blockers

The preflight does not close these. Offline results do not authorize hardware, flashing, or production adoption.

| Blocker | State |
|---|---|
| Check-to-allocation race | Open. A passing `genesis_heap_fits(592)` is followed by `fw_file_open`. A later null from `operator new` still does not return |
| Nonreturning native allocation after a successful preflight | Open. The stock flag, null path, and branch at `0x600ad6a0` are unchanged |
| DTCM allocator concurrency | Open |
| Empty allocator locks | Open |
| Vectors 116, 128, and 129 | Open |
| Early warm reset | Open |
| Persistent pointer validity | Open. The session is still 84 bytes |
| Millis rollover | Open |
| Long-uptime leakage | Open |
| Physical storage completion | Open. `disk_read` is the emulator card fill |
| DMA destination lifetime | Open |
| SD card removal | Open |
| Filesystem concurrency | Open |
| File-content consistency | Open |
| Project-transition invalidation | Open. Exit retired the snapshot and reentry loaded it again. File > Open Project was not run |
| Encoder input while the UI is `ST_ERR` | Open. Back still leaves that state. The encoder was not changed |
| Physical hardware readiness | Open |

A2J-S1, A2J-B, A2J-C, and P2 were not implemented. P2 remains BLOCKED.
