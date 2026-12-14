# Real-time audio

## Where a read would run

`fw_file_read` is a main-thread call in every shipping caller. The audio render path was not observed issuing file calls. S0C playback produced host audio callbacks and no stores into the sample buffer. The emulator audio callback is `call_fn`, so the interrupt priority stayed 0. That is not a hardware interrupt measurement.

A chunk read of 256 frames is 512 bytes mono or 1024 bytes stereo. That is two sectors. No isolated timing of `fw_file_read` was taken. The S0C import wall time includes menu navigation and is not a read latency. Physical card latency is unknown and is not estimated from the emulator.

## What this phase will not do

- Hold `cfw_edit_lock` across an acquisition tick. The lock only masks the audio render IRQ. It does not cover a main-thread file read, and holding it would stop rendering for the whole analysis.
- Mask interrupts.
- Require playback to continue. Nothing measured here shows that a main-thread sector read leaves the audio callback on time.

## Restricted mode

The credible mode is non-playback acquisition on the main thread: one bounded read and one `alr_process` call per tick, then return to the UI. Playback during that interval is not promised. If a later measurement shows the read is short enough to share the thread with playback, that would be a new result. It is not this one.

Cooperative scheduling is the existing tick. The read occupies the main thread until `f_read` returns. On the emulator that return is immediate after the host copy. On hardware the same call may stall the UI for the card's latency. That stall is an open physical question, not a reason to move the read into an interrupt.
