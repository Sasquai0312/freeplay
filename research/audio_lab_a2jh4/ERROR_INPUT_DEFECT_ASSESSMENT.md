# A2J-H4 error-input defect assessment

## Concrete defect established

**Yes.** While Genesis owns the screen (`wmode==GENESIS`) in `ST_ERR`, encoder turns were **not consumed** by `cfw_genesis_input` (`return 0`), so `cfw_in_encoder` invoked stock `fw_in_encoder`.

### Evidence classes

| Claim | Evidence |
|---|---|
| Unconsumed return | Static: no `ST_ERR` encoder branch; fallthrough `return 0` |
| Native handler invocation | H4-09: `fw_in_encoder` ×5 with `st==2`, `wmode==7` |
| Native side effect | H4-09/10 texts became `Project` / `Back` / `Play` / `Perform` (stock menu captions) |
| Tempo proxy | Tempo **unchanged** — does **not** refute the defect |
| Genesis config | `param`/`len`/`seed` unchanged during ERR encoder |
| Contract violation | Knobs swallowed; encoder forwarded — violates “consume without action” for ERR |

### Gate criteria matched

- Unintended encoder reaches native while Genesis owns relevant interaction → **yes**
- Unintended native effect (UI navigation captions) → **yes**
- Violates established Genesis interaction contract → **yes**

Not claimed: tempo mutation; Apply of stale preview from encoder; recovery bypass via encoder alone.

## Correction justified

Minimal Genesis-local consume for `kind==4 && ST_ERR`. Implemented and revalidated.
