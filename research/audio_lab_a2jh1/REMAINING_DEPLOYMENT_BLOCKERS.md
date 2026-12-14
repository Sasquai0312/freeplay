# Remaining deployment blockers

This prototype does not authorize physical execution. A smaller session does not close a blocker.

## Removed for this snapshot

These dependencies of the on-device PCM acquisition path are gone from the hybrid snapshot. The evidence is the linked prototype, not a hardware run.

| Dependency | Why it is gone here |
|---|---|
| Native PCM pointer lifetime | The session stores velocities, not channel pointers |
| Live-bound sample identity | Binding compares length, sensitivity percent, and tempo tenths. `cfw_sample_get` remains only as the sample-knob caption |
| Native sample rate as the analysis clock | Tempo comes from the record and the project BPM |
| On-device rhythm engine | `alr_init` and `alr_process` are not linked |
| 1,024-byte streaming buffer | Not in the session |
| Cooperative PCM stepping | The load is one synchronous read. `genesis_audio_step` does not read audio |

`cfw_sample_get` is still linked at `0x6018dbc9` because the sample parameter's label still asks for the slot name. That call is not the rhythm source.

## Still open

| Blocker | Status after this prototype |
|---|---|
| Physical storage completion | Open. The emulator hook returns before the stock USDHC wait |
| DMA buffer lifetime | Open. The 80-byte destination is a stack slot. Physical DMA into it is not established |
| SD card removal | Open. A device-side file read still depends on the card |
| File-content consistency | Open. The prototype reads one path once. It does not prove the bytes stay stable across removal or a concurrent writer |
| Filesystem concurrency | Open |
| DTCM allocator concurrency | Open. The FIL still comes from `operator new` |
| Empty allocator locks | Open |
| Vectors 116, 128, and 129 | Open. Not re-examined |
| Early warm reset | Open |
| Persistent pointer validity | Open. The session is still a heap pointer across UI visits |
| Millis rollover | Open |
| Long-uptime leakage | Open. HJ15 showed unrelated allocations during a load window and did not free them there |
| Project destination invalidation | Open as an execution. Apply still checks pattern id and the destination hash. Neither was run |
| Physical allocation | Open. Heap-fits of an oversized request returned 0. `operator new` failure was not executed |
| Hardware readiness | Open. No hardware was used |

The file wrapper, the 592-byte FIL, and `disk_read` are still on the device path. Moving analysis off the device does not remove the read.

## Explicitly not started

A2J-S1, A2J-B, A2J-C, and P2 were not implemented. No allocator patch, no interrupt-mask change, no reserve reduction, no verifier edit, no flashable artifact kept, no production merge.
