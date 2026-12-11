# A2F evidence index

All paths are relative to `research/audio_lab_a2f/`. Images (`.ppf`) are never committed. The stock
`PlayPlus_v1.3.0.ppf` (SHA-256 `535a903d…94876`) is gitignored and only read.

## Reports

| File | Content |
|---|---|
| `A2F_CAPACITY_RECOVERY_REPORT.md` | Phase report and structured closeout (A–R) |
| `ARITHMETIC_EQUIVALENCE_REPORT.md` | S1: domain, bounds proof, host and ARM equivalence |
| `LINKED_OPTIMIZATION_RESULTS.md` | Individual and combined savings; F0–F6 on three codegen bases |
| `GENESIS_FOOTPRINT_RECOVERY.md` | S3: accepted C1, rejected C2 and others |
| `SHARED_EVENT_INFRASTRUCTURE.md` | S2: Audio lab as a Genesis event producer |
| `MINIMUM_UI_FOOTPRINT.md` | S4: the ten UI-floor behaviors, footprint, Apply boundary |
| `COMPLETE_FEATURE_RESOURCE_BUDGET.md` | Budget, RAM, heap, stack, dependencies per configuration |
| `ALLOCATION_SAFETY_REPORT.md` | S5: fatal path, pre-check, concurrency, pointer storage |
| `SESSION_OWNERSHIP_REPORT.md` | S6: ownership, bounds, cancel and invalidation, chunk sweep |
| `FIRMWARE_BACKED_REGRESSION_RESULTS.md` | Reproduction, frozen and candidate regressions |
| `ACCEPTANCE_GATE_MATRIX.md` | Gates S1–S9 and both decisions |
| `NEXT_PHASE_RECOMMENDATION.md` | Owner decisions and the restricted follow-up |

## Source

| File | Content |
|---|---|
| `src/al_rhythm_s1.c` | S1 engine (two-line change from `audio_lab_a2c/src/al_rhythm_min.c`) |
| `src/genesis_integration/genesis_audio.{c,h}` | Session object, pre-check, `memset` (target `cfw/src/`) |
| `src/genesis_integration/genesis_ui_audio_lab.patch` | Audio lab in `cfw/src/genesis_ui.c` (against G6D `5fbdddf`) |
| `src/genesis_integration/target_symbols.patch` | `symbols.ld` (+3 read-only symbols) and `target.json` (sources) |
| `src/genesis_integration/string.h` | Freestanding header (target `cfw/src/sys/`, added to the target's include list) |
| `src/patches/f1_build_ir_codegen.patch` | C1/C2 opt-in codegen in `cfw/tools/build.py` |

To rebuild the integrated tree: check out G6D `5fbdddf` in a worktree; apply both patches and the
`build.py` patch; copy `genesis_audio.{c,h}` to `cfw/src/`, `string.h` to `cfw/src/sys/`,
`src/al_rhythm_s1.c` to `genesis/engine/al_rhythm.c`, and `audio_lab_a2c/include/al_rhythm_min.h` to
`genesis/include/`; then add `"../../src/sys"` to the target's `include` list.

## Tests and tools

| File | Purpose |
|---|---|
| `tests/s1_equiv_host.c`, `tools/s1_equiv.sh` | Host equivalence (frozen vs S1) |
| `tests/s1_arm_driver.c`, `tests/s1_arm_unicorn.py` | ARM differential, helper audit, profile |
| `tests/ga_session_driver.c`, `tests/ga_session_unicorn.py` | Session and pre-check ARM unit tests, chunk sweep |
| `tests/g5c2_interact_8lab.patch` | The only change to the frozen G5C-2 suite for 8 labs |
| `tools/a2f_audio_lab_vdev.py` | R2: Audio lab UI workflow on the F6 image |
| `tools/genesis_emu_regress.sh` | Frozen G6D Genesis emulator suites on one image |
| `tools/isr_alloc_reach.py` | Exception-handler → allocator reachability |
| `tools/alloc_safety_static.py` | Allocator lock, OOM flag, call sites |
| `tools/measure_configs.py`, `tools/dry_link_variant.py`, `tools/map_diff.py` | F0–F6 dry links, codegen variants, map diffs |
| `tools/link_harness_s1.py` | A2E harness with the S1 engine (R1) |
| `tools/write_measurements.py` | `results/a2f_measurements.json` |

## Results

| Path | Content |
|---|---|
| `results/a2f_measurements.json` | Machine-readable summary |
| `results/configs.{json,txt}`, `results/mapdiff_*.txt`, `results/section_sizes.txt` | Configuration sizes and symbol and section diffs |
| `results/builds/{F1m,F1int,F6m}/` | Build logs and build-report summaries (the `link.map` files are gitignored repository-wide; regenerate them with the build command below) |
| `results/s1_*` | S1 host and ARM results |
| `results/ga_session_*` | Session ARM tests |
| `results/r1_a2e_harness_s1/` | A2E experiment with the S1 harness on G6D |
| `results/r2_audio_lab_vdev/` | R2 log, JSON and screenshots |
| `results/genesis_emu/` | G5C-2 and G6D scale/seed suites on F0, F1, F6 |
| `results/alloc_safety_static.txt`, `results/isr_alloc_reach.json` | Allocation-safety static evidence |
| `results/repro/` | A2E reproduction (make log, vdev results, diff against committed) and G6D build verification |
| `results/frozen_regressions.log`, `results/genesis_host_candidate.log` | Frozen and candidate host suites |

## Reproduce (emulator only)

```bash
# S1
research/audio_lab_a2f/tools/s1_equiv.sh
python3 research/audio_lab_a2f/tests/s1_arm_unicorn.py
# configurations (no .ppf written)
python3 research/audio_lab_a2f/tools/measure_configs.py --g6d <G6D tree> --a2f <integrated tree>
# candidate image (writes a .ppf to <dir>: emulator use only, never flash or commit)
CFW_EXT_CODEGEN=irmerge CFW_SKIP_LLD=1 python3 cfw/tools/build.py cfw/targets/playplus-1.3.0/target.json --out <dir>
# session unit tests, UI workflow, Genesis suites, interrupt reachability
python3 research/audio_lab_a2f/tests/ga_session_unicorn.py --a2f <integrated tree> --g6d <G6D tree> --fixtures <A2E fixtures>
python3 research/audio_lab_a2f/tools/a2f_audio_lab_vdev.py <dir>/PlayPlus_FreePlay_01.ppf --fixtures <A2E fixtures> --out <out>
research/audio_lab_a2f/tools/genesis_emu_regress.sh <dir>/PlayPlus_FreePlay_01.ppf F6m <out> <G6D tree>
python3 research/audio_lab_a2f/tools/isr_alloc_reach.py <ppf> <boot snapshot> --out <json>
```

Toolchain: Ubuntu clang/LLVM 18.1.3 (`clang`, `llvm-link`, `opt`), Python 3.12.3, Unicorn 2.1.4,
Capstone 5.0.7, NumPy 1.26.4.
