# A2J-H0 next phase recommendation

Decision: `A2JH0_TRANSFER_MECHANISM_BLOCKED`

Immediate next action: stop for owner review. Do not implement a record reader, a companion application, or a firmware edition.

The executable question has a measured answer. Removing on-device acquisition and the rhythm engine, then linking an 80-byte rhythm-record validator, produces a span of 62,232 bytes and a margin of 1,256 bytes under the 63,488-byte ceiling. The 2,048-byte reserve was not reduced. The seven labs stay: `do_generate` is still 5,392 bytes. That margin is real inside a shredded measurement image, and this phase does not spend it on a safety budget or on a product.

The transfer question does not have a supported answer. The stock image has MIDI port and clock strings, sample WAV import, and in-project pattern switching. It has no `.mid` literal and no MIDI-file importer. `fw_file_read` can move bytes, and using it for a transcription record would be new firmware. That caller was linked only behind a fail-closed guard and was shredded. H4 was not built.

The current musical behavior can be preserved by a rhythm grid plus the local root, velocity clamp, and gate. The host run rebuilt the grid without the PCM and applied those controls afterward. Tempo, length, and sensitivity edits still need a new analysis, which would happen off the device. An event list preserves less of that on-device control and costs more code and stack. External MIDI does not reach Apply.

P2 stays blocked. A2J-S1, A2J-B, and A2J-C stay unauthorized. `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED` stays in force. File-based WAV acquisition stays proposed and does not fit. Hybrid adoption is not authorized. Existing research pull requests stay unmerged.

## What remains blocked even if a transfer were later approved

Allocator concurrency, empty allocator locks, vectors 116, 128, and 129, early warm reset, persistent pointer validity, millis rollover, long-uptime leakage, project destination invalidation, and hardware readiness stay. A device-side read would also keep storage completion, card removal, filesystem concurrency, and the 592-byte `FIL` allocation. PCM lifetime and the on-device engine would stay retired.
