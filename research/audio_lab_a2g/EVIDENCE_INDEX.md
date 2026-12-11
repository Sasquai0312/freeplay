# A2G evidence index

Evidence classes:
- **S:** static (disassembly, link maps, source);
- **E:** emulator (Unicorn virtual Play+, or stock machine code in isolated Unicorn);
- **H:** host;
- **D:** physical device. A2G has none.

## Documents

| Document | Topic |
|---|---|
| `A2G_ALLOCATION_SAFETY_REPORT.md` | Phase report, decisions, closeout A–T |
| `C1_BUILD_REPRODUCIBILITY.md` | §5 frozen C1 definition, eight builds, path-independent reproduction, C1 versus per-file |
| `INTERRUPT_CALL_TARGET_INVENTORY.md` | §7 whole-program interrupt indirect-call inventory |
| `ALLOCATOR_REACHABILITY_ANALYSIS.md` | §8 allocator reachability per execution context |
| `HEAP_CAPACITY_CHECK_AUDIT.md` | §9 the A2F check defect and the A2G fail-closed check |
| `SAFE_ALLOCATION_STRATEGY_COMPARISON.md` | §10 strategies A–D; A selected |
| `ALLOCATION_RACE_TEST_RESULTS.md` | §12 injected interleavings |
| `SESSION_LIFETIME_VALIDATION.md` | §13 ownership chain and lifecycle |
| `SOURCE_INVALIDATION_VALIDATION.md` | §14 source lifecycle: native import and native deletion |
| `NATIVE_APPLY_VALIDATION_PLAN.md` | §15 boundary and offline plan (NOT_TESTED) |
| `LINKED_RESOURCE_RECHECK.md` | §16 63 256 B, +232 B, verify PASS |
| `HARDWARE_PREFLIGHT_PLAN.md` | §17 proposal (not executed) |
| `ACCEPTANCE_GATE_MATRIX.md` | §18 G1–G9 |
| `NEXT_PHASE_RECOMMENDATION.md` | §19/§20 and the next steps |

## Sources, tests and tools

| Path | Class | Content |
|---|---|---|
| `src/genesis_integration/` | S | A2G Audio Lab integration: `genesis_audio.c`/`.h` (strategy A), UI patch, `symbols.ld` and `target.json` patch, `sys/string.h` |
| `src/patches/c1_build_irmerge.patch` | S | Frozen C1 `build.py` patch |
| `tools/a2g_build.sh`, `tools/artifact_hashes.py` | S | Isolated-worktree build with provenance; artifact hashing |
| `tools/irq_inventory.py`, `tools/armprog.py` | S | Whole-program recovery, symbolic register tracking (IT-block phi), interrupt inventory |
| `tools/slot_writers.py` | S | Whole-image linear sweep for writers of fixed RAM slots |
| `tools/irq_first_level_table.py` | S | First-level site table from the inventory JSON |
| `tests/a2g_isr_observe.py` | E | Forced invocation of all 161 handlers with allocator hooks (supporting only) |
| `tests/a2g_heap_check_unicorn.py`, `tests/a2g_alloc_driver.c` | E (stock code) | Differential, malformed, injected-race and corruption tests against the stock allocator |
| `tests/ga_session_unicorn.py`, `tests/ga_session_driver.c` | E | A2F session suite on the A2G session source |
| `tools/a2g_audio_lab_vdev.py` | E | Full UI walkthrough (R2) on F6g, with the `_malloc_r` audit and the native import and deletion cases |

## Results

