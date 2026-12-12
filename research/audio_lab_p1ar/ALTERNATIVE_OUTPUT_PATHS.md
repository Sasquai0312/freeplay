# P1A-R: alternative non-allocating diagnostic output paths

**Context:** Stock `say()` → `fw_toast_show` → redraw is **`PARTIAL`** for allocation freedom (`TOAST_REDRAW_CALL_GRAPH.md`): FLUSH can dispatch a dirty type-7 widget whose `begin` reaches `_malloc_r`. Diagnostic output should avoid that unverified virtual dispatch.

Constraint reminder: do **not** combine Audio Lab with the diagnostic; keep probe read-only.

Evidence: **S** static; **E** not required for recommending existing CFW primitives already used on-device in G6D.

---

## Ranking

| Rank | Path | Avoids toast FLUSH? | Alloc (S) | Fit for probe string |
|---|---|---|---|---|
| **1** | Genesis panel `text_f` / existing dirty redraw | Yes | Type-9 / CFW panel render: no direct `_malloc_r`/`new` in stock type-9 begin/render; CFW `dlw`/`fw_eve_*` closures also show none over direct edges | Best: show `H n…` on the open Genesis screen |
| 2 | Pad LEDs via `fw_led_set` / `cfw_led_set` | Yes | `fw_led_set` `0x600ac580` direct closure: no allocator | Pass/fail or coarse bands only (not full probe text) |
| 3 | Keep toast anyway | No | Residual type-7 FLUSH | Reject for “proven free” claim |
| 4 | New file / USB / MIDI out | N/A | Out of P1 scope; risks persistence / extra stacks | Do not use |

---

## 1. Top alternative — Genesis on-panel text (fixed buffer + `text_f`)

**Already in tree:** `genesis_ui.c` draws with `struct dlw` + `text_f()` / `cfw_key_tile()` on the CFW-replaced panel widget (`dlw.h`: stock rect type **9**, vtable replaced so `render` streams EVE commands).

**Why it is safer than toast (S):**

- No call to `fw_toast_show` / redraw `0x600d9908` / display `FLUSH` from the diagnostic trigger.
- Probe already formats into a stack `char line[32]` (`p1a_probe_ui.patch`); that buffer can be copied into a field on `struct genesis_ui` (or drawn directly from a stack temporary during `draw` if the frame is synchronous with the trigger).
- Type **9** widget begin/render: no direct allocator edge in the same scan used for toast widgets.
- `text_f` → `fw_eve_text` `0x600a9a1c`: no direct allocator edge in this scan.

**Sketch (design only; not applied in P1A-R):**

1. On Shift+Top (or approved trigger): `genesis_heap_probe_run` + `format` into `g->diag_line[32]` (or stack → member).
2. Set `g->dirty = 1` (already done in the provisional patch).
3. In the existing Genesis draw path, `text_f(&d, …, g->diag_line)` on a spare row (one job: show the probe line).
4. Do **not** call `say()` / `fw_toast_show` for the probe.

**Limits:** Visible only while Genesis is open; owner must read the panel. That matches a restricted diagnostic better than a toast that is not proven free.

---

## 2. Pad LED encoding

**Primitives:** `fw_led_set` (`symbols.ld` `0x600ac581`); CFW `colors.c` / `cfw_led_set` hook already drives pad colours.

**Use:** Encode coarse results (e.g. ok vs `heap ?`, or largest-chunk band) as pad colours without any display-manager FLUSH.

**Limits:** Cannot carry the full `H n… f… L…` string; fine as a secondary signal, not as the primary numeric report.

---

## 3. What not to use for the diagnostic claim

| Path | Reason |
|---|---|
| Stock toast / `say()` | FLUSH residual → type-7 → `_malloc_r` (S); see call-graph doc |
| Audio Lab session / `_malloc_r` from extension | Forbidden by P1 design |
| SD / project writes | Persistence risk; out of scope |
| New menu screen / CREATE widgets at trigger time | CREATE calls `operator new` (`0x600aafa4` type handlers) |

---

## 4. Recommendation

For P1A-R / packaging review: **reject toast as the sole proven-free diagnostic channel.** Implement (in a later authorised change) **on-panel Genesis `text_f` output** of the existing 32-byte probe string, optionally with a LED ok/`?` accent. Keep Audio Lab absent from the diagnostic image.
