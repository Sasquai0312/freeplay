# P1A-S WP3: alternative mechanism comparison

Evidence classes: **S** static call-graph / ownership; **H** host model; **E** firmware-backed emulator (when run). Unresolved indirects remain unresolved.

## Candidates

### A. Toast / `say()` → `fw_toast_show` → redraw FLUSH

| Aspect | Finding |
|---|---|
| Call graph | Trigger → `say` → `fw_toast_show` → display redraw → **FLUSH** |
| Allocation | Dirty **type-7** begin can reach `_malloc_r` / `operator new` (P1A-R) |
| Ownership | Stock toast buffer in UI object |
| Reentrancy | Display-manager; not IRQ-safe by claim |
| Cost | Small code; **unsafe for proven-free presentation** |
| Verdict | **Rejected** (do not bypass) |

### B. Genesis dirty → `DISP_REFRESH` (panel redraw)

| Aspect | Finding |
|---|---|
| Call graph | `g->dirty` → tick → `DISP_REFRESH` → same FLUSH drain |
| Allocation | Same type-7 residual as toast path when unrelated dirty widgets exist |
| Presentation content | Can call `cfw_genesis_render` → `text_f` → `fw_eve_text` |
| `text_f` / type-9 | Direct edges: no `_malloc_r`/`new` in P1A-R scan (**S**) |
| Refresh trigger | **Unresolved** allocation via FLUSH |
| Verdict | Content draw **S-partial**; **refresh not proven free** |

### C. Fixed-size capture record on heap UI object (appended fields)

| Aspect | Finding |
|---|---|
| Call graph | Trigger → `genesis_diag_store` → `genesis_heap_probe_run` / `format` |
| Allocation | None in probe (read-only walk; stack/format locals) (**H** + design). UI object already heap-allocated at Genesis open. |
| Ownership | Trailing fields on `struct genesis_ui` (+72 B; sizeof 3288) |
| Lifetime | Until UI object freed / power cycle; overwritten on next capture |
| Bounds | Walk max 1024; format cap 32; fail-closed statuses |
| IRQ | Not intended for IRQ context |
| Ext `.bss` | **Not used** (linker forbids writable patch sections) |
| Cost | Probe TU + UI hook + 72 B heap; see size manifest |
| Verdict | **Selected for capture** |

### D. Pad LED (`fw_led_set`)

| Aspect | Finding |
|---|---|
| Allocation (S) | Direct closure of `fw_led_set`: no allocator in prior scan |
| Bandwidth | Coarse OK/`?` only — not essential numeric record |
| Verdict | Optional accent; not primary |

### E. New widget CREATE / menus / files / MIDI out

Rejected: CREATE → `operator new`; persistence / out of scope.

## Selected architecture

1. **Capture (essential):** static `genesis_heap_probe` + optional line via Shift+Top; **no toast**, **no dirty required for the capture claim**.
2. **Presentation (separate):** optional `text_f` of last line inside `cfw_genesis_render` when the panel is already being rendered; **presentation safety = PARTIAL** until FLUSH residual closed.
3. Prefer LED only as non-essential accent (not implemented in this phase to save capacity).
