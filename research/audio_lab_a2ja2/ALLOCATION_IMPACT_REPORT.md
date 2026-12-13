# Allocation impact

No A2J-A2 firmware was added. `struct genesis_audio` stays 1,256 bytes. There is no new malloc, no free, no allocator patch, and no interrupt-mask change in this phase.

## How the counts are split

The harness hooks the stock malloc entry `0x60150BF4`.

- `mallocs` counts every entry, including ordinary UI.
- `ext_allocs` counts only allocations whose caller is in the extension range starting at `0x60190B00`.

`sbrk` is the word at `0x2003B198`.

## Leaves measured on the A2J-A image during A2J-A2

| Path | Stock mallocs | Extension allocs | `sbrk` |
|---|---|---|---|
| SL1 leave after a consumed preview | 10 | 0 | `0x2005ca4c` before and after |
| SL6 leave while the sampled phase was `GA_RUN` | 10 | 0 | recorded as unchanged on this leave helper |
| SL12 leave after a click that had already reached `PREV` | 10 | 0 | not extended by an extension block |
| SL_LEAVE_DONE leave of a held `GA_DONE` | 10 | 0 | extension allocs 0 |
| SI9 rapid click then leave | 10 | 0 | not extended by an extension block |
| SI10 leave after a Back that cancelled `GA_RUN` | 10 | 0 | `0x2005ca4c` before and after |
| SI12 Apply of a fresh preview | 0 during Apply | 0 | the Apply itself added no extension block |

The session pointer stayed `0x2004e3d0` across SI10's cancel, leave, and reopen, and across all three SL10 visits. That is the existing 1,256-byte block, reused, not a second allocation.

The Apply suite's existing `(1256, 0)` checks are reported in `SOURCE_INTEGRITY_REGRESSION_RESULTS.md` from this phase's full harness run. Audio Lab's own allocation remains that one session.
