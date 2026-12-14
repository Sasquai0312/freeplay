# C3-R acceptance gates

Primary decision: `C3R_RESOURCE_CAPACITY_BLOCKED`.

The reproduced image is 63,284 bytes with 204 bytes of feature margin. The only new behavior-preserving link, `step_keep`, recovers 44 bytes and is not adopted. The isolated reader object text is 888 bytes. That text was not linked. No measured candidate makes the reader fit while the reserve, the verifier, and the existing labs stay.

| Gate | Result | Evidence |
|---|---|---|
| C3R1 Baseline provenance established | PASS | `BASELINE_PROVENANCE.md`. Frozen commits, historical digests, toolchain, and separate resource categories. |
| C3R2 Reproducible offline baseline built | PASS | `BASELINE_REPRODUCTION.md`. Container digest `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` matched, then the build script shredded the file. Report digest `891ac926cfb0d1818ee80ab72aebf3fcfe797b22c9f824dd5638f19aab704993` matched. |
| C3R3 Capacity candidates independently measured | PASS | `step_keep` is one isolated `gc_keep` change. Rejected candidates were not rebuilt, because their rejecting condition is unchanged. Duplicate bodies and duplicate strings were counted and produced no candidate. |
| C3R4 Reader resource requirements estimated or measured | PASS | Object text 888 bytes, wrapper inside a 124-byte merged bss symbol, path 21 bytes, heap still 592 at runtime. Linked reader cost not measured. Uncertainty is in `FILE_READER_RESOURCE_BUDGET.md`. |
| C3R5 Meaningful executable capacity recovered | FAIL | 44 bytes recovered on an unadopted image. Unchanged-object excess over the 204-byte margin is 684 bytes. That excess is not a linked requirement. |
| C3R6 Existing functionality preserved | PASS | No lab, scale, seed, or Audio Lab path was removed. `step_keep` was not adopted. |
| C3R7 Existing safety protections preserved | PASS | Preview, Apply, destination staleness, recovery lock, and allocation-failure handling were not edited. |
| C3R8 Full 2,048-byte reserve preserved | PASS | Ceiling remains 63,488. Margin on the reproduced image remains 204. |
| C3R9 Production verifier unchanged | PASS | `verify.py` SHA-256 `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`. Not re-executed, and not modified. |
| C3R10 Regression limitations documented | PASS | `REGRESSION_RESULTS.md`. Historical counts are labeled historical. Suites were not repeated because no candidate was viable. |
| C3R11 Remaining deployment blockers preserved | PASS | `NEXT_PHASE_RECOMMENDATION.md`. File-based acquisition was not adopted. |

## Independent blockers, still open

Capacity recovery does not resolve any of these:

- Native storage completion on hardware
- DMA and buffer lifetime guarantees
- SD card removal
- Concurrent file-content modification
- Native destination invalidation on project transitions
- DTCM allocator concurrency
- Empty allocator locks
- Vectors 116, 128, and 129
- Early warm reset
- Persistent pointer initialization
- Millis rollover
- Long-uptime leakage
- Physical Audio Lab allocation
- P2 readiness
