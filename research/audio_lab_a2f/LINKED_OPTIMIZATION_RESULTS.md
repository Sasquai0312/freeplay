# A2F linked optimization results (§5, §6, §8, §12)

Every size here comes from the production linker (`cfw/tools/link.py`) on the 1.3.0 target. The
extension window is `0x60190B00..0x601A0B00` (65 536 B). The feature budget is
`65536 − 2048 reserve − extension size`, and the cave stays at 15 910 B throughout. Dry links use
`tools/dry_link_variant.py`, which writes no `.ppf`. F1 and F6 were also built end to end with
`build.py`, which runs `verify.py` and the 43-test menu and Slice emulation suite; their extension
sizes equal the dry links byte for byte. The Genesis emulator suites were run separately on the same
images (`FIRMWARE_BACKED_REGRESSION_RESULTS.md`).

## 1. Individual changes

| # | Change | Scope | Baseline → candidate | Saved | Accepted | Regression evidence |
|---|---|---|---|---|---|---|
| S1 | 32-bit hop arithmetic (no `__aeabi_uldivmod`/`__aeabi_ul2f`) | Rhythm engine, A2E harness like-for-like | 2666 → 2454 B | **212 B** | Yes | `ARITHMETIC_EQUIVALENCE_REPORT.md` |
| C1 | Merged-IR codegen (`CFW_EXT_CODEGEN=irmerge`): `llvm-link` every extension `.bc`, one `clang -Oz` codegen | Whole extension, G6D (F0 → F1) | 61 276 → 60 840 B | **436 B** | Yes | `verify.py` PASS; Slice/menu 43/43; Genesis G5C-2 84/84 and G6D scale/seed 44/44, equal to F0 (`results/builds/F1m/`, `results/genesis_emu/`) |
| C1 | same | Complete feature (F6 plain → F6 irmerge) | 63 896 → 63 228 B | **668 B** | Yes | `verify.py` PASS; Slice/menu 43/43; G6D scale/seed 44/44; G5C-2 85/85 with the eighth-lab adaptation; R2 26/26 (`results/builds/F6m/`, `results/genesis_emu/`) |
| C2 | Merged IR + internalize + globaldce (`irint`) | G6D (F0 → F1int) | 61 276 → 59 704 B | 1572 B | **No** | Slice/menu 43/43, but `verify.py` **FAIL**: it cannot size a `tbb` table at `0x601959e6` (`cfw_lfo_input`). Rejected because it doesn't pass the existing verifier; the verifier was not changed (`results/builds/F1int/`) |
| — | `-mno-movt` | G6D | no change | 0 | No | Dry link |
| — | Forced machine outliner | G6D | no change (already on at `-Oz`) | 0 | No | Dry link |
| — | `-fno-jump-tables` | G6D | larger | < 0 | No | Dry link |
| — | Unity build (`#include` all sources) | G6D | build fails (static-name collisions) | — | No | Dry link |

C1 is a build-system change only: no source line of G6D changes. The opt-in patch is
`src/patches/f1_build_ir_codegen.patch`; the default build is unchanged.

## 2. Where C1 saves (F0 → F1, `results/mapdiff_F0_F1_irmerge.txt`)

Sizes are address gaps in the link map. An anonymous constant pool is counted with the symbol before
it, so large ± pairs that sum to about zero are a pool changing owner, not a saving. Only the per-step
totals are exact.

| Mechanism | Evidence |
|---|---|
| Cross-file inlining | `do_generate` (−2256 B as a separate function) is inlined into `cfw_genesis_input` (+2284 B) |
| Cross-file constant and string merging | Input-object `.rodata` 6443 → 6222 B (−221 B, `results/section_sizes.txt`). Constant gaps after `SEEDED_IDS`, `shape_name`, `div_beats`, `cc_factory` and `col_name` shrink |
| Cross-file outlining | Outlined sequences shared across files (`OUTLINED_FUNCTION_*`) |
| Net | `.text` 56 880 → 56 752 B in input objects. Linked extension −436 B |

Input-object `.data` and `.bss` are 0 B in every configuration, because the linker policy rejects
writable sections (`writable_sections: rejected_by_linker_policy`).

## 3. Combined savings, without double counting

