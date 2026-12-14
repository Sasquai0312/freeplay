# Acceptance gates

Path class for the executed call: **B.** File > Save Project reached `0x60102b32` only after leave had retired the snapshot and the preview.

| Gate | Result | Class | Evidence |
|---|---|---|---|
| HF1-01 Baseline provenance | PASS | hash compare | Container `3840fb65…` matches A2J-H1D. Span 62,856. `repo_head` is A2J-H1F `d92d3a2` |
| HF1-02 Direct call instruction | PASS | static image | `0x60102b32` bytes `ca f7 b3 fa` decode to `bl #0x600cd09c`. Trace link register at init was `0x60102b36` |
| HF1-03 Containing function | PASS | static image | `0x60102b10` through the tail at `0x60102b46`. Callers `0x600e6b80` and `0x60105a68` only |
| HF1-04 Execution context | PASS | emulator, plus caller scan | Menu while the preview was valid did not enter the handler. Save after leave did. Not a boot or reset reference |
| HF1-05 Initialization purpose | PASS | static image and emulator | Saves the current dirty project when `//Project/settings` exists, then calls the same init used by Open. `r0` was project `0x2001cc08`. Callee sets `r1` to 1 |
| HF1-06 Genesis lifecycle relationship | PASS | emulator | Leave's retired state was already in place at the `bl`. Session `0x20046648` stayed allocated |
| HF1-07 Stale snapshot and preview | PASS | emulator | Valid 0, events 0, hash 0, phase `CANCELLED` at the init instruction and after return. No stale exposure |
| HF1-08 Evidence limitations | PASS | recorded | Save-question caller not executed. Hooks start after boot. Indirect init calls stay out of scope. See the evidence index |
| HF1-09 Implementation unchanged | PASS | hash compare | No source edit. No hook, allocator patch, or packaging. Container removed after the trace |
| HF1-10 Independent blockers | PASS | preserved | Allocator residual stays deferred and not waived. P2 stays blocked. The list below is unchanged |

## Preserved blockers

- Stock allocator concurrency
- Empty allocator locks
- Check-to-allocation race
- Nonreturning native allocation failure
- Interrupt vectors 116, 128, and 129
- Early warm reset
- Persistent session pointer validity
- Millis rollover
- Long-uptime leakage
- Physical storage completion
- DMA destination lifetime
- SD card removal
- Filesystem concurrency
- File-content consistency
- Error-state encoder handling
- Physical hardware readiness

A2J-S1, A2J-B, and A2J-C stay unauthorized. The previously unenumerated indirect project-initialization paths remain a coverage limitation.
