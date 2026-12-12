# P1AS-R Linked Resource Report

Ceiling **63488** B. Reserve **2048** B (require margin ≥ 2048). Verifier `verify.py` sha256 `30019d8d…` (unchanged). Toolchain Clang 18.1.3. Codegen C1 `irmerge`.

## Linked sizes

| Mode | Ext B | Margin | tbb/tbh in .text | ppf sha256 | report sha256 |
|---|---|---|---|---|---|
| baseline | 60840 | +2648 | 19 (stock Genesis labs) | `774de1e7…` | `0d365e4f…` |
| capture | 61164 | +2324 | 19 | `48b0dd16…` | `0eb0f3a0…` |
| **present** | **61436** | **+2052** | 19 | `d2a869cb…` | `a9e1baa1…` |

Machine-readable: `results/linked_sizes.json`.

## Deltas

| Step | ΔB |
|---|---|
| baseline → capture | +324 |
| capture → present | +272 |
| baseline → present | +596 |

## Other resources

| Resource | Observation |
|---|---|
| Extension BSS for probe | None (UI fields / stack line) |
| Static / rodata | `"heap bad"` string + symbols |
| Stack | Format buffer ≤24 B on render path |
| Additional heap from probe | None by construction; activation audit 0 ext-LR malloc in capture |
| Full 2048 reserve | Preserved on present (+2052 ≥ 2048) |

## Compiler

Verified existing C1 configuration only. No further optimizations adopted solely for placement.
