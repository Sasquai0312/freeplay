# Resource feasibility for future correction

## Measured existing (unchanged this phase)

| Budget | Value |
|---|---|
| Feature margin | 632 B |
| Cave remaining | 446 B |
| Protected reserve | 2 048 B (untouched) |
| CFW region | 256 B (no growth) |
| Startup wrapper | 28 B (already linked) |
| Session payload | 84 B |

## Estimated future correction cost

| Item | Estimate | Class |
|---|---|---|
| Remove/bypass backward-time ownership arm | −8 to +16 B net | Estimated |
| Optional explicit reset-status read | +12 to +40 B if added later | Estimated; not required for minimal A |
| New persistent fields | **0** (forbidden / unnecessary) | — |
| Allocator changes | **0** (forbidden) | — |

Minimal A/C fits comfortably inside remaining cave and feature margin. No reserve reduction. No unrelated section optimization.

## Leak cost if uncorrected (measured)

~6.5 KB abandoned chunk bytes per full-chain wrap (estimate long-uptime impact in `LONG_UPTIME_RESOURCE_ASSESSMENT.md`).
