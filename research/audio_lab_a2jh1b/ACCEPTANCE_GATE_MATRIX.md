# Acceptance gates

Decision: `A2JH1B_PREVIEW_LIFECYCLE_CORRECTION_OFFLINE_VALIDATED`

| Gate | Result | Evidence class | What was shown |
|---|---|---|---|
| HB01 Exact baseline | PASS | Relink | A2J-H1A `3ecf24f6c3450919bb0d525eff4da6b2a785e05b`, pull request 11. Relinked container hash matches A2J-H1A |
| HB02 Historical defect reproduced | PASS | Actual UI, before the correction | Valid preview, then a missing record. Snapshot `GA_CANCELLED`, Apply not offered, destination unchanged, `prev.valid` stayed 1, seven events stayed, Back cleared the flag |
| HB03 Root cause | PASS | Source | `GEN_AUDIO_STARTED` skips preview build and does not call `invalidate` |
| HB04 Minimal correction | PASS | Diff and link | One call to the existing `invalidate`, then `ST_ERR`. `generate_audio` grew by 8 bytes. No other section changed size |
| HB05 Failed acquisition invalidates the snapshot | PASS | Actual UI | HB1–HB5 and HB9–HB12 end `GA_CANCELLED`. HB6–HB8 end `GA_ERR_CHANGED` |
| HB06 Failed acquisition invalidates the preview | PASS | Actual UI | Every case ends `prev.valid` 0 and `n_ev` 0. No stale preview stays eligible |
| HB07 Destination binding retired | PASS | Actual UI | `dest_fp_hash` is 0 after every failed acquisition |
| HB08 Stale replacement confirmation rejected | PASS | Actual UI | Pending confirm (`ST_CONFIRM`, `confirm_replace` 1, hash 2790610664) is cleared by the failure. Bottom does not replace note 40 |
| HB09 No native destination write after failure | PASS | Actual UI Bottom | Empty destinations stay empty. The occupied confirmation destination stays note 40, velocity 20, duration 10 |
| HB10 Fresh acquisition recovers | PASS | Actual UI | After HB12, a restored record Generates a valid preview and Apply writes the seven reference steps, native duration 30 |
| HB11 Same-visit regeneration preserved | PASS | Actual UI | Second Generate, Shift+Click, root, gate, velocity clamp, and sample slot open the file 0 times while the snapshot stays `GA_DONE` |
| HB12 Native Apply preserved | PASS | Actual UI | 64, 32, and 16 steps, plus occupied-step confirmation. Hashes match A2J-H1A |
| HB13 Destination staleness preserved | PASS | Actual UI after fixture mutation | Note, velocity, duration, activation, and pattern id reject Apply. `applied` stays 0 |
| HB14 Recovery locking preserved | PASS | Actual UI, injected fail point | Fail-4 restores and does not lock. Fail-7 locks. A good record does not clear the lock |
| HB15 Production verifier | PASS | Static `check_code` | 0 errors, 0 `tbb`/`tbh`. `verify.py` hash unchanged. `emu_slice` was not started |
| HB16 Full reserve | PASS | Link report | Span 62,840. Margin 648. Ceiling 63,488. Reserve 2,048. Session 84 |
| HB17 Independent blockers preserved | PASS | Scope of the diff | No allocator, FIL, interrupt, project-load, or hardware change. None of those blockers is closed |

## How the phrase and sensitivity rows were run

HB6 and HB7 turn the Phrase and Sensitivity knobs. Those knobs already call `invalidate` and retire the snapshot before Click. The following Click stays invalid and does not publish a new preview. HB6F and HB7F poke the length or sensitivity byte, the same class of fixture as the tempo poke, and the Click itself is what clears a preview that was still valid. HB8, the tempo mismatch, also starts with `prev.valid` 1 and ends at 0. The file, magic, checksum, truncation, trailing, read, close, version, and flags cases do the same.

## User-visible status

The settled screen shows `ERR`. The failure branches pass `No record`, `Record mismatch`, or `No memory` to `say`. Those strings were not still in the text log after the 700 ms settle, which matches A2J-H1A. Bottom is not offered.

## Not claimed

Pattern readback is not physical MIDI. The card fill is the emulator `disk_read` hook, not USDHC. `emu_slice` was not run. The encoder is still not swallowed in `ST_ERR`; the matrix presses Back before the next knob. That leak was not part of this correction.
