# Next-phase recommendation

## Primary decision

`A2JH2_ROLLOVER_CORRECTION_FEASIBILITY_SUPPORTED`

## Secondary findings (established)

1. **Ownership defect reconfirmed** on hybrid image: unsigned wrap clears `cfw_ram` and abandons ~6 560 B (6 objects) per full-chain wrap without free.
2. **Recovery-lifecycle defect established**: after wrap, a new Genesis UI in the same allocator lifetime starts unlocked while the abandoned locked UI remains allocated.
3. **Startup wrapper enables separation**: layout-mismatch after `cfw_reset_init` can own startup invalidation; backward-time need not double as wrap handling.
4. Historical A2H 7 728 B figure is obsolete for hybrid session sizing; mechanism unchanged.

## Immediate next action (exactly one)

**Authorize a narrowly scoped ownership-reset correction phase** that:

- Stops treating unsigned millis wrap / `now < alive_ms` as an ownership-zero condition;
- Relies on `cfw_reset_init` zero + layout validity for startup ownership;
- Audits `alive_ms` stamping so `mod_live` remains correct across wrap;
- Adds regressions: H2 matrix, Fail-7 recovery across wrap, Generate/Apply, warm-reset model, matched-snap H1G3A suite;
- Does **not** modify the stock allocator, does **not** free by magic scan, does **not** add persistent RAM.

Do **not** implement that correction in this stop. Owner review required.

## Explicitly not authorized here

A2J-S1/B/C, P2, flashing, production merge, allocator patch, interrupt masking changes.
