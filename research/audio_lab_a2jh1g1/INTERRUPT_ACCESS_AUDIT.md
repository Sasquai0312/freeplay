# Interrupt-side access audit

## Consumers before main-loop check

| Entry | Path | Current validity |
|---|---|---|
| `mod_live` | `screen.c` | `layout == CFW_RAM_LAYOUT && view.ext == 1 && fw_millis >= alive_ms` |
| `cfw_reader_gain` | audio IRQ | calls `mod_live` before `cfw_mod_block` |
| `cfw_tgt_note` | audio IRQ | calls `mod_live` before `cfw_mod_note` |

## Finding

`fw_millis >= alive_ms` is not proof of current-boot ownership. After an early miss, layout can still look valid, `alive_ms` is small, and once millis catches up with `view.ext == 1`, `mod_live` can become true while heap owners are from a prior lifetime.

A handshake correction would need the same partner condition in `mod_live` (or equivalent) so interrupt-side code cannot observe ownership as valid during or before publication. A narrowly scoped predicate change would be in scope if a marker existed. Broad interrupt masking is not authorized and is not proposed.

## Status

Interrupt-side hardening is **not implemented** because marker ownership is blocked. This is an assessed dependency of any future handshake, not a separate interrupt-access stop of its own: the binding stop is the missing marker.
