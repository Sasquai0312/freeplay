# Genesis Audio Lab A2G: allocation safety closure and restricted hardware preflight

Evidence classes: **S** static, **E** emulator (Unicorn: virtual Play+ or stock machine code in an
isolated instance), **H** host, **D** physical device. A2G has no D evidence. No hardware was used,
nothing was flashed, and no flashable candidate was published. Times are America/Phoenix (MST, UTC−7).

## A. Phase status and primary decision

**Status: complete; stopped for owner review.**

**Primary decision: `AUDIO_LAB_ALLOCATION_SAFETY_SUPPORTED`.**

The Audio Lab session is now allocated with the stock nonfatal `_malloc_r(_impure_ptr, 1256)`. The call
runs in thread mode, once per power cycle, after a fail-closed free-list check that agrees with the
allocator on every well-formed heap and refuses every malformed one. The check-to-allocation race and
heap exhaustion end in "No memory", never in the fatal `operator new` branch. Ownership, the genuine
source lifecycle, capacity (+232 B above the full reserve) and the regressions pass.

It is not `OFFLINE_VALIDATED` because interrupt reachability (G2) is PARTIAL. No interrupt reaches the
allocator over exact edges, but seven first-level sites keep over-approximate target sets.

**Device allocation gate: BLOCKED.**

## B. Git provenance

| Item | Value |
|---|---|
| Branch | `cursor/audio-lab-a2g-allocation-safety` |
| Base | A2F `601e9a8bbb68842e299307f2f0ed576d3cb1b029` (`cursor/audio-lab-a2f-capacity-recovery`) |
| G6D reference (frozen, unchanged) | `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c` |
| A2G commits | `9e8dc9d` C1 build tooling (02:09); `86f884a` interrupt inventory (02:09); `c188a81` strategy A source and tests (02:26); `afe6fb6` results (04:04); the documents commit is the branch head. All on 2026-12-11 |
| Historical baselines | A0–A2F results and the frozen suites unchanged. The A2E reproduction writes only to `research/audio_lab_a2g/results/a2e_repro/` |
| Not in Git | `PlayPlus_v1.3.0.ppf` (gitignored) and every candidate `.ppf` (under `/tmp`, deleted at the end) |

## C. C1 reproducibility and verifier results

**C1 is frozen.** Patch `src/patches/c1_build_irmerge.patch` (SHA-256 `500b1c4c…11c53c3`) adds
`CFW_EXT_CODEGEN=irmerge`: merged-IR code generation with no internalization. The tool hashes are:
- `build.py`: `20461e88…` (production), `38fc3cc8…` (with C1);
- `link.py`: `dde307e3…`, unchanged;
- `verify.py`: `30019d8d…`, unchanged.

Eight builds from isolated worktrees, all `verify.py` PASS 43/43. Pairs built from different paths are
byte-identical (F1a = F1b; F6a = F6b; F6g = F6h, image `0aea6919…5e6e`). The A2F figures reproduce
exactly. ABI preserved. See `C1_BUILD_REPRODUCIBILITY.md`.

## D. Frozen regression results

| Suite | Result | Class |
|---|---|---|
| G6D C1 (F1a): `verify.py` / G5C-2 / scale and seed | 43/43, 84/84, 44/44 | E |
| A2G (F6g): `verify.py` / scale and seed | 43/43, 44/44 | E |
| A2G (F6g): G5C-2 eight-lab | 85/85 | E |
| A2G (F6g): frozen seven-lab G5C-2, **reported separately** | 81/84. Failures: "tap wrap to melody" (Top lands on Audio, the eighth lab), then "back on turing" and "focus evolve". Identical to A2F | E |
| Eight-lab patch audit | Frozen suite plus `research/audio_lab_a2f/tests/g5c2_interact_8lab.patch`: one added check and one added Top tap; the frozen suite is unchanged | S |
| Audio Lab walkthrough R2 | **31/31** | E |
| Session suite / heap check | 29/29 / 26/26 | E |
| S1 equivalence | Host 3 125/3 125 (IDENTICAL), ARM 324/324 | H, E |
| A2E firmware-backed acquisition and DSP, reproduced | 33/33; check names, details and image SHA identical to the committed A2E results | E, H |

## E. Interrupt-handler indirect-call resolution totals

The whole-program inventory covers the flash image and the ITCM load image: 340 130 instructions, 6 535
functions, 161 handlers and 4 000 interrupt-reachable indirect sites. The large site count is caused by
over-approximation.

**First-level sites: 38.**

| Classification | Sites |
|---|---|
| `RESOLVED_NO_ALLOCATOR_REACHABILITY` | 31 |
| `PARTIALLY_RESOLVED` | 7 (vector 116 ×2, USB 128/129 ×3, eDMA 16–31 ×2) |
| `RESOLVED_ALLOCATOR_REACHABLE` | 0 |
| `UNRESOLVED` | 0 |

