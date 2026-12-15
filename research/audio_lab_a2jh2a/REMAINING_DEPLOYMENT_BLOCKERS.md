# Remaining deployment blockers

Closed by this phase (offline): rollover-induced ownership abandonment and recovery unlock on Play+.

**Retained:**

- Authentic AIRCR reset validation
- Physical rear-reset validation
- Reset mechanisms bypassing the startup wrapper (`RESET_HANDLER_BYPASS_RESIDUAL_DEFERRED_NOT_WAIVED`)
- Reset during active acquisition
- Undefined cross-reset recovery policy
- Stock allocator concurrency / empty locks / check-to-allocation race
- Nonreturning native allocation failure
- Interrupt vectors 116, 128, 129
- Physical storage completion
- DMA destination lifetime
- SD removal / filesystem concurrency / file-content consistency
- Error-state encoder input
- Outstanding integrated functionality regressions (seven-lab depth, s32 GAR, etc.)
- Physical hardware readiness
- `STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED`
- P2 **BLOCKED**

Successful rollover correction does **not** claim absence of all long-uptime leaks from other causes.
