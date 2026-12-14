# Remaining deployment blockers

This phase does not close any of them.

| Blocker | State |
|---|---|
| Check-to-allocation race | Open. The interval is now bounded: after `genesis_heap_fits` returns, `fw_file_open` calls `0x600aa894` and then `operator new` |
| Nonreturning allocation failure | Open. `0x600ad6a0` is unchanged |
| Vectors 116, 128, and 129 | Open. Indirect reachability is unresolved |
| Empty allocator locks | Open. Both tails are `bx lr` |
| DTCM allocator concurrency | Open. Cases C and D are not excluded |
| Physical storage completion | Open |
| DMA buffer lifetime | Open |
| SD card removal | Open |
| Filesystem concurrency | Open. File calls in the trace were thread-mode |
| File-content consistency | Open |
| Early warm reset | Open |
| Persistent session pointer | Open. The session is still 84 bytes |
| Millis rollover | Open |
| Long-uptime leakage | Open |
| Project-transition invalidation | Open |
| Encoder input while the UI is in the error state | Open |
| Physical hardware readiness | Open |

A2J-S1, A2J-B, A2J-C, and P2 were not implemented. P2 remains BLOCKED. No hardware was used.
