# R6 — Minimal monophonic pitch engine

## Scope

Experimental `al_pitch_min` (downsampled AMDF + amplitude onset). Frozen A1 YIN **unchanged**.

## Profiles

| Profile | Pitch range | Window / ring | Code (Oz text) | Working mem | Complexity | Notes |
|---|---|---|---:|---:|---|---|
| Bassline (advertised) | MIDI **24–48** supported (`min_hz=32.703`) | ~2.2 periods @ ds=4; state **2144 B** | **1718 B** | 2144 B incl. ring | O(n·τ) per hop | Dev bass F1=1.00 |
| Melody probe | raised band, ds=2 | same struct | same object | 2144 B | higher hop rate | Dev F1=0.545 — **accuracy loss** |
| Rhythm-only | n/a | see R5 | 924 B | 80 B | low | Separate engine |

## Accuracy

| Fixture | F1 | Notes |
|---|---:|---|
| `bass_clean` (24,31,36,43) | 1.000 @ 100 ms onset tol | Development only |
| `melody_mid` (60,64,67) | 0.545 | Outside strong bass design; fragmentation |

vs A1 YIN: compact engine trades robustness (polyphony, wide range, noisy pitch) for memory. **Do not** claim A1 holdout parity.

## Memory vs A1

A1 scratch 41280 B → bass probe state 2144 B (~19× smaller). Still needs verified native home.

## Object budget

1718 B < 2212 tip feature budget (object text). Combined with rhythm 924 → 2642 > 2212 — dual profile in one tip image needs GC proof or further cuts.

## Risks

Octave/AMDF wander mitigated by silence-gated note hold — hurts legato pitch changes without gaps. Fresh holdouts required before any product claim.
