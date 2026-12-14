# Acceptance gates

Unknown filesystem behavior is not marked safe. PASS means the gate's question was answered with evidence. PARTIAL means the answer is bounded and a named piece is still open.

| Gate | Result | Evidence |
|---|---|---|
| F01 Baseline provenance | PASS | `BASELINE_PROVENANCE.md`. Parent `d36b18a`. Frozen image still absent and not rebuilt. |
| F02 Native filesystem services | PARTIAL | Open, close, read, write, and directory calls are mapped to addresses and callers. A wrapped seek was not found. No lock was found. |
| F03 Reusable WAV services | PARTIAL | The importer's header walk is documented and is not a safe independent reader. `fw_file_read` can carry a sequential walk. `fw_import_files` writes the pool and is excluded. |
| F04 Source selection | PASS | F-A has no path. F-B has no result callback. F-C is a constant path. Recommendation is F-C, not an approval. |
| F05 Streaming analysis | PASS | Host run, zero failures. Onsets, velocities, and step map matched across chunk sizes. Not a native I/O proof. |
| F06 Format envelope | PASS | PCM, 16-bit, mono or stereo, little-endian. Float and other depths rejected. Host checks passed. |
| F07 File lifetime and consistency | PARTIAL | The heap `FIL` and the sequential position are characterized. A live handle does not freeze file bytes. Removal is not modeled. |
| F08 Read and buffer lifetime | PARTIAL | The wrapper returns after `f_read`. The emulator fills the buffer before `disk_read` returns. The stock DMA path was not traced. |
| F09 Real-time audio | PARTIAL | Main-thread only. No physical latency. Non-playback mode. The edit lock is not held. |
| F10 Cancellation contract | PASS | Specified in `CANCELLATION_AND_FAILURE_CONTRACT.md`. Not implemented. Close does not cancel an in-flight read. |
| F11 Resources | PARTIAL | Estimated. Firmware was not linked. The 204-byte margin is unlikely to hold a reader. The `0x250` heap cost is measured from the open wrapper. |
| F12 Architecture comparison | PASS | A remains unresolved. D is the only credible file candidate, with the prerequisites in the next-phase note. |
| F13 Deployment blockers | PASS | Listed below. File acquisition clears none of them. |
| F14 Frozen baselines | PASS | No production edit, no link, no PPF, no image rebuild. PRs #1, #2, and #3 were not changed. |

## Blockers file acquisition does not clear

- Audio Lab session allocation concurrency
- Empty native allocator locks
- Vectors 116, 128, and 129
- Early warm reset
- Persistent session pointer validity
- Heap initialization ordering
- Millis rollover
- Long-uptime allocation leakage
- Project destination invalidation, including destination-pattern staleness
- Physical session allocation
- P2 readiness

File acquisition adds these dependencies: the DTCM heap allocation inside `fw_file_open`, main-thread card reads, and a source file whose bytes are not frozen at open.

## Native findings restated

The outer allocator does not place samples. Placement is `0x600ca5fc`. The high-water cursor is pool `+0x14`. Delete Unused can rewind it. Later imports can reuse addresses. Project load can overwrite bytes at a stable pointer. CPU write watches miss host `disk_read` stores. Middle-sample relocation is static only. In-acquisition project transitions are untested. Native acquisition is not impossible. Its lifetime guarantee is still open.
