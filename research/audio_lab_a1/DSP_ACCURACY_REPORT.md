# DSP accuracy report

Source of truth: `results/eval_report.json` (regenerate with `make eval`).

Host desktop only. Not Play+ runtime proof.

## Hard acceptance (development set)

| Criterion | Target | Actual | Pass |
|---|---|---|---|
| Clean isolated tone MIDI pitch | ≥ 98% | **100%** (11/11) | Yes |
| Clean monophonic phrase F1 (50 ms, pitch) | ≥ 90% | **1.0** (`melody_asc`) | Yes |
| Clean rhythm transient F1 (20 ms) | ≥ 95% | **1.0** (`rhythm_4_120`) | Yes |
| Digital silence → no notes | Yes | Yes | Yes |
| Determinism | Yes | Unit-tested | Yes |
| Malformed WAV rejection | Yes | Unit-tested | Yes |
| 16/32/64 host mapping | Yes | Convert smoke + unit map test | Yes |
| Cancellation | Yes | Unit-tested | Yes |
| Sanitizer | No faults | gcc ASan/UBSan pass; clang ASan skipped | Partial env |

## By category (dev, YIN)

| Category | Notes |
|---|---|
| clean_tone | Pitch hit 11/11; rare extra split on m28 (F1 0.67) with correct pitch still present |
| melody | F1 1.0 on ascending phrase |
| rhythm | F1 1.0 on 4-on-floor clicks |
| bassline | Saw/square/repeats F1 1.0 |
| silence | 0 notes |
| challenging | clipped/weak_fund/noise/phase-cancel acceptable; **vibrato over-segments** (F1 0.25); bend soft; poly soft |

## Holdout (not used for tuning)

| Fixture | Result |
|---|---|
| melody_desc | F1 ≈ 0.67 (over-segmentation) |
| rhythm_8_100 | F1 0.875 |
| silence2 | OK |
| sine_m28 | Pitch present; possible split (F1 0.67) |

Holdout misses do **not** overturn hard acceptance, but they bound generalization claims.

## Velocity

Ordering follows onset/energy magnitude on rhythm clicks (qualitative). Not original MIDI velocity recovery.

## Timing

`al_note` keeps `onset_frame` / `duration_frames`. Mapper can preserve elapsed time at destination BPM or fit into pattern; native Apply path should keep `quantize=1`.
