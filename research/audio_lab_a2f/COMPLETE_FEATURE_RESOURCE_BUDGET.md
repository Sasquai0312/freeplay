# A2F complete feature resource budget (§12, §13)

**Result:** the complete production-shaped Audio Lab (F6) fits beside every G6D feature with the full
2048 B reserve:

- merged-IR codegen (C1): extension 63 228 B, feature budget **+260 B**;
- per-file production codegen: −408 B, so it does not fit.

The F6 image was built, verified (`verify.py` PASS) and regression-tested. Core-only fit, reported
separately as §13 requires: core plus session (F3) fits on both codegens, +652 B per-file and
+1088 B merged-IR.

## Budget

Extension window 65 536 B, reserve 2048 B, so the extension may use up to 63 488 B.

| Config | Codegen | Extension | Delta vs F0 | Free | Reserve | Feature budget | Fits with reserve |
|---|---|---|---|---|---|---|---|
| F0 frozen G6D | per-file | 61 276 | — | 4260 | 2048 | +2212 | yes |
| F1 optimized G6D | merged-IR | 60 840 | −436 | 4696 | 2048 | +2648 | yes |
| F2 + core | merged-IR | 61 724 | +448 | 3812 | 2048 | +1764 | yes |
| F3 + session (core-only fit) | merged-IR | 62 400 | +1124 | 3136 | 2048 | +1088 | yes |
| F4 + UI floor | merged-IR | 63 016 | +1740 | 2520 | 2048 | +472 | yes |
| F5 + preview/Apply integration | merged-IR | 63 128 | +1852 | 2408 | 2048 | +360 | yes |
| **F6 complete** | **merged-IR** | **63 228** | **+1952** | **2308** | **2048** | **+260** | **yes** |
| F6 complete | per-file | 63 896 | +2620 | 1640 | 2048 | −408 | **no** |

Per-file rows for F2–F5 and the rejected internalized rows are in `LINKED_OPTIMIZATION_RESULTS.md` and
`results/configs.txt`. The cave is unchanged at 15 910 / 16 384 B in every configuration.

## RAM, heap and stack (F6)

| Resource | Use | Notes |
|---|---|---|
| CFW RAM (256 B region) | +0 B | Not expanded |
| `.data` / `.bss` | 0 B | Linker policy rejects writable sections |
| Heap: Genesis UI object | +4 B (3208 → 3212; chunk 3216 → 3220) | `asrc` in padding, `void *audio` appended |
| Heap: session object | 1256 B (chunk 1264), allocated once, on first use, after the pre-check | 2.3 % of the 54 108 B largest free chunk after stock import (emulator) |
| Stack | 232 B for tick → step → engine | 13 668 B between the main-loop SP and the heap limit (A2E) |

## Dependencies (F6)

| Symbol | Kind | Status |
|---|---|---|
| `fw_operator_new` | Stock allocator | Existing G6D symbol |
| `cfw_sample_get` | G6D slicer accessor (Route A) | Existing; A2E-validated |
| `fw_malloc_free_list`, `fw_heap_lo`, `fw_heap_hi` | Read-only addresses of newlib-nano state | **New** `symbols.ld` entries (literal-pool provenance in `ALLOCATION_SAFETY_REPORT.md`); `verify.py` accepts them as known symbols |
| `memset` | Byte loop in `genesis_audio.c` | New, 16 B |
| `PROJ_TEMPO` | Project tempo offset | Existing (`tap.c`, `mod.c`) |
| 64-bit compiler helpers | — | **None** (S1) |
| Unresolved placeholders | — | None: every extension object links with no undefined symbols |

## Functionality represented

Configurations F0–F5 each omit something. F6 contains everything listed below: the ten UI-floor
behaviours, the shared preview/Apply path, and the allocation pre-check
(`MINIMUM_UI_FOOTPRINT.md`). The Seed and Scale parameters are hidden for the Audio lab only.

| Config | Omits |
|---|---|
| F0, F1 | Audio Lab |
| F2 | Session, UI, events, pre-check |
| F3 | UI, events, pre-check |
| F4 | Preview/Apply hand-off, pre-check |
| F5 | Pre-check |
| **F6** | **Nothing** |

All existing Genesis labs and FreePlay features stay present and are regression-tested on the F6 image
(`FIRMWARE_BACKED_REGRESSION_RESULTS.md`).

## Against the §13 objectives

| Objective | Result |
|---|---|
| 500 B minimum recovery | Met: 880 B (S1 212 + C1 668 on the complete feature, no overlap) |
| 1024 B preferred | Not met with accepted changes. C2 internalize would add 780 B, but `verify.py` rejects it |
| 2048 B stretch | Not met |
| Complete feature fits with reserve and every existing feature | **Yes**, on merged-IR codegen, with 260 B to spare |

The complete feature fits only through C1. On the default per-file build it is 408 B over. Adopting
C1 as the production build mode is therefore a precondition; it is an owner decision
(`NEXT_PHASE_RECOMMENDATION.md`). No reserve or feature trade-off was made.
