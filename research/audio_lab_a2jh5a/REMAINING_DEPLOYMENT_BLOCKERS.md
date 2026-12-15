# Remaining deployment blockers (preserved, not waived)

- Stock allocator concurrency; empty allocator locks; check-to-allocation race
- Native nonreturning allocation failure
- Interrupt vectors 116, 128, 129
- Physical storage completion-event producer; DMA quiescence; timeout/error termination
- SD card removal; filesystem concurrency; file-content consistency
- Authentic AIRCR reset; physical rear-reset; reset-handler bypass; reset during acquisition
- Cross-reset recovery policy; authentic interrupt-side behavior
- Physical MIDI validation; physical hardware readiness

P2 remains BLOCKED. Full offline acceptance (when achieved) does not waive these.
