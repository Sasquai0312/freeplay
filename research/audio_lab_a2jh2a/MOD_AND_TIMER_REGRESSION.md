# Mod and timer regression

## `mod_live` (predicate preserved)

Still: `layout==CFW_RAM_LAYOUT && view.ext==1 && fw_millis >= alive_ms`.

Near-wrap seed keeps `fw_millis` above prior `alive_ms` until wrap completes; after `run_ms`, `cfw_ram_check` stamps `alive_ms=now` without clearing ownership. Observed `mod_live` true before poke, after poke (near-wrap), and after run (H2A05/H2A09 traces).

A synthetic poke of `fw_millis` **below** `alive_ms` still forces `mod_live` false until the next stamp (H2 interrupt probe class) — brief Mod inactivity without ownership destruction.

No interrupt masking changes. No additional Mod guards removed.

## Other linked timers

Genesis arm/redraw/seed, screen dim/fade: unsigned elapsed deltas unchanged; ordinary entry/Generate/Apply exercised in matrix and musical suite. Not a full stock-timer audit.
