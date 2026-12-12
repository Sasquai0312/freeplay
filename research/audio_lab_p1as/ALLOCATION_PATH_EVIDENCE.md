# P1A-S allocation-path evidence

## Capture path (selected)

```
BTN_TOP + shift + ST_CFG
  → genesis_heap_probe_run(&g->diag)
       → walk_once ×2 (read-only free-list walk, Floyd)
       → read fw_sbrk_end
  → g->diag_valid = 1
  → return
```

| Check | Result | Scope |
|---|---|---|
| Probe calls `_malloc_r` / `operator new` | **No** (source + host model) | H/S |
| Probe mutates free-list / sbrk | **No** (read-only) | S |
| Toast / `say` on capture | **No** | S |
| `g->dirty` set on capture | **No** | S |
| Host probe tests | **PASS** | H |
| Firmware-backed capture under malloc hook | **NOT_RUN** (optional; capture has no alloc sites) | E |

Unresolved indirects: none in the probe TU itself. Free-list pointers are data, not code.

## Presentation paths (not adopted)

| Path | Alloc residual | Status |
|---|---|---|
| Toast / `say` → FLUSH → dirty type-7 | `_malloc_r` possible | **Rejected** |
| Dirty → `DISP_REFRESH` → FLUSH | Same type-7 residual | **Unresolved** |
| Firmware `text_f` draw | Direct edges clean (P1A-R S); refresh not free | **Not implemented** (capacity) |

Absence of observed allocations in an emulator run would not alone prove safety; capture is argued from construction + static absence of allocator calls.
