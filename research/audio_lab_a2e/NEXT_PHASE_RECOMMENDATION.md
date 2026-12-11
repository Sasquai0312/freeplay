# Next phase recommendation (A2E-R)

Readiness: **`NATIVE_INTEGRATION_BLOCKED`**. The blocker is linked capacity, not function. A2E
stops here for owner review.

## Owner decisions required (pick at most one track)

1. **A2F: capacity recovery research (recommended first).**
   - Run a behaviour-preserving size pass on the wrapper, reader and session, verified bit-exact
     with the existing A2E emulator harness.
   - Measure the exact UI floor by dry-linking a non-shipping minimal UI stub.
   - Exit criterion: core + accessor + UI ≤ 2212 B, or a measured shortfall the owner can weigh.
   - No reserve change, no feature removal, no engine change.
2. **Engine re-freeze without 64-bit division.**
   - Saves about 164 B of helpers.
   - Requires an explicit owner decision to reopen the frozen A2C engine, plus full A1/A2C/A2D/A2E
     re-validation.
3. **Capacity trade.**
   - The owner names an existing feature to shrink or retire, or approves a different reserve
     policy.
   - The brief currently prohibits both, so this needs explicit approval.
4. **Pause Audio Lab native work** and keep the validated offline chain as research.

## Carry-forward items for any track

- Use `src/a2e_aeabi.c`, not `a2d_aeabi.c`, for any Thumb build of the engine.
- Fatal OOM after boot: allocate exactly once, small and fixed (2000 B practical). Never probe.
- Pointer in a heap object reached through `cfw_ram.pages`, never in `cfw_ram`.
- A stock sample replace or delete invalidation hook is still unidentified. Until one exists, bind
  only at analysis start and re-check the pool entry before reading results.
- Device-side items need owner-approved hardware work in a later phase:
  - free-heap margin, by read-only free-list observation;
  - `cfw_app_update` cadence and per-slot latency;
  - coexistence with audio rendering.
