# C3-R capacity measurements

No candidate is adopted. The reproduced baseline remains the image of record: 63,284 bytes, margin 204, reserve 2,048.

## step_keep

### Change

`research/audio_lab_c3r/tools/c3r_build.sh` is the A2J-A build with one added mode. `step_keep` uses the same patches, the same `irint` codegen, the same global `-fno-jump-tables`, and the same `--no-verify` link. The only difference is `gc_keep`: it adds `genesis_audio_step` and does not add `genesis_audio_begin`, `genesis_audio_cancel`, `genesis_audio_get`, or `genesis_audio_source_matches`.

```text
STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf \
G6D_GIT=/tmp/freeplay-g6d \
bash research/audio_lab_c3r/tools/c3r_build.sh step_keep \
  /tmp/c3r-wt-step /tmp/c3r-out-step
```

Started 13 December 2026, 6:05 PM America/Phoenix (`2026-12-14T01:05:49Z`). Build exit 0. `count_tbb.py` appended `tbb_tbh_count 0`. The script then shredded the container. `no_ppf=0` is the script's count of remaining `*.ppf` files. `C2A_KEEP_PPF` was not set. The file is not in the output directory.

### Linked result

| Field | Baseline | step_keep |
|---|---|---|
| Extension span | 63,284 | 63,240 |
| Bytes recovered | 0 | 44 |
| Margin under 63,488 | 204 | 248 |
| Reserve | 2,048 | 2,048 |
| Report SHA-256 | `891ac926cfb0d1818ee80ab72aebf3fcfe797b22c9f824dd5638f19aab704993` | `c4ad3b00a52eb993a4db214f297bf7351552b095c8b9b1b8d3089f157d0d7196` |
| Container SHA-256, before shred | `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` | `cd5cb5039d12e1b1981b8bb524062c59bc915869592e5e3cde7ca810e7689ae3` |
| Link map SHA-256 | `667c5ba9555ddc44824f8d3ad8e7588e6d7bebaa8214d5a73279ea9162df2f39` | `a54ccc003a3ded3bc818e814b6779b077161dc9f0889e9740c2d79301d662f6e` |
| `verify.py` file | unchanged | unchanged |
| `tbb` / `tbh` in the merged object | 0 | 0 |
| Sections in the extension range | 353, sum 63,214 | 350, sum 63,170 |

### Where the 44 bytes came from

| Section | Baseline | step_keep | Delta |
|---|---:|---:|---:|
| `.text.genesis_audio_begin` | 440 | absent | −440 |
| `.text.genesis_audio_get` | 156 | absent | −156 |
| `.text.genesis_audio_cancel` | 16 | absent | −16 |
| `.text.generate_audio` | 396 | 964 | +568 |
| `.text.genesis_audio_step` | 808 | 808 | 0 |
| `.text.genesis_audio_source_matches` | 24 | 24 | 0 |

`generate_audio` absorbed the three functions that lost their global names. The outlined-function sections in the map changed shape and summed to the same size. Net section-size change: −44 bytes, which matches the span change. `genesis_audio_step` remains a named symbol. On this image its section is `0x6019a7b4` and the thumb symbol is `0x6019a7b5`.

### Persistent RAM

Every `.data`, `.bss`, and `.rodata` section in the extension range has the same size in both maps. The sum of those sections is 8,323 bytes in each map. That sum mixes constants and RAM; the comparison is that none of the sizes moved. The allocator sources were not edited. `step_keep` does not add a call to `operator new`.

### Stack, from prologues only

Capstone on `.text.generate_audio` and the audio functions in `rt1062_ext_merged.o`:

| Function | Baseline prologue pushes | step_keep |
|---|---|---|
| `generate_audio` | 56 bytes: 5 registers plus 9 registers | 96 bytes: 5 registers, plus 5 registers, plus `vpush {d2-d8}` (56 bytes) |
| `genesis_audio_begin` | 84 bytes: 5 registers plus `vpush` of 8 doubles | no separate function |
| `genesis_audio_get` | 20 bytes: 5 registers | no separate function |
| `genesis_audio_cancel` | no prologue push | no separate function |
| `genesis_audio_step` | 5 registers, 5 registers, and `vpush {d3-d15}` | identical instruction list |

Neither `generate_audio` nor `genesis_audio_begin` contains a `sub sp` in the body. The `add sp` sites are epilogue restores.

On the baseline, a call from `generate_audio` into `genesis_audio_begin` stacks the 84-byte callee frame on the 56-byte caller frame. After inlining, that path is one 96-byte frame. The `generate_audio` frame itself is 40 bytes larger. This is a static prologue count, not a runtime watermark, and the function was not executed.

### Verifier and regressions

`verify.py` was not run. The script links with `--no-verify`, and the verifier file hash is the historical hash. The candidate was not treated as viable: 44 bytes does not close the object-level reader gap in `FILE_READER_RESOURCE_BUDGET.md`. The regression suites were not repeated on this image. Historical suite counts stay in `REGRESSION_RESULTS.md` and are not new results.

### Behavioral difference

The three inlined functions are no longer link-map symbols. A harness that looks up `genesis_audio_begin`, `genesis_audio_get`, or `genesis_audio_cancel` by name will not find them. The Apply pacers that look up `genesis_audio_step` still can. Production UI calls that already went through `generate_audio` now execute the inlined bodies. This phase did not execute either image, so that statement is from the link map and the object disassembly, not from a run.

### Decision on this candidate

Not adopted. A smaller executable is not sufficient. The recovered 44 bytes leave the feature margin at 248, and the isolated reader object text is 888 bytes.

## Candidates not rebuilt

The condition that rejected each of these is still true. See `CAPACITY_CANDIDATE_MATRIX.tsv`.

- Dropping every audio `gc_keep` name, including `genesis_audio_step`, is the C2-A `c2noj` image. The pacer could not bind, and full Apply was 261/263. `step_keep` is the changed condition, and it was measured separately.
- `irint` with jump tables still fails the unchanged verifier, which cannot size `tbb` in `cfw_lfo_input`.
- Selective `-fno-jump-tables` on the LFO file did not clear tables.
- `c1noj` was over the 63,488 ceiling.
- No duplicate function body and no duplicate long string was found to delete.
- The reserve, the verifier, the labs, and the safety checks were not reduced.