Forced invocation of all handlers in the emulator made 0 allocator entries; this is supporting evidence
only. See `INTERRUPT_CALL_TARGET_INVENTORY.md`.

## F. Complete allocator reachability findings

| Context | Finding | Class |
|---|---|---|
| Audio Lab | Exactly one call (`fw_malloc_r`, from `cfw_genesis_tick`), in thread mode | S, E |
| Analysis step | Never allocates | S, E |
| Audio interrupt path | Does not reach the allocator, even over-approximated | S |
| Other interrupt handlers | Do not reach it over exact edges. They do reach it over-approximately from vectors 16–31, 116 and 128/129 | S |
| R2 | Every allocator entry ran with IPSR 0 (547 `operator new`, 683 `malloc`, including the stock import and deletion) | E |
| Allocator lock | None; the newlib lock hooks are `bx lr` | S |

The residual hazard, an allocating interrupt racing a thread-mode allocation, belongs to the stock
firmware. See `ALLOCATOR_REACHABILITY_ANALYSIS.md`.

## G. Heap capacity-check correctness

**The A2F check was defective.** It compared sizes unsigned, but `_malloc_r` tests the difference
signed. A corrupt chunk size ≥ 2^31 + request passed the check, was then skipped by `_malloc_r`, and the
allocation fell into the fatal branch. This is reproduced in E.

**The A2G check is fail-closed.** It enforces address order, non-overlap, the arena bounds, alignment,
the newlib minimum size, a size ≤ arena, and termination.

| Test | Result |
|---|---|
| Differential, 3 000 well-formed lists | 0 mismatches (2 573 fit, 427 refused, of which 100 would have been sbrk-only) |
| Malformed lists | Every malformed shape refused |
| Overall | 26/26 |

See `HEAP_CAPACITY_CHECK_AUDIT.md`.

## H. Alternative allocation strategy evaluation

| Strategy | Outcome |
|---|---|
| **A: nonfatal `_malloc_r`** | **Selected** |
| B: serialized check and allocation | Not viable: the stock firmware has no heap lock, and the only serialization is global interrupt masking, which §22 excludes. Masking only audio does not cover the open paths |
| C: allocation at initialization time | Rejected: no safety gain, retains 1 264 B for every user, and is fatal through `new` |
| D: existing owned workspace | Rejected: no buffer has an exclusive owner |

See `SAFE_ALLOCATION_STRATEGY_COMPARISON.md`.

## I. Allocation race test results

All interleavings were injected; none is an observed native event.

| Interleaving | A2F | A2G |
|---|---|---|
| Heap shrinks between the check and the allocation | Fatal branch | NULL, errno 12, "No memory", slot 0 |
| Heap grows between the check and the allocation | — | Allocation succeeds |
| Corruption during the walk (193 cases) | — | All refused or validly allocated; 0 fatal, 0 faults |

No race-freedom claim is made. See `ALLOCATION_RACE_TEST_RESULTS.md`.

## J. Selected allocation safety strategy and supporting evidence

**Strategy A** (`src/genesis_integration/genesis_audio.c`):

```
genesis_heap_fits(1256) → _malloc_r(_impure_ptr, 1256) → zero, set magic, store in genesis_ui.audio
```

| Property | Evidence |
|---|---|
| Single call site | Link map: `F6g` has 19 `fw_operator_new` and 1 `fw_malloc_r` |
| Called with the real reent | R2: reent `0x200015ec`, the value `_impure_ptr` points to |
| Exactly one allocation in the whole run | R2 |
| Native fatal handling untouched | Every stock and G6D `operator new` keeps its fatal branch |

## K. Session ownership results

| Item | Finding |
|---|---|
| Ownership chain | `cfw_ram.pages → pg.genesis → genesis_ui.audio`. One 1 256 B object, reset in place, reused, never freed |
| Lifecycle coverage | Verified across repeated analysis, cancellation, error recovery, invalidation, lab switching, exit and reopening, a native import and a native deletion (S, E) |
| Orphaning | Possible only with the session's owners, through pre-existing `cfw_ram` resets (u32 `fw_millis` wrap after about 49.7 days of uptime) or memory corruption. That is a leak of 1 264 B, not a dangling pointer |
| Native references | Destruction of the Genesis UI object does not occur: nothing frees it, and no native code references it |

See `SESSION_LIFETIME_VALIDATION.md`.

## L. Genuine source lifecycle results

Two authentic stock pool changes were made in E while a session was cancelled and Genesis was closed:
- **Import:** added entries 11 and 12.
- **"Delete Unused Samples":** removed entries 1–12, including the session's source.

