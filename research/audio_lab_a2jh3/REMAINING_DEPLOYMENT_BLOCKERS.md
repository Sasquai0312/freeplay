# A2J-H3 remaining deployment blockers

Independent blockers **retained** (not waived by H3):

## Storage / media

- Physical `disk_read` completion (event ISR + any DMA after it)
- Physical DMA quiescence / destination release safety under real USDHC
- Unresolved SD removal during transfer
- Filesystem concurrency
- File-content consistency while a handle is open

## Allocator / reset (prior)

- Stock allocator concurrency
- Empty allocator locks
- Check-to-allocation race
- Nonreturning native allocation failure
- Interrupt vectors 116, 128 and 129
- Authentic AIRCR reset
- Physical rear-reset validation
- Reset-handler bypass coverage (`RESET_HANDLER_BYPASS_RESIDUAL_DEFERRED_NOT_WAIVED`)
- Reset during acquisition
- Cross-reset recovery policy
- Stock allocator residual (`STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED`)

## Product / musical

- Error-state encoder input
- Integrated musical regression
- Physical hardware readiness
- Complete seven-lab navigation and operation
- Dedicated scale and seed suite
- Image-matched 16-, 32- and 64-step GAR fixtures (musical suite)
- Fail-4 restoration
- Explicit heap-preflight rejection testing
- Complete project Open and Save regression
- Mod harness dependencies

H1G3A musical gate failures (G3A08/G3A16 obligations) remain as prior obligations, not H3 regressions.

Rollover ownership correction (H2A) is **not** reopened.
