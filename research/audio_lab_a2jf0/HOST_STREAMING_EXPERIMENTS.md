# Host streaming experiments

## Build

The harness is `research/audio_lab_a2jf0/tools/a2jf0_stream.c`. It compiles `research/audio_lab_a2c/src/al_rhythm_min.c` unchanged.

```text
gcc -O2 -Wall -Wextra -I research/audio_lab_a2c/include \
  -o /tmp/a2jf0_stream \
  research/audio_lab_a2jf0/tools/a2jf0_stream.c \
  research/audio_lab_a2c/src/al_rhythm_min.c
/tmp/a2jf0_stream
```

| File | SHA-256 |
|---|---|
| `tools/a2jf0_stream.c` | `f60e90e70759bf00feaa89049982dff494436b9c88878ede3576b957d7840d3d` |
| `research/audio_lab_a2c/src/al_rhythm_min.c` | `ef886719574c518fca13bf47a5aa0c4003f3a5449014d82c9d09bceaf0083116` |

The log is `results/stream.txt`. Exit status 0. Failures 0. Host `alr_state` is 80 bytes. Host `alr_event` is 12 bytes.

## Cases

Mono and stereo click trains, one second at 44100 Hz, clicks at frames 4000, 12000, 20000, and 30000. Compared a single `alr_process` of the whole buffer with chunk sizes 1, 32, 255, 256, 257, 441, 1024, 4096, and 44100.

| Check | Result |
|---|---|
| Onset frame, velocity, MIDI note | Identical across chunk sizes and channel counts |
| Step velocities at 256-frame chunks, 120 BPM | Identical to the full buffer |
| Second pass | Identical |
| `alr_process` with output capacity 0 | `ALR_ERR_CAPACITY`, zero events |
| `alr_cancel` before the feed | `ALR_ERR_CANCELLED`, zero events |
| Envelope accepts | PCM16 mono; PCM16 stereo whose data offset is not 44 |
| Envelope rejects | float, 24-bit, 8-bit, truncated range, odd data length, 6 channels |

The full pass emitted 4 events. The first onset was frame 3969, velocity 127, which is the engine's `frame - hop` report for a click at 4000. Chunking did not move it.

## Limits

The disposable card WAVs from S0C were not replayed through this harness. The synthetic clicks exercise the same sequential walk. No numerical disagreement appeared, so there was no tolerance to apply.

This run does not open a native file, does not link firmware, and does not show that `fw_file_read` can feed the buffer. The A2F accumulator narrowing was not recompiled.
