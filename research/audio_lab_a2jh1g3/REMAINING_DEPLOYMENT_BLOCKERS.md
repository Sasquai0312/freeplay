# REMAINING_DEPLOYMENT_BLOCKERS — A2J-H1G3

Still in force (not waived):

- Authentic AIRCR reset validation
- Physical rear-reset validation
- Resets that bypass demonstrated Reset_Handler boundary
- Reset during active acquisition
- Undefined cross-reset recovery policy
- Millis rollover
- Long-uptime leakage
- Stock allocator concurrency / empty allocator locks
- Check-to-allocation race
- Nonreturning native allocation failure
- Interrupt vectors 116, 128, 129
- Physical storage completion / DMA buffer lifetime
- SD removal / filesystem concurrency / file-content consistency
- Error-state encoder input
- Physical hardware readiness
- **`STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED`**
- P2 **BLOCKED**; A2J-S1/B/C unauthorized
