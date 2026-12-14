# Acceptance gates

| Gate | Result | Why |
|---|---|---|
| SOC1 Baseline provenance | PASS | S0A, S0B, A2J-A, and the frozen-image hash are recorded in `BASELINE_PROVENANCE.md`. This branch starts at S0B `b37ec76`. |
| SOC2 Internal sample placement | PASS | Pool `+0x0c` is the buffer base, `+0x10` is the frame capacity, `+0x14` is the high-water cursor. Placer `0x600ca5fc`. Live imports landed on that cursor. |
| SOC3 Multiple-sample storage | PASS | bb_long at `0x804d900c`, cc_new at `0x804d9bc4` and `0x804d9ee4`. Distinct spans. Outer cursor unchanged. Hashes match the source payloads. |
| SOC4 Actual deletion and reuse | PASS | Slots 1 and 2 left the pool. Cursor rewound by their 1,600 bytes. No PCM wipe. The next import reused `0x804d9bc4`. The toast was not the evidence. Middle-sample sliding was not the executed path. |
| SOC5 Authentic project load | PASS | No, then Open on `/Gamma`. Name Gamma01, log text "Opening project", slot 0 gamma, hash of the aa_short payload. |
| SOC6 Project-induced PCM mutation | PASS | Same pointer `0x804d900c`. Hash changed from bb_long to gamma. 576 CPU bytes + 1,024 host bytes. Outer cursor unchanged. |
| SOC7 Pool and destination invalidation | PARTIAL | Slot 0 and the pointer value were reused while the bytes changed. The internal cursor moved backward. A voice pointer was not held across the load. A destination-pattern address was not tracked. A second load was not run. |
| SOC8 Execution-path reachability | PARTIAL | File > Open Project, No, and Open are verified on the stock image. Genesis-during-load was not executed. No deferred load was observed; that is not a proof that none exists. |
| SOC9 Observed write paths | PARTIAL | Import, delete, and playback separate CPU stores from host SD writes, or record that there were none. The load's 1,600 bytes are split 576/1024 and the hash matches. The load's CPU program counter was not logged on that run. Sample-buffer DMA was not observed and is not modeled. |
| SOC10 Acquisition safety implications | PASS | A retained pointer is not a snapshot. The outer cursor does not detect the overwrite. The edit lock and interrupt masking do not cover the main-thread placer. Genesis exclusion of the menu remains untested on this image. |
| SOC11 Frozen artifact | PASS | Availability was assessed. The image is not on disk. Inputs that remain are listed. Nothing was relinked. |
| SOC12 Historical baselines | PASS | No firmware object, verifier, reserve, or prior result file was modified. Suites were not re-run and were not regraded. |
| SOC13 Deployment blockers | PASS | Listed in `NEXT_PHASE_RECOMMENDATION.md`. A2J-S1, A2J-B, and P2 stay unauthorized. |

Gates that are PARTIAL are not failed tests. The missing pieces are named in the scenario table.

## Scenarios

| ID | Result | Execution |
|---|---|---|
| PL1 First sample import | PASS | Authentic. bb_long, slot 0, `0x804d900c` |
| PL2 Second distinct import | PASS | Authentic. cc_new at a new span. A second copy also landed in slot 2 |
| PL3 Actual unused deletion | PASS | Authentic. Tail slots removed and the cursor rewound. Slot 0 stayed |
| PL4 Import after deletion | PASS | Authentic. probe reused `0x804d9bc4` |
| PL5 Replacement and reuse | PASS | Authentic. The reused span hashed to probe. bb_long was not moved |
| PL6 Native project selection | PASS | Authentic. `/Gamma` highlighted, Open labeled on button 9 |
| PL7 Save confirmation | PASS | Authentic. Button 3, labeled No, dismisses the question |
| PL8 Successful project load | PASS | Authentic. Gamma01, "Opening project" |
| PL9 Storage before and after the load | PASS | Authentic. Same pointer, new hash, internal cursor backward, outer cursor still |
| PL10 Multiple transitions | NOT_TESTED | One load completed. A second load was not run |
| PL11 Playback references | PARTIAL | Playback did not modify the span. No voice pointer was shown across the load |
| PL12 Reachability during Genesis | NOT_TESTED | Stock image. Frozen image missing. Static notes only |
| PL13 Frozen artifact recovery | PASS as a negative result | Searched. Not found. Not rebuilt |
