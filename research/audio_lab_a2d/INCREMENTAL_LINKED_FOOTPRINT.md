# Incremental linked footprint (L0–L4)

## Method

Same G6D worktree + `link.py`. Experimental objects forced live via `--gc-keep a2d_rhythm_probe`. Retained symbols recorded in each `*_report.json`.

**Not** sums of unrelated object texts — deltas are full extension image size changes.

## Results

| Config | Contents | Ext | Δ vs L0 | Feature budget | Cave |
|---|---|---:|---:|---:|---:|
| **L0** | Unmodified G6D | 61276 | 0 | **2212** | 15910 |
| **L1** | + `al_rhythm_min` + aeabi extras + retain | 62448 | **+1172** | 1040 | 15910 |
| **L2** | L1 + min acquisition reader | 62928 | **+1652** | 560 | 15910 |
| **L3** | L2 + session lifecycle | 63400 | **+2124** | 88 | 15910 |
| **L4** | L3-shaped + diag pack (retain L4) | 63388 | **+2112** | **100** | 15910 |

L4 is slightly smaller than L3 because the L4 retain root exercises fewer session paths (no cancel/double-begin), so GC drops a bit more — both remain under budget.

## Dependencies retained

Rhythm pulls `__aeabi_uldivmod` / `__aeabi_ul2f` (compiler runtime). `memset` via `a2d_string.c`. Existing `genesis_aeabi` covers memcpy family.

## Overhead vs 924 B object text

L1 linked Δ **1172** − object text **924** ≈ **248 B** glue/runtime/alignment (retain + aeabi + string + padding).

## Room for future UI / Preview / Apply

After L4: **100 B** feature budget. Production Audio Lab UI is **not** in budget. Treat UI/Apply as a separate capacity problem.

## Executable placement acceptance (L4)

- Complete diagnostic experimental config fits: **yes**
- 2048 reserve preserved: **yes**
- Required deps resolve; rhythm symbols retained: **yes**
- No region overlap / no Genesis feature removal: **yes** (additive experimental objects only)
- No flashable package produced: **yes**

**E2 for L4 experimental diagnostic stack: PASS (measured dry-link).**
