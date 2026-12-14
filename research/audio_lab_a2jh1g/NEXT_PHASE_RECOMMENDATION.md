# Next phase recommendation

Decision: `A2JH1G_PERSISTENT_POINTER_DEFECT_ESTABLISHED`

The hybrid image reproduces the early warm-reset miss: when previous `alive_ms` is below the first-check time, `cfw_ram_check` stamps `alive_ms` without zeroing owners, while stock `.bss` has already rebuilt the allocator. That breaks the assumption that Genesis-owned pointers are always cleared before use after reset. A corrective handshake with stock-cleared memory is proposed and not linked.

Authentic AIRCR / physical warm reset remains unavailable in the emulator. Synthetic evidence establishes the detector defect; it is not physical reset proof.

Immediate next action: owner review of the unlinked early-warm-reset detection correction in `CORRECTIVE_PROPOSAL.md`, then a separately authorized millis-rollover and long-uptime investigation.

Neither the correction nor the rollover investigation is started here.

Stop for owner review.
