# C3-R baseline reproduction

## Command

From `cursor/audio-lab-c3r-capacity-recovery-3a35` at `30e29d7692a154841265f8e688a40e7fb7eccdcd`, before the C3-R commit:

```text
STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf \
G6D_GIT=/tmp/freeplay-g6d \
bash research/audio_lab_a2ja/tools/a2ja_build.sh c2noj_keep \
  /tmp/c3r-wt-base /tmp/c3r-out-base
```

The script refuses if the worktree or the output directory already exists. It checks out G6D `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c`, copies the stock container, applies the A2F `irint` patch, injects the no-jump-table hooks, applies the A2I integration and hardening patches, copies the S1 rhythm sources, applies the A2J-A session patch, and adds the five Audio Lab names to `gc_keep`. It links with `--no-verify`, records the digests, runs `count_tbb.py`, and shreds every `*.ppf` in the output directory unless `C2A_KEEP_PPF=1`. This run did not set `C2A_KEEP_PPF`.

Started 13 December 2026, 6:01 PM America/Phoenix (`2026-12-14T01:01:55Z`). Build exit 0.

## Result

| Field | Reproduced | Historical A2J-A |
|---|---|---|
| Extension span | 63,284 | 63,284 |
| Report SHA-256 | `891ac926cfb0d1818ee80ab72aebf3fcfe797b22c9f824dd5638f19aab704993` | same |
| Container SHA-256, before shred | `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` | same |
| Link map SHA-256 | `667c5ba9555ddc44824f8d3ad8e7588e6d7bebaa8214d5a73279ea9162df2f39` | same |
| `rt1062.bin` SHA-256 | `4cb2cbcd6768f19fab78c0143ee39f600e32da728da7baaf33c778c46031045b` | same |
| Patch JSON SHA-256 | `81c254655e96321fb4413cf3333921f0516befd8858d18246cacc66130186933` | same |
| `verify.py` SHA-256 | `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d` | same |
| Stock SHA-256 | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` | same |
| Clang | Ubuntu clang 18.1.3 (1ubuntu1) | same |
| `tbb` / `tbh` | Script `count_tbb.py`: `tbb_tbh_count 0`. Capstone on `rt1062_ext_merged.o`: 0 | historical image count 0 |

The script then appended `tbb_tbh_count 0`, `shred /tmp/c3r-out-base/PlayPlus_FreePlay_01.ppf`, and `no_ppf=0`. That last field is the script's count of remaining `*.ppf` files. The container is not in the output directory. This phase does not keep a flashable PPF. The matching digest means the linked container was reproduced. It does not mean the historical file was recovered from disk.

## What is exact, and what differs

The linked report, the container digest, the map, the small `rt1062.bin`, and the patch JSON match the A2J-A record byte for byte.

The new provenance file records `repo_head=30e29d7692a154841265f8e688a40e7fb7eccdcd` because the script prints the research repository HEAD. The historical provenance recorded `cf73079b8c874903039c9542d7430ddce1dce9f3`, which was HEAD when that build ran. The firmware inputs are the same, as shown by the empty diffs in `BASELINE_PROVENANCE.md`. The provenance text itself is therefore a new record of an exact image, not a byte copy of the old provenance file.

`verify.py` was not executed on this rebuild. The build passes `--no-verify`, and running the verifier appends to the report, which would destroy the digest match. The verifier file hash is unchanged. The historical pass belongs to the image whose container digest was just reproduced. This document does not present that pass as a new execution.

## Section accounting

The map contains 353 sections in `0x60190b00` .. `0x601a0234`. Their sizes sum to 63,214 bytes. The span is 63,284. The 70-byte difference is alignment padding between sections, not a free block a later feature can occupy independently of the linker.
