# C3-R regression results

No linked candidate was viable. `step_keep` recovers 44 bytes. The isolated reader object text is 888 bytes. The regression list in the brief applies to viable linked candidates, so those suites were not executed again.

The rows below are the A2J-A record. They are not new results from this phase.

| Suite | Historical A2J-A result | This phase |
|---|---|---|
| Production `verify.py` | Pass on the image whose container digest is `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c`. File SHA-256 `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`. | File hash unchanged. Not re-executed. The rebuild uses `--no-verify` so the report digest stays comparable. |
| `check_code` | 0 errors, 0 `tbb`-related | Not re-executed. Merged-object disassembly of the reproduced image and of `step_keep` found 0 `tbb` / `tbh` instructions. That is a count, not `check_code`. |
| Emulator | 43/43 | Not re-executed |
| Native Apply | 263/263 | Not re-executed |
| Apply staleness | The C2-A hard-set labels passed inside that 263 (48 PASS lines). C2-A's 49/49 count includes the shared fixture-import setup check. | Not re-executed. The 48 and the 49 stay separate counts. |
| Scale and seed | 44/44 | Not re-executed |
| Frozen G5C-2 | 81/84. The three failures are `tap wrap to melody`, `back on turing`, and `focus evolve`. | Not re-executed |
| Eighth-lab G5C-2 | 85/85 | Not re-executed |
| Allocation failure and recovery lock | Inside the 263, including `failed_analysis`, `partial_failure`, and the `(1256, 0)` allocation checks | Not re-executed |
| Audio Lab fixtures and A2J-A lifecycle | Covered by the suites above, recorded in `research/audio_lab_a2ja/LIFECYCLE_REGRESSION_RESULTS.md` | Not re-executed |

## Fixture file

`/Samples/a2h_multi.wav` was missing from one earlier emulator card, which made an A2J-A2 Apply run 257/258. That result stays 257/258 and is not a 263.

The host file is present at `/tmp/a2i-fixtures/a2h_multi.wav` and `/tmp/a2h-fixtures/a2h_multi.wav`. Both SHA-256 are `8007e6582ad8dcf958fc67a9a9bd1c25045789460e5e9861e4d3c5a5bb740e9e`. It was not copied onto an emulator card, because no suite ran.

## Why the suites stayed historical

A new Apply run would be a new result only for an image this phase was prepared to keep. `step_keep` changes symbol visibility and the `generate_audio` frame, and it does not recover enough executable space for the reader object. Running the 263 on it would not change the capacity decision. This document therefore does not borrow the historical passes as evidence that `step_keep` is safe.
