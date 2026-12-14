# C3-R2 evidence index

Worktree: `/tmp/a2ja2-repo` on `cursor/audio-lab-c3r2-acquisition-replacement-3a35`, parent `a8d68cd5d76de5ad507232783caaeb2ceebdf5db`.

Measurements were linked on December 13, 2026, in the evening America/Phoenix. R0 provenance is timestamped `2026-12-14T02:19:09Z` (7:19 PM America/Phoenix).

## Deliverables

| File | Role |
|---|---|
| `BASELINE_PROVENANCE.md` | Frozen commits, reproduced image hash, recorded resource facts |
| `ACQUISITION_CODE_OWNERSHIP.tsv` | Classes A through I |
| `SAFETY_DEPENDENCY_CLASSIFICATION.md` | What each retirement protects, and what stays |
| `SUBTRACTION_CANDIDATE_MATRIX.tsv` | R0 through R7b spans, margins, hashes |
| `NET_REPLACEMENT_RESOURCE_REPORT.md` | Linked spans and the 256-byte shortfall |
| `WAV_FORMAT_RESOURCE_COMPARISON.md` | Layouts A, B, and C |
| `PERSISTENT_RAM_AND_HEAP_REPORT.md` | Span, session, wrapper, heap, stack, padding |
| `REGRESSION_RESULTS.md` | R0 reproduction, R5 `check_code`, suites not run |
| `ALTERNATIVE_PRODUCT_CONFIGURATIONS.md` | Research-only edition comparison |
| `ACCEPTANCE_GATE_MATRIX.md` | C3R2-1 through C3R2-12 |
| `NEXT_PHASE_RECOMMENDATION.md` | `C3R2_REPLACEMENT_CAPACITY_BLOCKED` |
| `EVIDENCE_INDEX.md` | This file |

## Measurement sources

| File | SHA-256 |
|---|---|
| `src/reader_model.c` | `c30f460be0ff5bab239124844c348659d888262be018e4e9a53605ada743f811` |
| `src/genesis_audio.c` | `e6c1e3b780f42a44d08c19599c7cd855a5f4d9a15f3e6818376487cca0c8cd17` |
| `tools/c3r2_build.sh` | `da0277e521c655d66d0d63e29923c5b800449e26d42cef37125071e0d6a79dc3` |
| `tools/apply_candidate.py` | `220fe8d42013f736d54d5f482cf9c3004c1b3f8d737769d71fc67d2a2cd2344e` |

## Per-image provenance

Each file is the build log. `no_ppf=0` means the container was shredded and no `.ppf` remains in that output directory. `patch.json` and `link.map` stayed in `/tmp` and are not committed, because `patch.json` plus the stock image reconstructs a firmware container.

| Image | Provenance file | Provenance SHA-256 |
|---|---|---|
| R0 | `evidence/r0_provenance.txt` | `4f7edc5b95b74a291ddc980f4f5c10c5a2aee3fd1b0f8009e6c8ffa7bdd4206d` |
| R2 | `evidence/r2_provenance.txt` | `149af51d84f3598c33efa53e8cc1d15a233ccb1bc91e0451b1b18d32d4b386f3` |
| R3 | `evidence/r3_provenance.txt` | `4be2288854bdfde39184678ac50e668c1500a359add894208a495b37b2007587` |
| R4 | `evidence/r4_provenance.txt` | `08ea9c23d487f80d4bedaf8eb970c8e8ea78bf61d42a2a4c7ce9bababa39f569` |
| R5 | `evidence/r5_provenance.txt` | `d5dc8d22b84606cea0ec929adc4d738d236d09e4caf6de8bb5ecd16e7f851c85` |
| R6 | `evidence/r6_provenance.txt` | `8d59c1332f51278a80835c7065acd947d21c6b296655a5c59009a75af910e9ff` |
| R7 | `evidence/r7_provenance.txt` | `2cae7d4c27b31c4811ce9d7db0ea373db16dad260e4b03b817dc4c2b5e45ff28` |
| R7b | `evidence/r7b_provenance.txt` | `7400444de28b31913d042ff2dc3a21953d955e94077efca7fe3eb86f6bd852e4` |

R1 was not rebuilt. Its C3-R provenance is `research/audio_lab_c3r/evidence/step_keep_provenance.txt`.

## Reproduce one candidate

```text
STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_c3r2/tools/c3r2_build.sh r7 /tmp/c3r2-wt-r7 /tmp/c3r2-out-r7
```

The output directory and the worktree must not already exist. The script shreds the container unless `C2A_KEEP_PPF=1`. Leave that unset.

## Limitations

The linked spans are the capacity result. The R5 `check_code` failure is a separate verifier result on two numeric literals and is recorded in `REGRESSION_RESULTS.md`. Emulator and hardware suites were not run. The images are not installable Audio Lab builds.
