# A2G §18: acceptance gates

Evidence scopes:
- **S:** static (disassembly, link maps, source);
- **E:** emulator (Unicorn: the virtual Play+, or stock machine code in an isolated instance);
- **H:** host;
- **D:** physical device. No gate has D evidence.

A PASS never implies device behaviour.

| Gate | Result | Evidence scope of the result | Basis |
|---|---|---|---|
| **G1 C1 build integrity** | **PASS** | S, E | 8 builds from isolated worktrees of G6D `5fbdddf9`. Each configuration built twice from different paths is byte-identical (image, extension, merged bitcode and object). `link.py` and `verify.py` unchanged from G6D; `verify.py` PASS 43/43 on all eight. ABI preserved: the same hooks and patch records, and the complete G6D suites pass on G6D C1 (`C1_BUILD_REPRODUCIBILITY.md`) |
| **G2 Interrupt reachability** | **PARTIAL** | S (E supporting only) | Whole-program inventory: 38 first-level sites, 31 exact with no allocator reach, 7 `PARTIALLY_RESOLVED` (vector 116, USB 128/129, eDMA 16–31 downstream), 0 `UNRESOLVED`, 0 `RESOLVED_ALLOCATOR_REACHABLE`. No handler reaches the allocator over exact edges, but a complete proof is not achieved. The audio interrupt path does not reach the allocator even over-approximated (`INTERRUPT_CALL_TARGET_INVENTORY.md`) |
| **G3 Allocation safety** | **PASS (offline scope)** | S, E | Strategy A: one thread-mode `_malloc_r(_impure_ptr, 1256)` with no fatal path, after a fail-closed check. 26/26 stock-code tests: 3 000-case differential with 0 mismatches; every malformed list refused; the injected check-to-allocation race gives NULL and "No memory", never fatal; 193/193 injected walk corruptions refused or allocated, 0 faults. R2: exactly one allocation from the extension, reent `0x200015ec`, IPSR 0. Within the offline scope no unresolved fatal risk remains *for the Audio Lab allocation*. The pre-existing hazard of an allocating interrupt racing any thread-mode allocation is carried by G2, not hidden here (`HEAP_CAPACITY_CHECK_AUDIT.md`, `ALLOCATION_RACE_TEST_RESULTS.md`, `SAFE_ALLOCATION_STRATEGY_COMPARISON.md`) |
| **G4 Session ownership** | **PASS** | S, E | Single 1 256 B object owned by `genesis_ui.audio`; reset in place; reused across all R2 analyses, cancellation, errors, invalidation, exit and re-entry, a native import and a native deletion; never freed. Orphaning is possible only through pre-existing `cfw_ram` resets (u32 `fw_millis` wrap) or corruption, which leak the owners too; no dangling path (`SESSION_LIFETIME_VALIDATION.md`) |
| **G5 Source lifetime** | **PASS (established or explicitly constrained)** | S, E | **Established** with two genuine stock pool changes while a session exists, a stock import and the stock "Delete Unused Samples". In both, the cancelled session stays frozen (no step, no PCM read, no allocation). Afterwards every analysis binds to the current entry: the fixtures and the new entry match the reference, and the deleted slots give "No sample" before any PCM access. Identity is checked before every chunk; injected invalidation gives "Sample changed". **Constrained:** no pool change is possible from the panel during an analysis (input swallowed; leaving Genesis cancels). **Residual:** non-panel native pool changes not investigated; identity has no generation counter (ABA stays memory-safe) (`SOURCE_INVALIDATION_VALIDATION.md`) |
| **G6 Executable capacity** | **PASS** | S, E | F6g 63 256 B linked; **+232 B** above the full 2 048 B reserve; `verify.py` PASS 43/43; all labs and features retained; +28 B for the safety changes; no C2 (`LINKED_RESOURCE_RECHECK.md`) |
| **G7 Regression** | **PASS** | E, H | G6D C1 (F1a): G5C-2 84/84, scale/seed 44/44. A2G (F6g): `verify.py` 43/43, scale/seed 44/44, eight-lab G5C-2 85/85, session suite 29/29, heap check 26/26, S1 host 3 125/3 125 and ARM 324/324, A2E firmware-backed experiment 33/33 (identical to the committed A2E results), R2 walkthrough 31/31. The frozen seven-lab G5C-2 suite on F6g gives 81/84; its 3 failures are reported separately: they come from the eighth lab in the Top cycle ("tap wrap to melody" lands on Audio; "back on turing" and "focus evolve" follow) and are identical to A2F F6m. The eight-lab patch adds one check and one Top tap; the frozen suite is unchanged |
| **G8 Hardware preflight** | **PASS (documentation)** | — (plan only) | Bounded, read-only, recoverable plan: P0 without firmware change, P1 diagnostic probe (no allocation, no unverified call), P2 blocked; rollback per `research/g5c_3/09_rollback_procedure.md`. Nothing executed (`HARDWARE_PREFLIGHT_PLAN.md`) |
| **G9 Native Apply** | **NOT_TESTED** | — | UI confirmation, event mapping and hand-over to `genesis_midi_apply_ex` established (E); the native writer with Audio Lab events not run. Plan in `NATIVE_APPLY_VALIDATION_PLAN.md` |

## §11 acceptance

| Condition | Status |
|---|---|
| Correct allocation-size calculation | Yes: request `((n+3)&~3)+8` = 1 264 B, matched by the check (S, E) |
| Valid capacity interpretation | Yes: signed-difference semantics matched; sizes bounded by the arena (S, E) |
| Consistent heap inspection | Yes for well-formed lists (3 000/3 000); corrupt lists refuse (E) |
| No unresolved unsafe check-to-allocation race | Yes for the Audio Lab allocation: the race outcome is NULL, not fatal (E, injected). Interrupt allocation itself is not excluded (G2) |
| Predictable failure handling | Yes: "No memory", slot stays 0, retry possible (E) |
| Verified session ownership | Yes (G4) |
| No cumulative allocation | Yes: 1 allocation over the whole R2 run (E) |
| No unauthorized memory access | Yes within scope: reads only the free list, the arena bounds and `_impure_ptr`; PCM reads bounded by the identity check (S, E) |
| No degradation of native audio or scheduling | Within the investigated scope: allocation and analysis run in the main loop, in 4 × 256-frame slices; the audio interrupt path is untouched (S, E). Device timing is not measured |

**Device allocation gate: BLOCKED.** It requires device heap data (P1) and an owner decision on the
residual G2 risk. G3 PASS is an offline result.
