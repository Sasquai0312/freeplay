# A2J-H3 acceptance gate matrix

| Gate | Requirement | Result | Evidence class |
|---|---|---|---|
| H3-A01 | Exact corrected baseline established | **PASS** | H2A PPF SHA-256 `3fe94051…`; branch from `82a151aa…` |
| H3-A02 | Matched fixture provenance established | **PASS** | `MATCHED_FIXTURE_PROVENANCE.md`; snaps built pre-stage |
| H3-A03 | Historical storage evidence reconciled | **PASS** | `HISTORICAL_STORAGE_EVIDENCE.md` |
| H3-A04 | Actual GAR1 acquisition path characterized | **PASS** | `GAR_ACQUISITION_CALL_PATH.md`; H3-01 trace; map sites `0x6019a916`… |
| H3-A05 | Logical vs physical destination distinguished | **PASS** | Stack logical vs FIL/FS `disk_read` args (`STORAGE_DESTINATION_TRACE.tsv`) |
| H3-A06 | Memory-region suitability assessed | **PARTIAL** | Regions classified; controller accessibility not proven |
| H3-A07 | Direct and bounce paths characterized | **PARTIAL** | Static F0A + aligned observed args; path not executed |
| H3-A08 | Completion-event producer assessed | **PARTIAL** | Consumer known; producer not found |
| H3-A09 | Successful completion contract assessed | **PARTIAL** | Static wait-before-return; physical DMA not validated |
| H3-A10 | Error and timeout termination assessed | **PARTIAL** | Errors PASS (H3-03..07); timeout BLOCKED (H3-12) |
| H3-A11 | Cache-maintenance contract assessed | **PARTIAL** | Static conditional clean/inv; not executed under hook |
| H3-A12 | Destination lifetime assessed | **PASS** | Ownership TSV; stack ⊇ sync call; FIL free on close |
| H3-A13 | Returning failure behavior assessed | **PASS** | H3-03..07, H3-13 |
| H3-A14 | Card-removal dependencies preserved | **PASS** | Residuals documented; not waived |
| H3-A15 | Emulator limitations documented | **PASS** | Throughout; hook ≠ DMA |
| H3-A16 | Corrective implications assessed | **PASS** | No link; retain implementation |
| H3-A17 | Firmware implementation unchanged | **PASS** | Research/harness only |
| H3-A18 | Independent deployment blockers preserved | **PASS** | `REMAINING_DEPLOYMENT_BLOCKERS.md` |

A successful emulator read is **not** classified as physical DMA validation.
