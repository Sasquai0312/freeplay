# A2J-H0 host snapshot feasibility

The host program `tools/host_snapshot.c` links the existing S1 rhythm engine (`research/audio_lab_a2f/src/al_rhythm_s1.c`) and the same validator that the measurement image compiles (`src/snapshot_load.c`). It reads a fixture, quantizes onsets with the device formula `onset_frame / step_frames + 0.5`, stores the grid in an 80-byte record, and reads the grid back after the PCM buffer is no longer an input to that step. Nothing here ran on a device.

```text
clang -DA2JH0_HOST -I research/audio_lab_a2c/include -O2 -Wall -Wextra -Werror \
  research/audio_lab_a2jh0/tools/host_snapshot.c \
  research/audio_lab_a2f/src/al_rhythm_s1.c -o /tmp/a2jh0-host -lm
/tmp/a2jh0-host /tmp/a2e-fixtures/a2e_rhy_clean.wav
/tmp/a2jh0-host /tmp/a2h-fixtures/a2h_multi.wav
```

Both runs printed `host_result PASS`.

## Fixtures

| Fixture | Rate | Channels | Frames | Occupied steps at 120 BPM, sensitivity 0.55 | Engine events |
|---|---:|---:|---:|---:|---:|
| `/tmp/a2e-fixtures/a2e_rhy_clean.wav` | 44,100 | 1 | 88,200 | 7 | 7 |
| `/tmp/a2h-fixtures/a2h_multi.wav` | 44,100 | 1 | 88,200 | 4 | 5 |

`a2h_multi` emitted five events and kept four steps. Two onsets fell in one step, and the quantizer keeps the first. That is the current device rule.

The clean-fixture velocities were steps 2, 4, 6, 8, 10, 12, and 14, with values 127, 126, 126, 126, 126, 126, and 126. A second pass matched the first, including the event count. The PCM was not an input to the compare.

## Controls

| Change | Result on these fixtures |
|---|---|
| Repeat the same analysis | Identical grid |
| Tempo 120 to 90 | Different grid. A stored snapshot does not answer this edit. |
| Sensitivity 0.15 to 0.95 | Same grid on both files. The record still carries sensitivity, because the device binding treats an edit as a new analysis. |
| Root 60 to 67, gate 360 to 240, clamp 1..127 to 40..100 | Same onset count. First note moved from 60 to 67. First velocity moved from 127 to 100. The PCM was not read again. |

## Record checks

The 80-byte record round-tripped the velocities. A flipped velocity byte, a 79-byte buffer, version 2, and a phrase length of 0 were rejected. The checksum is FNV-1a over the first 76 bytes. It detects that accidental change. It does not authenticate the record.

## Limit

This is host evidence that the current quantization can be stored without the PCM. It is not evidence that a Play+ loaded the record, previewed it, or applied it.
