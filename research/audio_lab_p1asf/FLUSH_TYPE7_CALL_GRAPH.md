# P1AS-F FLUSH / type-7 call graph

## Name collision

`WMODE_GENESIS` is **7**. That is the CFW view mode, not display-widget type 7.

| Object | Identity |
|---|---|
| Genesis panel widget | Stock **type-9** vtable `0x600770fc`, render slot replaced by `cfw_wave_render` (`0x6018d19d`) |
| Widget type 7 | Vtable `0x600776b4`, begin `0x600b43c8` |
| Display manager | Vtable `0x60076b88` |

## Path actually taken by diagnostic presentation

```
Shift+Top
  → genesis_heap_probe_run          (numeric fields only)
  → g->diag_valid = 1
  → g->dirty = 1
cfw_genesis_tick
  → if dirty && elapsed >= 40 ms: clear dirty
  → DISP_REFRESH  vt+0x08 = 0x600ab134     (enqueue slot; no allocator calls)
display compose pump 0x600ab198            (runs continuously; not entered via the FLUSH method)
  → widget vt+0 = cfw_wave_render
  → cfw_genesis_render 0x6019cffd
  → put_u on a stack buffer + text_f → fw_eve_text
```

`DISP_REFRESH` (`0x600ab134`) only inserts the slot id into the display manager’s ring. It does not call `malloc` and it does not call the FLUSH method.

## FLUSH method

`vt+0x14` = `0x600ab350`. It loops while a compose flag or a non-empty dirty ring is set and calls `0x600ab198`.

| Class | What was established |
|---|---|
| Exact, diagnostic presentation | FLUSH method **not entered**. Type-7 begin **not entered**. `sniprintf` **not entered**. |
| Exact, ordinary Genesis redraw | Same: REFRESH 1, `cfw_genesis_render` 1, FLUSH 0, type-7 0 |
| Exact, leave Genesis | FLUSH method entered **once**, with or without a prior diagnostic capture |
| Over-approximate | FLUSH/compose can dispatch whatever widget types are dirty. Type-7 begin reaches `_malloc_r` over direct edges (P1A-R witness: begin → `sniprintf` `0x601517e0` → `_malloc_r`). |
| Emulator-observed | Across idle, redraw, capture, presentation, repeat, invalid heap, shrunk chunks, and dismissal, **type-7 begin count stayed 0**. |

Observed targets are not an exhaustive set of every widget the compose pump could call on another screen.

## Type-9 vs type-7 static closure (stock direct edges)

| Method | Entry | Allocator in direct-edge closure |
|---|---|---|
| type-9 begin | `0x600b15f0` | none |
| type-9 render | `0x600b1628` | none (CFW replaces this slot) |
| type-7 begin | `0x600b43c8` | `_malloc_r` |
| type-7 render | `0x600b463c` | none |

## Ownership and lifetime

- Diagnostic numbers live in the Genesis UI object (`diag` at 3208, `diag_valid` at 3240).
- The visible line is a stack buffer inside `cfw_genesis_render`. It is not a heap string and not a toast buffer.
- EVE command bytes are the existing display-list path (`text_f` / `fw_eve_text`).
- Dismissal returns `wmode` to a non-Genesis screen. The same leave path allocates whether or not the diagnostic ran.

## Interrupt / async

Presentation ran on the same UI compose context as an ordinary encoder redraw. No malloc stack was recorded during presentation, so no diagnostic frame was observed inside an allocator. Dismissal mallocs return to stock `operator new` (`lr` `0x600ad670`) and menu constructors around `0x600e9e7e`, not to type-7 begin.
