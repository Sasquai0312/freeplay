# Owner boundaries

**P2 remains BLOCKED.** A2J-S1/B/C remain unauthorized. Keep the working 0.2g device baseline and the stacked PRs unchanged.

- STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED covers empty locks, concurrency, vectors 116/128/129, preflight-to-allocation race and nonreturning new failure.
- RESET_HANDLER_BYPASS_RESIDUAL_DEFERRED_NOT_WAIVED covers AIRCR, rear reset, startup bypass, reset during acquisition, cross-reset recovery policy and authentic interrupt behavior.
- STOCK_STORAGE_COMPLETION_RESIDUAL_DEFERRED_NOT_WAIVED covers completion-event provenance, DMA quiescence on success and error/timeout, removal, competing filesystem writers and file consistency.

Physical MIDI, audio and device readiness remain unverified. No residual assessment, hardware access, flashing, packaging, deployment or merge was performed.
