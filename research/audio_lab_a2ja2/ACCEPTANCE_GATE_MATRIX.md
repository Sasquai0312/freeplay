# Acceptance gates

Candidate is the A2J-A container `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c`. No A2J-A2 firmware was linked.

| Gate | Status | Evidence |
|---|---|---|
| JA2-1 Baseline provenance | PASS | `BASELINE_PROVENANCE.md`. Frozen C2-A `cf73079b8c874903039c9542d7430ddce1dce9f3`. A2J-A `b964341e8635642cece9f521f7dd39a164791278`. P1B-R `afdbe237a37d4a571b6c24dee870a6c4e4abb613`. |
| JA2-2 Native source revision investigated | PASS | `NATIVE_SOURCE_REVISION_AUDIT.md`. No sample counter, pool counter, project generation, or destructive-edit callback was found. The live entry word at `+0x08` was not adopted. |
| JA2-3 Native source mutation coverage mapped | PASS | `SOURCE_MUTATION_COVERAGE.tsv`. The map includes `BLOCKED` and `NOT_TESTED` rows. This pass is the map. It is not a claim that every mutation is detected. |
| JA2-4 Project lifecycle investigated | PARTIAL | `PROJECT_LIFECYCLE_AUDIT.md`. SL5 and SI5 stay `BLOCKED`. The leave tick is the earliest verified invalidation for a view exit. A load that skips that tick was not executed. |
| JA2-5 Active analysis exit tested | PASS | SI10 read `phase=RUN` and `st=RUN` immediately before Back, then `CANCELLED` while `wmode` stayed 7. SL6 read `GA_RUN` and the leave tick stored `CANCELLED`. SI9 and SL12 had already reached `PREV`. Cancellation of the stepper is not proof a stock voice released the PCM. |
| JA2-6 Source validity contract | PASS | `SOURCE_VALIDITY_CONTRACT.md`. Five separate requirements. The preview is not redefined as a snapshot. |
| JA2-7 In-place PCM mutation protection | FAIL | SI2 consumed a held `GA_DONE` after a one-word PCM change. SI3, SI4, and the PCM half of SI8 Applied. No “Stale preview”. |
| JA2-8 Replacement and ABA | PARTIAL | SI1: a frame-count change forces a new analysis. SI4: same-tuple PCM still Applies. Authentic `identity_aba` on the fixture card: new pointers, `aba` false, analysis followed the new PCM (`PREV`, 7 events). Authentic ABA was not reproduced. The hole is bounded, not closed. |
| JA2-9 Project transition validity | BLOCKED | No authentic project load. Session state is not keyed by project. Comparing a project name after chasing a channel pointer was not done, and is not safe. |
| JA2-10 Existing functionality preserved | PASS | `check_code` 0. `tbb_tbh_count` 0. `emu_slice` 43/43 after the version string was taken from `target.h` (`1.3.0-FreePlay0.2h`). Scale/seed 44/44. Frozen G5C-2 81/84 with the same three eighth-lab cycle failures. Eighth-lab adaptation 85/85. SL harness exit 0. Apply 257/258, the miss being an empty-card lookup, plus `identity_aba` 9/9 on the card that holds the wavs. Hard-subset labels 48 PASS, 0 FAIL. `(1256, 0)` holds. |
| JA2-11 Allocation constraints | PASS | No new malloc, free, allocator patch, or interrupt mask. Leaves in SL1, SL6, SL12, SL_LEAVE_DONE, SI9, and SI10: 0 extension allocations, 10 stock mallocs. SI10 `sbrk` stayed `0x2005ca4c`. Session pointer stayed `0x2004e3d0`. |
| JA2-12 Full executable reserve | PASS | Extension 63,284. Margin 204. Reserve 2,048. Ceiling 63,488. `verify.py` SHA-256 `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`. Nothing new was linked, so no candidate spent the margin. |
| JA2-13 Concurrency and reset dependencies | PASS | Documented, not closed. Channel pointers remain stored after cancel. A content hash would dereference them. Concurrent mutation during a scan is unproved. `cfw_ram_check` still drops pages when `fw_millis` goes backwards (`rollover_wrap` still shows that existing path). Project-object lifetime is unmeasured. |

Primary decision: `A2JA2_SOURCE_INTEGRITY_PARTIAL`.

JA2-7 is a demonstrated miss. JA2-8 bounds replacement without closing ABA. JA2-9 is untested. Those three keep the phase partial. JA2-3’s pass is the coverage map, not a source-integrity guarantee.
