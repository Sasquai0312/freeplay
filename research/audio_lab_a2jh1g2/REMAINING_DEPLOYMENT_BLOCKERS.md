# REMAINING_DEPLOYMENT_BLOCKERS — A2J-H1G2

## Preserved / still in force

| Item | Status |
|---|---|
| `STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED` | Preserved — residual not waived by this research |
| `A2JH1G1_RESET_MARKER_OWNERSHIP_BLOCKED` | Accepted — marker class closed |
| Early warm-reset miss (H1G) | Still present on **unchanged** implementation image |
| Authentic warm reset in emulator | Unsupported |
| P2 | **BLOCKED** |
| A2J-S1 / A2J-B / A2J-C | Unauthorized |
| Hardware deployment / flashing / production merge | Unauthorized |
| Millis-rollover / long-uptime leakage | Not investigated; not claimed solved by startup init |
| Cross-reset recovery policy | Undefined; not silently specified |

## What H1G2 changes about the blocker picture

The ownership-marker dead-end no longer forces immediate deferral of *all* reset-signal work: an explicit Reset_Handler initialization boundary is a **credible alternative class**. Until a separately authorized correction is implemented and regression-tested, the stock allocator residual and hardware deployment blocker remain in force.
