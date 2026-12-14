# Remaining deployment blockers

Explicitly retained:

- Empty native allocator locks
- Allocator concurrency
- Check-to-allocation race
- Nonreturning native allocation failure
- Interrupt vectors 116, 128, and 129
- Physical storage completion
- DMA destination lifetime
- SD card removal
- Filesystem concurrency
- File-content consistency
- Physical allocation readiness
- Error-state encoder handling
- Millis rollover
- Long-uptime leakage
- Hardware readiness

## Added / reconfirmed this phase

- Early warm-reset miss: `cfw_ram_check` can leave owner pointers while the allocator `.bss` is rebuilt (synthetic model on the hybrid image). Corrective proposal recorded; not implemented.

## Preserved project-lifecycle findings

A2J-H1F leave retirement and A2J-H1F1 Save Project caller classification stand. Indirect project-initialization paths remain a coverage limitation. This phase did not reopen project lifecycle or allocator research beyond the reset dependency above.

`STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED`. P2 remains BLOCKED. A2J-S1, A2J-B, and A2J-C remain unauthorized.
