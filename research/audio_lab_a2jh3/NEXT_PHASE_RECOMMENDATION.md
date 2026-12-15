# A2J-H3 next-phase recommendation

## Primary decision

**`A2JH3_STORAGE_LIFETIME_OFFLINE_SUPPORTED`**

Stopping condition **A**: the current GAR1 acquisition path has a sufficiently characterized **static** destination-lifetime contract; physical controller limitations are retained as deployment blockers (not newly introduced software defects).

Supporting summary:

- Logical destinations are stack-local and outlive open/read/close within one synchronous call.
- Observed sector destinations are FIL/FS windows, not the 80 B application buffer.
- Returning failure paths do not publish; close frees FIL on measured paths.
- Emulator success ≠ physical DMA validation; completion-event producer still unknown.

## Immediate next action (exactly one)

**Preserve physical storage completion (event producer + DMA quiescence) and media/FS concurrency as deployment blockers; do not authorize a firmware storage correction or hardware test. Owner selects the next authorized offline research target among remaining independent blockers.**

Minimum future evidence for physical storage (when/if authorized separately):

1. Stock `disk_read` body execution with a modeled or real controller.
2. Identification of the ISR/callback that sets `host+0x6c` bits waited by `0x600c0b94`.
3. Proof that no DMA write to FIL/FS/bounce destinations continues after the wait returns (or an explicit abort/quiesce contract on error/removal).

No hardware testing is authorized by this recommendation.
