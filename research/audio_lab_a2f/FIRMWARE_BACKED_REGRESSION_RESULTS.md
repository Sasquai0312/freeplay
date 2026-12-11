# A2F firmware-backed and frozen regression results

The firmware-backed results come from the real stock Play+ v1.3.0 image plus the CFW extension,
executed in Unicorn. They are emulator results, not device results. No image was flashed or released.
Candidate `.ppf` files existed only under `/tmp` and were deleted after the runs.

## 1. Reproduced A2E baseline (§4)

| Check | Committed A2E | A2F reproduction | Evidence |
|---|---|---|---|
| Stock SHA-256 | `535a903d…94876` | same | `results/repro/a2f_repro_make.log` |
| G6D image (unchanged `5fbdddf`) | `b2150ceb…9121`, `verify.py` PASS, 43/43 | same SHA, PASS, 43/43 | `results/repro/g6d_build_verification.md` |
| AEABI check | corrected PASS, A2D FAIL | corrected 208/208 + 108/108 PASS; A2D 0/208, 1/108 FAIL | same log |
| L4c dry link | 63 404 B, +84 | 63 404 B, +84 | same log |
| L5 / L5c | −4 / 63 508 B, −20 | −4 / 63 508 B, −20 | same log |
| Firmware-backed experiment | 33/33 | 33/33. The only differences from the committed files are the image path, wall time and two boot-progress console lines | `results/repro/a2e_results_vs_committed.diff` |

The A2E reproduction writes into `research/audio_lab_a2e/results/`. Those files were restored
afterwards, and the copies are kept under `results/repro/`. No frozen reference was changed.

## 2. Frozen host regressions

| Suite | Result | Evidence |
|---|---|---|
| A1 portable DSP | PASS | `results/frozen_regressions.log` |
| A2C frozen and end-to-end | PASS | same |
| A2D frozen and end-to-end (host mock reader) | direct and session F1 1.0000, hard 0.5714 (as committed) | same |
| Genesis host (`make -C genesis test`) on G6D | all Genesis, evolution and evolution-session tests passed | same |
| Genesis host on the integrated tree (with `al_rhythm.c`, `genesis_audio.c` and the `sys/string.h` include) | all passed | `results/genesis_host_candidate.log` |

## 3. S1 engine

| Test | Result | Evidence |
|---|---|---|
| Host, frozen vs S1, `-O2` and `-O0` | 3125/3125 cases identical; 1 277 934 identity checks, 0 mismatches | `results/s1_host_equivalence.txt` |
| ARM Thumb-2 differential (Unicorn) | 324/324 bit-identical; 2721 events compared; 64-bit helper calls: frozen 56 936, S1 0 | `results/s1_arm_equivalence.txt` |
| R1: A2E firmware-backed experiment with the S1 harness on G6D | 33/33; harness 2666 → 2454 B; all 16 analyses bit-exact to host | `results/r1_a2e_harness_s1/` |

## 4. Candidate images

Each image was built with the production builder (`CFW_SKIP_LLD=1`, which uses `link.py`), checked
by `verify.py` and run against the builder's own emulated end-to-end suite. That suite is
`cfw/tests/emu_slice.py` (menu and Slice, 43 checks).

| Image | Contents | Codegen | Extension | `verify.py` | Slice/menu | Image SHA-256 |
|---|---|---|---|---|---|---|
| F1m | G6D | irmerge (C1) | 60 840 B | PASS | 43/43 | `774de1e7…be7e` |
| F1int | G6D | irint (C2) | 59 704 B | **FAIL** (`tbb` at `0x601959e6`) | 43/43 | `9f0dd602…64c7` |
| F6m | complete Audio lab feature | irmerge (C1) | 63 228 B | PASS | 43/43 | `aa432e80…0d95` |

Rebuilding F6m after moving `string.h` to `cfw/src/sys/` gave the same image SHA.

## 5. Genesis emulator suites

These are the frozen G6D diagnostics, run unchanged from the G6D tree
(`tools/genesis_emu_regress.sh`): G5C-2 interaction (`research/g5c_2/diagnostics/g5c2_interact.py`)
and G6D scale/seed (`research/g6d/diagnostics/g6d_scale_seed.py`, 44/44 in the committed G6D report).

| Image | G5C-2 interaction | G6D scale/seed |
|---|---|---|
| F0 (G6D, per-file codegen) | 84/84 | 44/44 |
| F1m (G6D, C1) | 84/84 | 44/44 |
| F6m (complete feature, C1) | 81/84 unadapted; **85/85** with the eighth-lab adaptation | 44/44 |

The three unadapted F6m failures are `tap wrap to melody`, `back on turing` and `focus evolve`. The
suite assumes that seven taps of the lab key wrap from the last lab back to Melody. F6 adds Audio as
the eighth lab, so the seventh tap lands on Audio and the following focus and back checks start from
the wrong lab. `tests/g5c2_interact_8lab.patch` adds one tap that checks the Audio lab title and then
wraps. Nothing else changed. With it, F6m passes all 85 checks, including every original check.

Logs: `results/genesis_emu/{F0,F1m,F6m}_*.log`.

## 6. Audio lab and session (F6m)

| Test | Result | Evidence |
|---|---|---|
| Session and pre-check ARM unit tests | 29/29; chunk sweep 64–1024 frames | `results/ga_session_arm.txt` |
| R2 Audio lab UI workflow on the F6m image | 26/26. Covers all ten UI-floor behaviors, Apply confirmation up to the offline boundary, one allocation, 0 edits, 0 applies, source PCM unchanged | `results/r2_audio_lab_vdev/` |

## Scope

Everything above ran on a host or in emulation. Instruction counts are emulator counts, not device
times. Physical-device allocation, timing and Apply remain untested, and no hardware claim is made.
