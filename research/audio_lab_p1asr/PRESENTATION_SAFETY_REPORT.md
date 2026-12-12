# P1AS-R Presentation Safety Report

## Selected path

Minimal numeric presentation using established firmware edges:

1. Format with existing `put_u` into a **stack** buffer inside `cfw_genesis_render`.
2. Draw with existing `text_f` → `fw_eve_text` (P1A-R / P1AS: direct edges show no `_malloc_r` / `operator new`).
3. Trigger redraw with `g->dirty = 1` after capture.

Toast / `say` remains **rejected**.

## FLUSH / type-7 investigation (existing evidence)

| Topic | Finding | Class |
|---|---|---|
| Dispatch | Dirty Genesis panel → tick → `DISP_REFRESH` → display-manager FLUSH drain | S (P1A-R / P1AS) |
| Type-7 begin | Stock dirty-widget begin can reach `_malloc_r` / `operator new` when unrelated dirty widgets exist | S |
| `text_f` / type-9 | Direct call edges clean of allocator | S |
| Toast path | `say` → `fw_toast_show` → same FLUSH family | **Rejected** |
| New evidence this phase? | No material new static closure of type-7 | — |

Conclusion: **FLUSH/type-7 remains unresolved**. Setting `dirty` to force presentation re-enters that residual. Presentation correctness (glyphs / values) is demonstrated in firmware-backed EVE logs; **transitive allocation-free presentation is not closed**.

## Firmware-backed observations (this phase)

- EVE TEXT observed: `n17 f57048 L54108Y` after Shift+Top.
- Capture-phase extension-LR malloc count: **0**.
- This does **not** prove FLUSH drain is allocation-free on all dirty-widget sets.

## Alternatives considered

| Option | Result |
|---|---|
| Toast | Rejected (prior safety problems; no new mitigating evidence) |
| Speculative framebuffer writes | Rejected (undocumented / unsafe) |
| LED-only | Insufficient for owner numeric recording on-panel |
| Capture without dirty | Capture-safe but presentation may not appear until unrelated redraw |

## Gate impact

- R5 Presentation correctness: **PASS** (values shown match captured fields in activation).
- R6 Transitive allocation-free diagnostic path: **PARTIAL** (capture PASS; presentation refresh residual open).
- Packaging readiness: **DIAGNOSTIC_PACKAGING_BLOCKED**.
