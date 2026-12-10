# Offline rhythm analysis results

## Classes of input

| Class | Used? | Result |
|---|---|---|
| Host synthetic fixtures | Yes | Clean F1 1.00; hard 0.57 |
| Mock native reader (`a2d_reader` over host PCM) | Yes | Bit-identical onsets/velocities vs direct `alr_process` |
| Genuine firmware-backed offline | **No** | Stock PPF missing |
| Physical hardware | Out of scope | — |

## E2E (host)

`results/offline_rhythm_e2e.txt`:

- Clean: direct and session paths F1 **1.0000**, hyp=7, onset/velocity match  
- Hard: both F1 **0.5714** (limitation preserved, not tuned)  
- Session reuse after cancel/finish exercised without extra heap  

## Musical quality

Historical A2C expectations reproduced. Resource fit ≠ production musical readiness.
