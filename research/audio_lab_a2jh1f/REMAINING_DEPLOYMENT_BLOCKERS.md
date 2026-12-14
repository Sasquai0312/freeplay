# Remaining deployment blockers

`STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED`

The owner deferred further allocator investigation. That deferral does not accept the residual for hardware and does not waive concurrency. No allocator patch was made. These remain unresolved:

- Empty allocator locks (`bx lr` at the lock tails).
- Heap-inspection concurrency.
- Check-to-allocation race between `genesis_heap_fits(592)` and `operator new`.
- Nonreturning native allocation failure.
- Interrupt vectors 116, 128, and 129.
- GPT1 indirect callback reachability.
- USB class-layer allocator reachability.

Also preserved, and not investigated in this phase:

- Early warm reset.
- Persistent pointer validity.
- Millis rollover.
- Long-uptime leakage.
- Physical storage completion.
- DMA destination lifetime.
- SD card removal.
- Filesystem concurrency.
- File-content consistency.
- Error-state encoder input. A turn during the error state did not change tempo and did not block the later File menu. The input is still not swallowed. Pressing Back afterward is not a fix.
- Physical allocation and hardware readiness.

P2 remains BLOCKED. A2J-S1, A2J-B, and A2J-C remain unauthorized.

`AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED` and `HYBRID_RHYTHM_SNAPSHOT_PROTOTYPE_APPROVED` stay in force. This phase does not widen them to hardware.