| Observation | Result |
|---|---|
| Session during both changes | Frozen: no step, no PCM read, no allocation |
| Analyses afterwards | Fixtures and the new entry match the reference |
| Deleted slots | "No sample" before any PCM access |
| Pool change during an analysis | Not possible from the panel: input is swallowed and leaving Genesis cancels |

Residual:
- non-panel native pool changes were not investigated;
- identity has no generation counter (ABA would stay memory-safe).

See `SOURCE_INVALIDATION_VALIDATION.md`.

## M. Updated executable and runtime resource measurements

| Quantity | Value |
|---|---|
| Linked extension, F6g | 63 256 B (A2F F6a 63 228 B; **+28 B**) |
| Remaining feature budget above the 2 048 B reserve | **232 B** |
| Code cave | 15 910 B |
| `verify.py` | PASS 43/43 |
| Heap | 1 264 B chunk, at most once per power cycle |
| CFW RAM | 0 B |
| Step stack | 232 B |
| Emulator instructions per 1 024 frames | 46 588 (not a device time) |
| R2 heap | 14 chunks / 56 928 B before the allocation, 55 664 B after; largest chunk 54 108 B |

No shortfall. See `LINKED_RESOURCE_RECHECK.md`.

## N. Native Apply validation requirements

**NOT_TESTED.** What is established (E):
- UI confirmation;
- event mapping;
- the hand-over to `genesis_midi_apply_ex`, through an offline boundary.

The native writer was never run with Audio Lab events. The plan covers destinations, 16/32/64-step
patterns, collisions, capacity, edit policies, scale and chord modes, readback, isolation, cancellation,
empty or invalid results, and undo. See `NATIVE_APPLY_VALIDATION_PLAN.md`.

## O. Acceptance gate matrix

| G1 | G2 | G3 | G4 | G5 | G6 | G7 | G8 | G9 |
|---|---|---|---|---|---|---|---|---|
| PASS (S, E) | **PARTIAL** (S) | PASS, offline (S, E) | PASS (S, E) | PASS, established or constrained (S, E) | PASS (S, E) | PASS (E, H) | PASS, plan only | NOT_TESTED |

See `ACCEPTANCE_GATE_MATRIX.md`.

## P. Separate readiness decision

**`READY_FOR_OWNER_HARDWARE_PREFLIGHT_REVIEW`.** This authorizes owner review only, not building,
flashing or running anything on hardware. The device allocation gate stays BLOCKED until P1 heap data
exists and the owner has decided on the residual G2 risk.

## Q. Proposed hardware preflight plan

| Stage | Content | Status |
|---|---|---|
| P0 | No firmware change: firmware identity, recovery files, SD backup, inventory of representative projects | Proposed |
| P1 | A separately built and reviewed diagnostic image with a read-only heap probe: largest chunk, free total, sbrk headroom, metadata flag, main-loop cadence. No allocation and no unverified call | Proposed |
| P2 | Audio Lab on the device | Blocked |

Recovery follows `research/g5c_3/09_rollback_procedure.md`. See `HARDWARE_PREFLIGHT_PLAN.md`.

## R. Risks, blockers and unresolved questions

1. **G2 (blocker for `OFFLINE_VALIDATED`).** Seven over-approximate first-level sites: the vector 116
   `std::function` invoker, the USB class-driver handle fields, and the eDMA downstream sites
   `0x600b8184` and `0x600ba114`. An allocating interrupt would endanger every stock allocation, not
   only Audio Lab's.
2. **Device heap occupancy on owner projects is unknown.** The emulator's largest chunk is 54 108 B;
   P1 would measure the device.
3. **Watchdog and main-loop timing on the device are unknown.** Emulator instruction counts are not
   device times.
4. Non-panel native pool changes; identity without a generation counter.
5. The OOM flag is already set and `errno` is 12 after boot (emulator). Stock code already fails some
   allocation nonfatally at boot.
6. Native Apply with Audio Lab events is untested (G9).

## S. Deliverables and reproduction instructions

Deliverables are in `research/audio_lab_a2g/`:
- all §21 documents;
- `src/` (integration and C1 patch);
- `tools/`, `tests/`;
- `results/`: build provenance and hashes, map diffs, the interrupt inventory JSON, heap-check, session,
  S1, Genesis, R2 and A2E logs.

Reproduction commands are in `EVIDENCE_INDEX.md`. They are emulator- and host-only, and candidate
`.ppf` files must be deleted after use.

## T. Hardware deployment status

**None.**
- No physical hardware was used.
- Nothing was flashed.
- No flashable candidate was created for distribution or published.
- No merge.
- No native Apply, no native pattern writes, no owner sample changes.
- No C2, no `verify.py` change, no reserve reduction, no feature removal.
- No interrupt masking, no allocator patching, no destructive heap exhaustion.
