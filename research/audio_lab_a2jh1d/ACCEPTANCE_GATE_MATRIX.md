# Acceptance gates

Decision: `A2JH1D_FILE_ALLOCATION_PREFLIGHT_OFFLINE_VALIDATED`

| Gate | Result | Class | Evidence |
|---|---|---|---|
| HD01 Exact baseline | PASS | Relink before the edit | Container `1260ec03…e803c2af`, span 62,840 |
| HD02 Heap inspection contract | PASS | Disassembly plus direct calls | 592 becomes request 600. Live largest chunk 54,108, `fits` returned 1. A 16-byte chunk and an odd pointer returned 0. `sbrk` headroom 24 |
| HD03 Caller-side refusal | PASS | Source and corrected disassembly | `genesis_heap_fits(0x250)` immediately before `fw_file_open` |
| HD04 Rejected preflight skips open | PASS | Actual UI, injected return 0 | HD3, HD4, HD8: open count 0 |
| HD05 Rejected preflight skips FIL allocation | PASS | Actual UI, injected return 0 | Those rows: FIL allocation count 0 and free count 0 |
| HD06 Snapshot and preview retired | PASS | Actual UI | Phase `CANCELLED`, valid 0, live events 0 |
| HD07 Binding and confirmation retired | PASS | Actual UI | Hash 0. HD4 confirmation went from 1 to 0 |
| HD08 Native destination unchanged | PASS | Actual UI readback | HD3 stayed empty. HD4 kept step 2 note 40 through the following Apply |
| HD09 Recovery lock preserved | PASS | Actual UI | Refusals left recovery 0. HD5 left recovery 1 |
| HD10 Later acquisition succeeds | PASS | Actual UI, same emulator | HD7 and HD7b. HD7_apply wrote 7 steps |
| HD11 Musical behavior | PASS | Actual UI | Root, gate, velocity, mismatch, and 16/32/64 Apply |
| HD12 Same-visit regeneration | PASS | Actual UI | HD9 and Shift+Click: zero opens, preview stayed valid |
| HD13 Production verifier | PASS | Static `check_code` | 0 errors, 0 `tbb`/`tbh`. `emu_slice` was not started |
| HD14 Reserve preserved | PASS | Link measurement | Span 62,856. Margin 632. Ceiling 63,488. Reserve 2,048 |
| HD15 Race remains open | PASS | Corrected disassembly plus A2J-H1C | The check does not cover a later null from `operator new` |
| HD16 Allocator unchanged | PASS | Byte compare | `operator new`, the flag store, and `0x600ad6a0` match the baseline image |

HD2 and HD6 are direct calls. They were not UI clicks. The UI refusals are injected returns, labeled as such in the trace.
