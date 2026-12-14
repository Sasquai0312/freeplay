# Remaining deployment blockers

## Binding stop this phase

- No safe independently resettable CFW ownership marker under the authorized constraints.

## Retained from prior phases

- Authentic AIRCR warm reset
- Physical rear-reset behavior
- Reset during acquisition
- Confirmation state across reset (where untested)
- Unresolved reset recovery policy
- Millis rollover
- Long-uptime leakage
- Early warm-reset miss (still present; correction not linked)
- Stock allocator concurrency
- Empty allocator locks
- Check-to-allocation race
- Nonreturning native allocation failure
- Interrupt vectors 116, 128, and 129
- Physical storage completion
- DMA buffer lifetime
- SD card removal
- Filesystem concurrency
- File-content consistency
- Error-state encoder behavior
- Physical hardware readiness

`STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED`. P2 remains BLOCKED. A2J-S1, A2J-B, and A2J-C remain unauthorized.
