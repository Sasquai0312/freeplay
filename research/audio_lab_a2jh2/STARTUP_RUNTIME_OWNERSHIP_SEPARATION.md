# Startup vs runtime ownership separation

## Startup wrapper (H1G3)

- Site: Reset_Handler BL `@0x600303a0` → `cfw_reset_init` `@0x6018f950` (28 B).
- Behavior: zero `cfw_ram[256]`, then tail into stock `__libc_init_array` `@0x6015091c`.
- Does **not** publish `CFW_RAM_LAYOUT`.
- Continues to `cpsie i` / `main`; first `cfw_ram_check` publishes layout and `alive_ms`.

## Demonstrated startup invalidation

Every boot of the corrected image that reaches Reset_Handler executes the zero. Matched snaps are taken after that path. H1G3 offline validation already showed warm-reset residual owners cleared at this boundary. H2-15 confirms the symbol is present and that forward time jumps do not clear ownership.

## Does `cfw_ram_check` still need `now < alive_ms`?

**For authentic startup through the new wrapper: not strictly required for first publication**, because layout is 0 after `cfw_reset_init`, so the layout-mismatch arm zeros/stamps.

**For runtime unsigned millis wrap: the comparison is exactly what triggers ownership clear today** — and causes the leak / recovery unlock.

**For restart paths that bypass the wrapper:** the time comparison remains the only detector (historical early-miss residual still applies if bypass + short previous uptime). Those bypasses are **not** fully enumerated or hardware-validated here (AIRCR / rear-reset / other vectors remain deployment blockers).

## Assessment (question E)

The explicit startup initialization boundary provides a **sufficient design basis** to separate:

1. **Startup ownership** — established by zero + later layout publication; and  
2. **Runtime timekeeping** — elapsed UI timers, seed mixing, dimming, etc., which already use unsigned deltas and do not need ownership reset on wrap.

It does **not** by itself prove every native restart reaches the wrapper. Correction designs must retain a reset signal for bypasses or explicitly accept residual risk (see blockers).

## Do not remove the backward-time condition in this phase

Authorized research only. Removal/replacement is a future corrective phase.
