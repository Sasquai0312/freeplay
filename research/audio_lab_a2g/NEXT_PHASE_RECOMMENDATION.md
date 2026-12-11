# A2G §19/§20: decisions and next-phase recommendation

## Primary decision: `AUDIO_LAB_ALLOCATION_SAFETY_SUPPORTED`

**Supported:**
- The Audio Lab allocation can no longer reach a fatal path. It is a single `_malloc_r(_impure_ptr, 1256)`
  in thread mode, after a fail-closed check whose pass agrees with the allocator on every well-formed
  heap.
- The check-to-allocation race, malformed metadata and exhaustion all end in "No memory" or a valid
  allocation.
- It fits with 232 B to spare above the full reserve.
- Ownership, reuse, the genuine source lifecycle (a stock import and a stock deletion) and the
  regressions pass.

**Not `OFFLINE_VALIDATED`, because G2 is PARTIAL.**
- Seven first-level interrupt sites (vector 116, USB 128/129, and the two non-audio eDMA callbacks'
  downstream sites) have over-approximate target sets.
- No interrupt reaches the allocator over exact edges, but that does not prove that no interrupt
  allocates.
- An allocating interrupt that preempted the thread-mode `_malloc_r` itself could corrupt the
  unlocked heap. That is the hazard every stock allocation already carries; Audio Lab can neither remove
  nor contain it within §22.
- The allocation safety argument is complete for the check and the allocation, but not for that
  interleaving. Every other applicable gate (G1, G3, G4, G5, G6, G7) passes.

No physical-device safety is established by this decision.

## Readiness: `READY_FOR_OWNER_HARDWARE_PREFLIGHT_REVIEW`

`HARDWARE_PREFLIGHT_PLAN.md` is bounded, read-only and recoverable:
- **P0** needs no firmware change.
- **P1** needs a diagnostic image whose probe neither allocates nor calls unverified native code.
- **P2** (Audio Lab on device) stays blocked.

This readiness authorizes owner **review** only. It does not authorize building, flashing or running
anything on hardware.

**The device allocation gate stays BLOCKED** until P1 data and an owner decision on the residual G2
risk exist.

## Recommended next steps (each needs owner authorization)

| Step | Purpose | Resolves |
|---|---|---|
| 1. Owner review of the preflight plan, then P0 (no firmware change) | Firmware identity, recovery files, backups, inventory of representative projects | Preconditions of P1 |
| 2. Restricted phase: build and review the P1 diagnostic image (heap probe only, no Audio Lab allocation) | Real heap occupancy, largest chunk, margin and main-loop cadence on owner-representative projects | Device heap margin (§11 "valid capacity interpretation" on device) |
| 3. Targeted static closure of the seven partial interrupt sites: the vector 116 `std::function` invoker, the USB class-driver handle fields (`0x600c25c0`) and the eDMA downstream sites `0x600b8184` and `0x600ba114` | Exact target sets for the remaining sites | G2 → PASS, or a concrete allocating interrupt path |
| 4. Offline native Apply validation (`NATIVE_APPLY_VALIDATION_PLAN.md`) | Audio Lab events through the native writer in a scratch emulator project | G9 |

Step 3 is a narrowing of known sites, not a repetition of the whole-program inventory. If it finds an
allocating interrupt, the finding applies to the stock firmware as a whole, and the owner should decide
on it before any device allocation.

## Not recommended

- Adopting C2 or changing `verify.py` (not needed: 232 B remain).
- Reducing the reserve.
- Moving the allocation to initialization time (Strategy C) or masking interrupts (Strategy B).
- Repeating the A2G race and capacity experiments without new inputs.
