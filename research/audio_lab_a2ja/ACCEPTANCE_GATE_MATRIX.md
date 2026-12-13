# Acceptance gates

Primary decision: `A2JA_SESSION_LIFECYCLE_PARTIAL`

Emulator results are not a physical lifecycle validation. SL5 did not run. In-place PCM is still invisible to Apply.

| Gate | Result | Why |
|---|---|---|
| JA1 Historical hardware record corrected | PASS | Original UNCONFIRMED Melody row kept. Clarification appended on the P1B-R branch (`dfae653843dd65f8939886c6f4318dd3752b132e`) and recorded in `P1B_OWNER_CLARIFICATION.md`. Melody PASS, labs 7/7 PASS, unexpected behavior NONE, firmware `1.3.0-FreePlay0.2g`, card hash NOT SUPPLIED. |
| JA2 Session lifecycle mapped | PASS | `SESSION_LIFECYCLE_MAP.md`, `SESSION_STATE_TRANSITIONS.tsv`. Session memory is distinguished from content validity. |
| JA3 Source identity and limitations documented | PASS | `SOURCE_IDENTITY_AUDIT.md`. The pool tuple plus slot, length, sensitivity, and the tempo formula is the verified binding. PCM bytes, ABA, filename, and project id are not identity. |
| JA4 Stale-analysis pathways investigated | PARTIAL | SL1–SL4 and SL6–SL12 ran on frozen C2-A before the correction. SL5 is `BLOCKED`. SL12 did not catch an in-flight window. `SL_LEAVE_DONE` reproduced leftover `GA_DONE` consumption on the frozen image. |
| JA5 Verified lifecycle invalidation | PARTIAL | On the corrected image the authentic leave tick retires a held `GA_DONE` (`SL_LEAVE_DONE`: phase `CANCELLED`, next Generate analyzes, reaches `PREV`). The hold itself is a synthetic track poke. No hardware leave was run. Project load that skips the tick was not tested. |
| JA6 Verified source-binding protections | PARTIAL | Slot, length, sensitivity, pool tuple, and the tempo formula are checked before consume. Encoder source changes drop the preview (SL3, SL8). Apply still refuses a poked frame count (`source_changed_after_preview`) and a changed destination (SL9). In-place PCM (SL4) still applies. |
| JA7 Existing Apply protections preserved | PASS | Full harness 263/263. The C2-A hard-subset checks all passed, including “Stale preview” on destination and pool-metadata edits, recovery lock, and no write outside the confirmed Apply. |
| JA8 No additional lifecycle allocation or leakage in tested scope | PASS | Leave: 0 extension allocations, 10 stock mallocs, `sbrk` unchanged, matching frozen C2-A. Session size stays 1,256. Apply allocation checks remain `(1256, 0)`. |
| JA9 Existing functionality preserved | PASS | `check_code` 0, `emu_slice` 43/43, scale/seed 44/44, Apply 263/263. Frozen G5C-2 is 81/84 for the three known eighth-lab cycle checks. The eighth-lab adaptation is 85/85. |
| JA10 Full executable reserve preserved | PASS | Extension 63,284 bytes. Margin 204 bytes above the 2,048-byte reserve. Ceiling 63,488. `tbb`/`tbh` 0. `verify.py` digest unchanged. |
| JA11 Remaining deployment-critical blockers documented | PASS | Listed in `A2JB_RECOMMENDATION.md`. None of them is closed by this phase. |

`A2JA_SOURCE_IDENTITY_BLOCKED` was not used. Where identity cannot be proved, the implemented policy drops the result at the end of the visit instead of stopping the phase. `A2JA_RESOURCE_CAPACITY_BLOCKED` does not apply: the reserve still holds. `A2JA_RESEARCH_BLOCKED` does not apply: the leave-tick correction was built and the tested stale consume across a leave no longer happens.
