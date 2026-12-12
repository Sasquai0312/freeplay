# P1AS-F acceptance gates

P1AS-R gates R1–R5 and R7–R12 stay **PASS**. Evidence is the frozen image (hash match) plus the regressions rerun in this phase. R6 is expanded and closed.

| Gate | Status | Evidence scope |
|---|---|---|
| R1 Frozen P1AS-R and C2-A | **PASS** | Tip `5676bfb0…`; image sha `d2a869cb…`; C2-A `cf73079b…` / `4485aa14…` unmodified |
| R2 Placement | **PASS** | 61436 B, margin 2052, reserve 2048. No relink |
| R3 Capture | **PASS** | Host probe; firmware fields match `n17 f57048 L54108Y`, `heap bad`, and `L48N` |
| R4 Bounded read-only walk | **PASS** | Unchanged probe; invalid head returns status 1 without writes from the probe |
| R5 Presentation correctness | **PASS** | EVE text matches captured count, total, largest, and Y/N |
| **R6a** Direct diagnostic zero-allocation | **PASS** | Presentation window: no probe/text path allocator entry. Scope: hooked entries, this image, emulator |
| **R6b** Transitive native allocator reachability | **PASS** | `_malloc_r`, `operator new`, new thunk, and both delete hooks stayed 0 through paint. Free-list head and sbrk end unchanged. Scope: those entries, Genesis screen |
| **R6c** FLUSH/type-7 target resolution | **PASS** | Exact observed paint path is REFRESH → type-9 `cfw_genesis_render`. FLUSH method and type-7 begin not entered. Static: type-7 begin can malloc; type-9 begin/render direct edges do not. Not an exhaustive compose-target proof for other screens |
| **R6d** Attribution and heap mutation | **PASS** | Paint adds no heap mutation. Leave-Genesis mallocs (10) match an undiagnosed Back. Scope: emulator A–E |
| **R6e** Deferred render and dismissal | **PASS** | Repeat, already-dirty, rapid Back, invalid metadata, shrunk chunks (`L48N`), wmode restore. Transport-active **NOT_TESTED** |
| **R6f** Execution-context safety | **PASS** | Paint runs in the same compose context as an ordinary redraw and does not enter the allocator. No diagnostic frame on an allocator stack during paint |
| R7 Activation and dismissal | **PASS** | P1AS-R 14/14 retained; this phase’s lifecycle table |
| R8 Snapshot consistency | **PASS** | Unchanged double-walk; firmware status 0 on a stable list, status 1 on a bad head |
| R9 Existing functionality | **PASS** | emu_slice **43/43**; G5C-2 **84/84**; scale/seed **44/44** (`results/genesis_emu/`) |
| R10 Resource comparison | **PASS** | P1AS-R comparison stands; this phase did not change the image |
| R11 Verifier | **PASS** | `verify.py` `30019d8d…` byte-identical; not weakened |
| R12 Recovery / abort | **PASS** | P1AS-R owner procedure still applies. Back leaves Genesis. No new persistent diagnostic state |

## R6 rollup

**PASS.** Every material subgate is closed for this offline diagnostic image. Type-7 stays a possible compose target on a screen that actually has a dirty type-7 widget; that target did not run here, and the diagnostic does not use it.

## Decisions

| | |
|---|---|
| Primary | **`P1ASF_DIAGNOSTIC_OFFLINE_VALIDATED`** |
| Readiness | **`READY_FOR_OWNER_DIAGNOSTIC_PACKAGE_REVIEW`** |

Readiness is a review gate. It does not authorize package creation, flashing, or hardware execution.
