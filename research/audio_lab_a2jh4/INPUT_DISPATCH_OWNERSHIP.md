# A2J-H4 input dispatch ownership

## Path (Pages → Genesis)

1. Stock listener vtable slots patched to `cfw_in_*` (`screen.c`).
2. `cfw_in_encoder` → `POINTS(4, a, b)` macro:
   - `cfw_points_input` ∨ (`cfw_lfo_input` ∨ `cfw_colors_input` ∨ `cfw_pages_input`)
3. `cfw_lfo_input` routes `WMODE_GENESIS` to `cfw_genesis_input`.
4. Return **1** = event consumed (stock not called). Return **0** = fall through.
5. If POINTS does not return, `cfw_in_encoder` may call `cfw_encoder_shift` (Shift) or `fw_in_encoder` (`0x600d9e5c`).

## `cfw_genesis_input` return semantics (pre-correction)

| State | kind 4 (encoder) | kind 2/3 (knobs) | Back / Click / Bottom |
|---|---|---|---|
| `ST_CFG` | Consume; adjust value/param | Consume | Per button rules |
| `ST_PREV` / `ST_CONFIRM` | Consume; page/param | Consume | Per button rules |
| `ST_ERR` | **Fall through → `return 0`** | Consume | Back→CFG+invalidate; Click→retry; Bottom no Apply |

## Residual origin

The `ST_ERR` encoder path had no dedicated branch. After CFG/PREV/CONFIRM checks, execution reached `return 0`, so `fw_in_encoder` ran while Genesis still owned `wmode==GENESIS`.

Knobs (`kind` 2/3) were already swallowed in all Genesis states — encoder was the asymmetry.

## Correction (this phase)

```c
if (kind == 4 && g->st == ST_ERR)
    return 1; /* consume; do not forward to stock while Genesis owns ERR */
```

Confined to Genesis-local input. No global dispatch change.
