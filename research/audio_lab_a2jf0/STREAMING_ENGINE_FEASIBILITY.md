# Streaming engine feasibility

## What the engine already does

`alr_process` in `research/audio_lab_a2c/src/al_rhythm_min.c` walks frames in order. It keeps `hop_fill`, `hop_energy_q`, `energy_ema`, `peak_energy`, and `last_onset_frame` in `alr_state`. It does not keep a PCM window. The default hop is `sample_rate / 100` (441 frames at 44100) and the minimum hop is 32.

`genesis_audio_step` already calls that function with at most `GA_CHUNK` (256) frames per tick, copied into `buf[GA_CHUNK * 2]`. Today the copy reads `ch0` and `ch1`. A file reader would fill that same buffer from `fw_file_read` and call `alr_process` with the same state object.

Access is sequential. Lookahead is one hop, and the hop state is the overlap. Complete PCM storage is not required. Frame statistics accumulate in `alr_state`. Phrase assignment in the current step function is `onset_frame / step_frames`. If the onset frames match, the step velocities match.

## Host result

`research/audio_lab_a2jf0/tools/a2jf0_stream.c` compiled the A2C engine unchanged. Four clicks in one second of mono PCM, then the same pattern interleaved as stereo. Chunk sizes were 1, 32, 255, 256, 257, 441, 1024, 4096, and the whole buffer.

Every chunk size produced the same onset frame, velocity, and MIDI note as the single full-buffer call. The 256-frame chunking produced the same 64 step velocities as the full buffer at 120 BPM (`step_frames = rate * 15 / 120`). A second 256-frame pass matched the first. Cancel before the feed returned `ALR_ERR_CANCELLED` and a zero event count. An output capacity of zero returned `ALR_ERR_CAPACITY` and published nothing.

The first onset was frame 3969 for a click at frame 4000, because the engine reports `frame - hop`. That offset was the same for every chunk size.

Host `sizeof(alr_state)` was 80 and `sizeof(alr_event)` was 12. Those are host sizes. The firmware layout was not measured.

## Boundaries

Chunk boundaries did not change results when the state object persisted and each frame was fed once, in order. A gap or an overlap would change them. The engine does not know that a chunk boundary happened.

`alr_process` returns `ALR_ERR_CAPACITY` if a call would emit more events than `out_cap`, after it has already advanced the frame state. A 256-frame chunk at a 441-frame hop emits at most one event, so the existing `GA_EV` of 4 is enough for that chunk size. A larger chunk with a tiny output cap is a failed acquisition and must not be published.

The A2F source narrows the hop accumulator and was not recompiled here. Its control flow is the same sequential walk. The host result is about that walk, not about native file I/O.

Log: `research/audio_lab_a2jf0/results/stream.txt`.