| Saving | Bytes | Measured as |
|---|---|---|
| S1 (feature code) | 212 | A2E harness, frozen vs S1 engine, otherwise identical |
| C1 on the complete feature (F6) | 668 | F6 per-file vs F6 merged-IR. S1 is already present on both sides |
| **Total recovered against the A2E-shaped feature on per-file codegen** | **880** | The two measurements don't overlap: S1 is in both C1 operands |
| Recovered in the existing Genesis code alone (F0 → F1) | 436 | Included in the 668 B above. Not added again |

Against the §13 objectives: the 500 B minimum is met (880 B). The 1024 B preferred and 2048 B
stretch objectives are not met with accepted changes. C2 would save a further 780 B on F6
(budget +1040 instead of +260), but it fails the verifier.

## 4. Configurations F0–F6

Full table: `results/configs.txt` and `results/configs.json` (extension SHA-256 per configuration).
Per-step symbol diffs: `results/mapdiff_*`.

| Config | Contents | Per-file ext / budget | **Merged-IR ext / budget** | Internalized ext / budget (rejected) |
|---|---|---|---|---|
| F0 | Frozen G6D | 61 276 / +2212 | — | — |
| F1 | G6D, merged-IR codegen | — | **60 840 / +2648** | 59 704 / +3784 |
| F2 | F1 + S1 rhythm engine + `memset` | 62 160 / +1328 | 61 724 / +1764 | 60 588 / +2900 |
| F3 | F2 + Route A session, single allocation, cooperative stepping, cancel, invalidation | 62 836 / +652 | 62 400 / +1088 | 61 264 / +2224 |
| F4 | F3 + minimum UI (Audio lab in Lab+, Sample parameter, progress, cancel, error toasts) | 63 680 / **−192** | 63 016 / +472 | 62 272 / +1216 |
| F5 | F4 + event production into the shared preview, Apply path and validation | 63 792 / **−304** | 63 128 / +360 | 62 388 / +1100 |
| **F6** | F5 + allocation pre-check (`genesis_heap_fits`) — **complete feature** | 63 896 / **−408** | **63 228 / +260** | 62 448 / +1040 |

What each configuration omits:

- F2 has no session, UI or allocation.
- F3 has no UI and no event production.
- F4 omits only the preview hand-off (built with `-DGA_NO_PREVIEW`) and the pre-check (`-DGA_NO_PRECHECK`).
- F5 omits the pre-check.
- F6 omits nothing.

F2 and F3 are linked on the G6D tree with the session entry points kept as GC roots. F4–F6 use the
integrated tree. None of F2–F5 is a production feature.

Per-step growth on the merged-IR base:

| Step | Bytes | What it adds |
|---|---|---|
| F1 → F2 | +884 | `alr_process` 616, `alr_init` 168, `alr_config_defaults` 84, `memset` and alignment 16 |
| F2 → F3 | +676 | `genesis_audio_step` 310, `genesis_audio_begin` 288, `genesis_audio_get` 60, plus `same_source` and cancel inlined |
| F3 → F4 | +616 | `generate_audio` 192, render +240, tick +124, parameter tables and `next_param`. `do_generate` is outlined again (+2332) and `cfw_genesis_input` shrinks to match (−2364) |
| F4 → F5 | +112 | Event construction and `gen_buf_push` hand-off in `generate_audio` |
| F5 → F6 | +100 | `genesis_heap_fits` 84, plus 16 B in `genesis_audio_get` |

The production-shaped feature therefore costs 2388 B on merged-IR codegen (F1 → F6). On per-file
codegen it costs 2620 B (F0 → F6 plain), which exceeds the 2212 B G6D budget.

## 5. Reproduce

```bash
# dry links (no .ppf): F0..F6 x {plain, irmerge, irint}
python3 research/audio_lab_a2f/tools/measure_configs.py --g6d <G6D worktree> --a2f <A2F Genesis worktree>
# full build + verify + 43-test suite of a candidate (emulator only; never flash, never commit the .ppf)
CFW_EXT_CODEGEN=irmerge CFW_SKIP_LLD=1 python3 cfw/tools/build.py cfw/targets/playplus-1.3.0/target.json --out <dir>
```
