# Pitch algorithm comparison

## Candidates implemented

| Algo | API | Complexity | Scratch |
|---|---|---|---|
| **YIN** (default) | `al_pitch_yin` | O(W²) difference + CMND | `work[W]` floats |
| Normalized ACF | `al_pitch_nacf` | O(W²) | `work[W]` floats |

Spectral flux / MPM / FFT peak not required for A1 default after resource/accuracy tradeoff (A0 deferred spectral flux).

## Measured comparison (dev clean sines, host)

From `results/eval_report.json` → `pitch_algo_comparison`:

| Fixture | YIN stable pitch hit | NACF stable pitch hit |
|---|---|---|
| sine_m24..m69 (11 files) | **11/11** | 6/11 (failures concentrated on low bass / some rates) |

YIN also showed similar host runtime (~55–60 ms on 0.6 s @ 44.1 kHz in this environment).

## Selection rationale

1. Accuracy on bass-priority range (MIDI 24–48) favored YIN.
2. Confidence from CMND maps cleanly to `pitch_conf_min`.
3. Implementation size modest; shares window scratch with analyzer.
4. NACF retained for A/B and research (`--algo nacf`).

## Octave handling

Analyzer includes a conservative lower-octave re-probe when confidence is mid-range; sets `AL_WARN_OCTAVE_CORRECTED` when applied. Weak-fundamental fixtures may still prefer harmonic pitches — documented as challenging.

## Polyphonic limitation

Monophonic estimators return a single F0. Mixed intervals (`poly_c3_g3`) may track one partial; never treat output as a chord transcription.
