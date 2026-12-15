# A2J-H5 remaining deployment blockers

Integrated offline acceptance does **not** waive:

**Allocator:** empty locks; DTCM concurrency; check-to-allocation race; nonreturning allocation failure; vectors 116/128/129.

**Storage:** physical completion-event producer; DMA quiescence; timeout/error termination; SD removal; FS concurrency; file-content consistency.  
Disposition: `STOCK_STORAGE_COMPLETION_RESIDUAL_DEFERRED_NOT_WAIVED`.

**Reset/recovery:** authentic AIRCR; rear-reset; reset-handler bypass; reset during acquisition; undefined cross-reset recovery.  
Disposition: `RESET_HANDLER_BYPASS_RESIDUAL_DEFERRED_NOT_WAIVED`.

**Other:** authentic interrupt-side behavior; physical MIDI validation; physical hardware readiness.

Also retain: `STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED`.

P2 remains **BLOCKED**. No hardware execution under this authorization.
