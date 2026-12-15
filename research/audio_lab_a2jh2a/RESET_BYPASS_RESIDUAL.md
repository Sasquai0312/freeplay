# Reset-handler bypass residual

## Difference from removing `now < alive_ms`

| Event | Old detector | Corrected (Play+) |
|---|---|---|
| Supported Reset_Handler → `cfw_reset_init` | Zero via wrapper; layout 0 | Same |
| Unsigned millis wrap, same allocator lifetime | Cleared ownership (leak/unlock) | **Preserves** ownership |
| Hypothetical restart that rebuilds heap **without** wrapper and **without** clearing layout | Would clear via time compare | **Would preserve** stale roots → UAF risk |

## Demonstrated vs hypothetical

- Demonstrated supported path: Reset_Handler BL wrap (H1G3).
- No concrete reachable bypass that rebuilds the allocator without the wrapper was established in this offline phase.
- Early warm-reset miss / AIRCR / rear-reset remain unverified on hardware.

**Disposition:** `RESET_HANDLER_BYPASS_RESIDUAL_DEFERRED_NOT_WAIVED` — deployment blocker, not a stop for this offline correction.
