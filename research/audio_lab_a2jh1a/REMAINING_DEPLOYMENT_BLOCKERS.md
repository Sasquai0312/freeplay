# Remaining deployment blockers

Offline musical results do not authorize hardware, flashing, or production adoption.

These stay open. This phase did not establish any of them.

| Blocker | State |
|---|---|
| Physical storage completion | Open. The card image is filled by the emulator's `disk_read` hook. That is not USDHC completion |
| DMA destination lifetime | Open. The 80-byte record is consumed after `fw_file_read` returns. Physical DMA into that slot was not shown |
| SD card removal | Open |
| File consistency during acquisition | Open |
| Filesystem concurrency | Open |
| DTCM allocator concurrency | Open |
| Empty allocator locks | Open |
| Vectors 116, 128, and 129 | Open |
| Early warm reset | Open |
| Persistent session pointer validity across those events | Open. The session is 84 bytes. A smaller object does not close this |
| Millis rollover | Open |
| Long-uptime leakage | Open |
| Project destination invalidation | Open. Exit retires the snapshot. A project load while Genesis is active was not run, and the menu after leave did not reach Open Project |
| Physical allocation | Open. `operator new` of a failing size did not return. The allocator was not patched |
| Hardware readiness | Open |

Also still true, and not promoted by this run:

- The checksum is not authentication.
- The fixed path `/AudioLab/source.gar` is the only record source.
- Native pattern readback is not external MIDI transmission.
- `cfw_sample_get` remains the Sample caption. It is not acquisition.

The preview flag that survives a failed load is a prototype residual, described in `FAILED_LOAD_PREVIEW_INVALIDATION.md`. It is not a hardware authorization and it was not patched.
