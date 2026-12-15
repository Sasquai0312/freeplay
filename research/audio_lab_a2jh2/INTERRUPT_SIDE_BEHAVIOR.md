# Interrupt-side `mod_live` behavior

## Predicate (unchanged)

```c
return cfw_ram.layout == CFW_RAM_LAYOUT && cfw_ram.view.ext == 1 && fw_millis >= cfw_ram.alive_ms;
```

## Controlled observations

| Moment | `mod_live` (predicate probe) | Notes |
|---|---|---|
| Before wrap | `true` | Layout ok, ext=1, time ok |
| Immediate synthetic backward poke (no main-loop check yet) | `false` | `fw_millis < alive_ms` |
| ≤5 ms after poke with main-loop running | `true` again after check | `cfw_ram_check` zeros/restamps; `ext` returns to 1 via ordinary ext check |
| After ownership invalidation + pages rebuild | `true` | New pages; Genesis UI may still be absent |

Evidence: `evidence/interrupt_mod_live.json` plus inline probe log; also wrap traces in scenario JSON `mod_live_before` / `mod_live_after`.

## Interpretation

- Rollover creates a **brief** window where Mod hooks stay inactive (`time_ok == false`) until the first `cfw_ram_check`.
- After invalidation, Mod can become live again without Genesis UI present (ext/pages path).
- This is a **controlled predicate observation**, not a claim of authentic audio-IRQ preemption coverage mid-wrap.

## Limitation

Harness did not instrument IRQ  vectors 116/128/129 during the wrap edge. Do not claim hardware interrupt preemption fidelity.