| Path | Class | Content |
|---|---|---|
| `results/builds/<label>/` | S/E | Provenance, artifact hashes, build and verify logs for F0p, F1a, F1b, F6p, F6a, F6b, F6g, F6h |
| `results/mapdiff_*.txt` | S | Symbol diffs: per-file versus C1, A2F versus A2G |
| `results/irq/irq_inventory.json`, `irq_inventory_run.log` | S | Inventory (4 000 interrupt-reachable sites; 38 first-level) |
| `results/irq/manual_resolutions.json` | S | 11 manual groups with evidence and residuals |
| `results/irq/first_level_sites.md` | S | First-level table |
| `results/irq/isr_observation.json` | E | Forced-handler observation |
| `results/heap_check/` | E | 26/26 |
| `results/ga_session_arm.txt` | E | 29/29 |
| `results/s1/` | H, E | S1 host 3125/3125 (both `-O2` and `-O0`); ARM 324/324 |
| `results/r2_audio_lab_vdev/` | E | R2 log, JSON and screenshots (31/31) |
| `results/genesis_emu/` | E | G5C-2 and G6D scale/seed on F1a and F6g; 8-lab run on F6g |
| `results/a2e_repro/` | E, H | A2E firmware-backed experiment reproduced on G6D (33/33; `comparison_with_a2e.txt`: identical to the committed A2E results) |

## Reproduce (emulator and host only; never flash)

Requires `PlayPlus_v1.3.0.ppf` (SHA-256 `535a903d…94876`) at the repository root and a G6D worktree
at `/tmp/freeplay-g6d` (`git worktree add /tmp/freeplay-g6d 5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c`).

```bash
I=$PWD/research/audio_lab_a2g/src/genesis_integration
# C1 builds (candidate .ppf under the output directory: emulator use only, delete afterwards)
research/audio_lab_a2g/tools/a2g_build.sh F6 irmerge /tmp/a2g-wt/F6g /tmp/a2g-build/F6g $I
research/audio_lab_a2g/tools/a2g_build.sh F6 irmerge /tmp/a2g-wt/deep/path/F6h /tmp/a2g-build/F6h $I
research/audio_lab_a2g/tools/a2g_build.sh F0 irmerge /tmp/a2g-wt/F1a /tmp/a2g-build/F1a
# heap check, session tests, S1
python3 research/audio_lab_a2g/tests/a2g_heap_check_unicorn.py --tree /tmp/a2g-wt/F6g --stock PlayPlus_v1.3.0.ppf --out /tmp/a2g-heapcheck
python3 research/audio_lab_a2g/tests/ga_session_unicorn.py --a2f /tmp/a2g-wt/F6g --g6d /tmp/freeplay-g6d --fixtures <A2E fixtures>
research/audio_lab_a2f/tools/s1_equiv.sh /tmp/a2g-s1 3000
python3 research/audio_lab_a2f/tests/s1_arm_unicorn.py --tree /tmp/freeplay-g6d --out /tmp/a2g-s1arm
# interrupt inventory (boot snapshot from genesis_emu_regress.sh or the R2 walkthrough)
python3 research/audio_lab_a2g/tools/irq_inventory.py <F6 ppf> <boot.snap> --pins research/audio_lab_a2g/results/irq/manual_resolutions.json --out <dir>
python3 research/audio_lab_a2g/tests/a2g_isr_observe.py <F6 ppf> <boot.snap> <dir>/irq_inventory.json --out <dir>
# UI walkthrough and Genesis suites
python3 research/audio_lab_a2g/tools/a2g_audio_lab_vdev.py /tmp/a2g-build/F6g/PlayPlus_FreePlay_01.ppf --fixtures <A2E fixtures> --out <out>
research/audio_lab_a2f/tools/genesis_emu_regress.sh /tmp/a2g-build/F6g/PlayPlus_FreePlay_01.ppf F6g <out>
# eight-lab G5C-2 run: the frozen suite plus research/audio_lab_a2f/tests/g5c2_interact_8lab.patch, applied to a copy
```

A2E fixtures: `make -C research/audio_lab_a2e BUILD=/tmp/a2g-a2e fixtures` (written to `/tmp/a2g-a2e/fixtures`).

Toolchain: Ubuntu clang/LLVM 18.1.3, Python 3.12.3, Unicorn 2.1.4, Capstone 5.0.7, NumPy 1.26.4.
