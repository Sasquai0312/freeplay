# Remaining deployment blockers (preserved)

Unchanged list; H2 does not clear any of these:

- Authentic AIRCR reset validation
- Physical rear-reset validation
- Restart paths bypassing the startup wrapper
- Reset during active acquisition
- Cross-reset recovery policy
- Stock allocator concurrency
- Empty allocator locks
- Check-to-allocation race
- Nonreturning native allocation failure
- Interrupt vectors 116, 128 and 129
- Physical storage completion
- DMA buffer lifetime
- SD removal
- Filesystem concurrency
- File-content consistency
- Error-state encoder input
- Integrated retained-functionality regression
- Physical hardware readiness

**Stock allocator residual:** `STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED`.

**P2:** remains **BLOCKED**.

## Outstanding H1G3A regression obligations (not resolved by H2)

- Full seven-lab functionality depth
- Dedicated scale and seed suite
- Missing 32-step GAR fixture
- Fail-4 restoration
- Explicit heap-preflight refusal regression completeness
- Complete project Open and Save regression
- Mod harness dependencies
