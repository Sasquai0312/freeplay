# Optimization comparison

Each candidate was built from the GNI-1 sources in a scratch tree. The GNI-1 branch was not modified. Savings are linked extension bytes against the candidate baseline of 143296, margin 64. Cave use stayed 13397 unless the build failed earlier.

The release build already uses `-Oz`, `-ffunction-sections`, `-fdata-sections`, linker garbage collection, and string merging. On the candidate those existing passes drop 28 bytes of unused code and merge 782 bytes of identical strings. Those savings are already in the baseline.

| Candidate | Result | Linked extension | Saving | Margin | Decision |
|---|---|---|---|---|---|
| Baseline `-Oz` | built | 143296 | 0 | 64 | keep |
| `-Os` | link failed | — | — | — | reject. `.text.cfw_reverb` grew to 1268 and no longer fits `0x60111a88..0x60111f64`. |
| Drop drawing inline limit | build failed | 143712 | -416 | — | reject. Past `fill_to`. |
| `-flto` | link failed | — | — | — | reject. The custom linker cannot read bitcode objects. |
| `-fmerge-all-constants` | built | 143296 | 0 | 64 | no saving |
| clang 17, same flags | build failed | 143376 | -80 | — | reject. Past `fill_to`. |
| `-fno-jump-tables` | built, verify PASS | 143184 | 112 | 176 | experimental only |

`-fno-jump-tables` changes 312 bytes before the cave and 59 cave bytes. Fill stack use is unchanged: `cfw_fillx_run` stays 96 bytes. The flag is not in the qualified GNI-1 build. 112 bytes does not create room for another generator.

## Candidates not given a separate linked image

| Candidate | Why there is no saving to adopt |
|---|---|
| Function and data section garbage collection | Already enabled. The candidate map drops 28 bytes. |
| Duplicate helper functions | The candidate map has no duplicate global symbol names. Static helpers remain inside their files. A source merge was not linked, because no measured duplicate was available to remove without a behavior change. |
| Repeated constants and lookup tables | String merging is already on. `-fmerge-all-constants` saved 0. |
| Alignment overhead | Cave padding 35 bytes, extension padding 133 bytes. |
| Jump-table generation | Measured by `-fno-jump-tables`. |
| Shared scale and note helpers | `scale.c` is 486 bytes in the current image. Genesis `scales.c` is 599 bytes of Thumb text and is not linked. Sharing them is a later integration choice, not a current saving. |
| Common generator adapters | No second generator is integrated in this phase. |
| Unnecessary retained symbols | Garbage collection already keeps only sections reachable from hooks and entry points. |
| Compact parameter metadata | The Fill value is already one signed byte. A multi-parameter layout is not present to compact. |

No upstream feature was removed. No candidate that failed the build or the verifier was kept.
