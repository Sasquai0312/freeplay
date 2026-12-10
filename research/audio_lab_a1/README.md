# Genesis Audio Lab — Phase A1 (host-only)

Portable offline PCM → MIDI-compatible event engine. No firmware build, flash, or native acquisition.

## Baseline

- Branched from A0 `cursor/audio-lab-a0-feasibility` @ `e46de7a`
- A0 decision: `AUDIO_LAB_FEASIBILITY_PARTIAL`

## Reproduce

```bash
cd research/audio_lab_a1
make fixtures   # synthetic WAV + ground-truth JSON
make test       # unit tests
make eval       # accuracy + acceptance report → results/eval_report.json
make genesis-regression  # existing Genesis host tests unchanged
make asan       # gcc ASan/UBSan when clang RT unavailable
```

CLI (host audition only — not native Play+ export):

```bash
./bin/audio_lab analyze fixtures/dev/sine_m69_44100.wav --mode melody --json out.json
./bin/audio_lab analyze fixtures/dev/rhythm_4_120.wav --mode rhythm --json out.json
./bin/audio_lab convert fixtures/dev/melody_asc.wav --mode melody --bpm 120 --steps 64 --fit --mid out.mid --json out.json
```

## Layout

| Path | Role |
|---|---|
| `include/audio_lab.h` | Portable public API |
| `src/` | Core DSP (no OS / firmware) |
| `host/` | WAV reader + CLI |
| `tools/` | Fixture generator + eval |
| `tests/` | Unit tests |
| `fixtures/dev` | Development set |
| `fixtures/holdout` | Held-out evaluation (not used for tuning) |
| `results/` | Machine-readable reports |

## Decision

See `A1_IMPLEMENTATION_REPORT.md`.
