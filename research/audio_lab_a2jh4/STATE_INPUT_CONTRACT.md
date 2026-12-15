# A2J-H4 state input contract

Established from `cfw_genesis_input` + Audio Lab UI behavior (not newly invented).

| State | Encoder | Shift+encoder | Click | Shift+click | Bottom | Back | Pads |
|---|---|---|---|---|---|---|---|
| Configuration | Adjust focused param/value | Next/prev param | Generate | Regen seed + generate | Toast “Generate first” | Leave Genesis (`return 0`) | Track select / lab-specific |
| Valid preview | Page | Param | Generate | Regen+generate | Apply (if eligible) | Invalidate → stay in Genesis CFG path via invalidate | Swallowed |
| Acquisition error | **Consume without action** (post-H4) | **Consume without action** | Retry generate | Regen+retry | No Apply | Invalidate → CFG | Swallowed |
| Replace confirm | Page | Param | Generate | Regen+generate | Replace apply | Cancel confirm → preview | Swallowed |
| Recovery-locked | Consume in ERR (post-H4) | Same | Toast “Recovery required” | Same | Toast + may force ERR | Shift+Back blocked; Back from ERR still invalidates | Swallowed |
| After Genesis exit | Native `fw_in_encoder` | Native/pages | Native | Native | Native | Native | Native |

## Intended error-state actions

- Retry: Click / Shift+Click
- Return to configuration: Back (invalidates preview)
- Cancel/exit: Back then ordinary leave from CFG
- Do **not** forward encoder to stock while Genesis owns ERR
- Do **not** Apply stale preview from ERR (Bottom already gated on `ST_PREV`)
