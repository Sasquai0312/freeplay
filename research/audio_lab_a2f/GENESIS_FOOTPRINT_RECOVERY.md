# A2F S3: behavior-preserving Genesis footprint recovery

**Result:** one accepted change, merged-IR codegen (C1). It recovers 436 B on G6D and 668 B on the
complete feature, with no source change to any existing Genesis or FreePlay file. The regression
results for both candidate images are in `FIRMWARE_BACKED_REGRESSION_RESULTS.md`.

## Accepted: C1 merged-IR codegen (production-compatible compiler optimization / link-time optimization)

- **What it does.** `build.py` gains an opt-in `CFW_EXT_CODEGEN=irmerge` mode
  (`src/patches/f1_build_ir_codegen.patch`). Each extension source is compiled to LLVM bitcode with
  the target's own flags. The files are then joined with `llvm-link` and compiled once with
  `clang -Oz`. The linker, cave, hooks, symbol policy and `verify.py` are unchanged, and the default
  build path is untouched.
- **Why it is new.** G5E explored source-level size work per file. Cross-file inlining, constant
  pooling and outlining were not available to the per-file build. See the mechanism table in
  `LINKED_OPTIMIZATION_RESULTS.md` §2.
- **Targeted evidence.** The per-symbol map diff (`results/mapdiff_F0_F1_irmerge.txt`), and
  `verify.py` on the full image: every relocation, literal and address check, plus "0 bytes outside
  cave+hooks".
- **Full regression evidence.** Each image is run through:
  - the build-integrated suite: `verify.py` plus the 43-test menu and Slice emulation suite,
    `cfw/tests/emu_slice.py`;
  - the frozen G6D Genesis emulator suites, run unchanged on the same image: the G5C-2 interaction
    suite and the G6D scale/seed suite (`tools/genesis_emu_regress.sh`, results in
    `results/genesis_emu/`).

  See `FIRMWARE_BACKED_REGRESSION_RESULTS.md` for the per-image table.

  The Genesis host suites also pass on the candidate tree: Genesis, evolution and evolution session
  (`results/genesis_host_candidate.log`). Frozen A1, A2C and A2D regressions and the Genesis host
  suites pass on the branch (`results/frozen_regressions.log`).
- **Behavior.** No lab, pattern length, validation path, control or workflow changes. The source of
  every existing file is unchanged; only code generation differs.
- **Limitation.** Equivalence is shown by the verifier plus the regression suites. It is not a
  per-function proof that the merged-IR code equals the per-file code. That's the same standard every
  earlier G-phase build change was accepted on.

## Rejected

| Candidate | Result | Reason |
|---|---|---|
| C2, merged IR + `internalize` + `globaldce` | −1572 B on G6D, Slice/menu 43/43 | `verify.py` FAIL: `0x601959e6: tbb table could not be sized` (`cfw_lfo_input`). Accepting it would require changing the verifier's jump-table rule; that is a safety-tool change, so it is left for the owner |
| `-mno-movt`, forced outliner | 0 B | No effect at `-Oz` |
| `-fno-jump-tables` | Larger | — |
| Unity build | Does not compile | Static-name collisions across files |

## Investigated but not attempted (NOT_TESTED)

Source-level consolidation is still open: duplicate helpers, shared UI dispatch and parameter
controls, menu rendering, repeated strings and dead branches. It was not attempted, because each item
changes production Genesis source and needs its own targeted plus full regression run. The complete
feature already fits on C1 with 260 B to spare, so no source edit to existing features was needed.
These items are listed as measured alternatives in `NEXT_PHASE_RECOMMENDATION.md`.
