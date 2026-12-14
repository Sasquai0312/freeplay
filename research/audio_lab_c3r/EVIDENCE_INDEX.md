# C3-R evidence index

Primary decision: `C3R_RESOURCE_CAPACITY_BLOCKED`. No candidate is adopted. No flashable container is in the repository.

| Document | What it records |
|---|---|
| `BASELINE_PROVENANCE.md` | Frozen commits, historical digests, toolchain, separate resource categories |
| `BASELINE_REPRODUCTION.md` | Exact rebuild of the A2J-A container digest and the provenance difference |
| `LINKED_SYMBOL_ANALYSIS.md` | Largest sections, Audio Lab symbols, duplicate-body and duplicate-string counts |
| `CAPACITY_CANDIDATE_MATRIX.tsv` | Measured, rejected, and forbidden candidates |
| `CAPACITY_MEASUREMENTS.md` | `step_keep`: 44 bytes, not adopted, stack prologue, RAM unchanged |
| `FILE_READER_RESOURCE_BUDGET.md` | Object text 888, unchanged-object excess 684, linked cost unmeasured |
| `REGRESSION_RESULTS.md` | Historical suites labeled as historical; this phase did not re-run them |
| `ACCEPTANCE_GATE_MATRIX.md` | C3R1–C3R11 |
| `NEXT_PHASE_RECOMMENDATION.md` | Decision and the single next action |
| `tools/c3r_build.sh` | Measurement link. SHA-256 `ab877a7ef9af4bf3a9ebd1cd209b69d23289f84f326d28c08bdcb601ef768115` |
| `tools/reader_size_stub.c` | Non-production size stub. SHA-256 `cf1be9de144116f8c89753a4dbbc86c7940f30f219634a2995c78e0e354cac53` |

## Commands

Reproduce the baseline:

```text
STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf \
G6D_GIT=/tmp/freeplay-g6d \
bash research/audio_lab_a2ja/tools/a2ja_build.sh c2noj_keep \
  /tmp/c3r-wt-base /tmp/c3r-out-base
```

Measure `step_keep`:

```text
STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf \
G6D_GIT=/tmp/freeplay-g6d \
bash research/audio_lab_c3r/tools/c3r_build.sh step_keep \
  /tmp/c3r-wt-step /tmp/c3r-out-step
```

Compile the reader stub: the command is in `FILE_READER_RESOURCE_BUDGET.md`.

Both build scripts shred `*.ppf` after writing `ppf_sha256` unless `C2A_KEEP_PPF=1`. This phase did not set that variable.

## Digests

| Artifact | SHA-256 |
|---|---|
| Reproduced container, before shred | `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` |
| Reproduced report | `891ac926cfb0d1818ee80ab72aebf3fcfe797b22c9f824dd5638f19aab704993` |
| Reproduced link map | `667c5ba9555ddc44824f8d3ad8e7588e6d7bebaa8214d5a73279ea9162df2f39` |
| `step_keep` container, before shred | `cd5cb5039d12e1b1981b8bb524062c59bc915869592e5e3cde7ca810e7689ae3` |
| `step_keep` report | `c4ad3b00a52eb993a4db214f297bf7351552b095c8b9b1b8d3089f157d0d7196` |
| `step_keep` link map | `a54ccc003a3ded3bc818e814b6779b077161dc9f0889e9740c2d79301d662f6e` |
| Reader object | `edbc92669bc6fd427c32a2e7474f2bec2b21a38417548a54a0d0ecf6a6935082` |
| `verify.py` | `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d` |
| Stock `PlayPlus_v1.3.0.ppf` | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| Host `a2h_multi.wav` | `8007e6582ad8dcf958fc67a9a9bd1c25045789460e5e9861e4d3c5a5bb740e9e` |
| `evidence/baseline_c2noj_keep_provenance.txt` | `6d149da650be98a84a409b4cd26526bfe149d95b7dd46b0c625f8ad34b03e916` |
| `evidence/step_keep_provenance.txt` | `9b2a26c5a81dc430a05ece336b7d33917af72132e8ab27a1a7e347b8c71aab4d` |

Provenance text from both output directories is in `evidence/`. Both scripts appended `tbb_tbh_count 0`, a shred line, and `no_ppf=0`. That field is the count of remaining `*.ppf` files. The containers are not in the output directories and are not in this repository.

## Limitations

- The historical container file was already gone. This phase reproduced its digest and shredded the new file the same way.
- `verify.py`, `check_code`, the emulator, Apply, scale and seed, both G5C-2 suites, allocation-failure, and recovery-lock were not re-executed.
- The reader was not linked, so its executable cost is an object measurement with the uncertainty stated in the budget.
- Stack figures are prologue push counts, not a runtime watermark.
- `count_tbb.py` reported `tbb_tbh_count 0` for both images. A Capstone scan of each `rt1062_ext_merged.o` also found 0 `tbb` / `tbh` instructions. Neither count is a `check_code` run.
