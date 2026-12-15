# A2J-H4 remaining deployment blockers

Retained (not waived):

## Storage (incl. newly recorded residual)

- `STOCK_STORAGE_COMPLETION_RESIDUAL_DEFERRED_NOT_WAIVED`
- Physical completion-event producer
- Physical DMA quiescence
- Error/timeout transfer termination (physical)
- SD removal / filesystem concurrency / file-content consistency

## Allocator / reset

- Stock allocator concurrency; empty locks; check-to-allocation race
- Nonreturning native allocation failure
- Authentic warm reset; reset-handler bypass; reset during acquisition
- Cross-reset recovery policy
- Vectors 116 / 128 / 129

## Product / musical

- Physical hardware readiness
- Complete seven-lab operation
- Dedicated scale and seed tests
- Image-matched 16/32/64-step GAR fixtures
- Fail-4 restoration
- Explicit heap-preflight rejection (broader suite)
- Complete project Open and Save regression
- Mod harness dependencies

H4 closes the **error-state encoder isolation** residual only.
