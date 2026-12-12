# P1A-S WP4: selected architecture and rationale

## Separation

| Path | Mechanism | Safety claim target |
|---|---|---|
| **Capture** | Shift+Top → `genesis_heap_probe_run(&g->diag)` | Allocation-free, bounded, fail-closed |
| **Presentation** | **Not in firmware** this phase | Remains PARTIAL (FLUSH residual + capacity) |

## Capture design

- Fixed-size numeric record (`genesis_heap_probe`, 32 B) + valid/pad on **`struct genesis_ui`** (sizeof 3216→3252; early harness offsets unchanged).
- **No extension `.bss`** — CFW linker rejects writable patch sections.
- **No firmware string formatting** — capacity; host may format from fields.
- UI object zero-filled on `fw_operator_new`.
- No dynamic allocation in the probe; no native heap mutation.
- Documented stock addresses via `symbols.ld`.
- Double-walk + Floyd cycle + signed-size checks; unstable → fail-closed.

## Trigger

Shift+Top in Genesis `ST_CFG`: run probe into `g->diag`, set `g->diag_valid`, return. No toast/`say`. No `g->dirty`.

## Presentation

Not implemented under the capacity ceiling. Toast remains rejected. Dirty→`DISP_REFRESH` FLUSH residual remains unresolved. LED/`text_f` stay design options for a later authorised step.

## Rationale

Essential diagnostics are numeric fields. Immediate presentation is not required for capture closure. Prefer the smallest mechanism that fits ≤63 488 B while preserving Audio Lab `gc_keep` and the production verifier.
