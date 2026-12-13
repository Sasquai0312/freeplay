# Allocation impact

The lifecycle correction does not allocate. `struct genesis_audio` is unchanged (1,256 bytes). The spare `pad` byte now stores the sensitivity percent captured at `begin`. `audio_retire_done` stores `GA_CANCELLED` when magic matches and the phase is `GA_DONE`. The leave tick also stores `prev.valid = 0`, `dest_fp_hash = 0`, and, when needed, `st = CFG`. No malloc, no free, no allocator patch, no interrupt-mask change.

## How the counts are split

The harness hooks the stock malloc entry `0x60150BF4`.

- `mallocs` counts every entry, including ordinary UI.
- `ext_allocs` counts only allocations whose caller is in the extension range starting at `0x60190B00`.

`sbrk` is the word at `0x2003B198`. The free-list head is `0x20039B54`.

## Leave, frozen and corrected

| Path | Stock mallocs | Extension allocs | `sbrk` |
|---|---|---|---|
| SL1 leave, frozen | 10 | 0 | `0x2005ca4c` before and after |
| SL1 leave, corrected | 10 | 0 | `0x2005ca4c` before and after |
| SL6 leave during `GA_RUN`, both images | 10 | 0 | unchanged |
| SL12 leave, both images | 10 | 0 | not extended |
| SL_LEAVE_DONE, both images | 10 | 0 | extension allocs 0 |

The free-list head moves on that leave (`0x20045fbc` to `0x20042fe0` on SL1) on both images, at the same addresses. That movement is the stock UI allocation, not a new Audio Lab block. The break does not move. The corrected image does not add a leak on these exits.

Audio Lab’s own allocation remains the one 1,256-byte session, created on the first analysis and reused. The Apply suite’s existing check, “no Audio lab allocation outside the analysis”, passed on the corrected image as `(1256, 0)` for every case that records it, including the recovery-lock and allocation-failure cases. This phase does not add a persistent heap block.
