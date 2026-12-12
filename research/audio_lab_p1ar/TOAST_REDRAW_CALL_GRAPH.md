# P1A-R: toast redraw call graph (12 virtual/indirect sites)

**Verdict: `PARTIAL` — toast path not proven allocation-free.**

Toast-owned display leaf calls and type-0/6 widget methods have **no** `_malloc_r` / `operator new` edge over direct calls (S). The redraw ends in display-manager **FLUSH**, which drains a **global** dirty queue and dispatches widget `begin`/`render` virtuals. Widget **type 7** `begin` reaches `_malloc_r` over direct edges via sniprintf (S). Emulator observation of live targets during a Genesis toast was **not** obtained offline (E): `cfw/tools/emu.py` stubs the toast/EVE path; no full EVE model here.

Evidence tags: **S** = static on stock `PlayPlus_v1.3.0.ppf`; **E** = firmware-backed emulator (not run for this residual).

Tooling: `research/audio_lab_p1ar/tools/toast_redraw_resolve.py` (extends A2H `toastscan.py`). Raw run: `results/static/toast_redraw_resolve.txt`.

---

## 1. Entry path

| Step | Address | Notes |
|---|---|---|
| `say()` | CFW `genesis_ui.c` | Stack `msg[32]`; no heap |
| `fw_toast_show` | `0x600d99c0` | `strncpy(toast+0x19, msg, 0x20)` via `0x600ec040` → `0x60151a76`, then redraw |
| redraw | `0x600d9908` | 12 `blx` sites; sets `toast+0x18 = 1`, stores millis at `toast+0x3c` |

A2H direct-call closure of `fw_toast_show` still holds: 4 functions, **no** allocator over direct edges (`research/audio_lab_a2h/results/static/toast_call_closure.txt`).

---

## 2. Object / vtable provenance (S)

Toast widget layout (ctor `0x600d9758`, wired from UI attach `0x600e3378` / call `0x600e3420`):

| Offset | Content |
|---|---|
| `+0` | Display manager pointer (`[[toast]]` = vtable `0x60076b88`) |
| `+4` | Unused by redraw (UI-relative pointer from ctor) |
| `+8` | Clock object (copied from `UI+0x2f8`, from platform/controller `vt+0x1c`) |
| `+0xc` | Background slot (CREATE type **0**) |
| `+0x10` | Text slot (CREATE type **0**) |
| `+0x14` | Aux slot (CREATE type **6**) |
| `+0x18` | Visible flag |
| `+0x19` | Message buffer (33 bytes incl. NUL) |
| `+0x3c` | Last show timestamp (millis) |

Widget CREATE (`disp vt+0` → `0x600aafa4`) allocates at **UI construction**, not on redraw. Redraw never calls CREATE.

Display-manager slot names used below match `cfw/targets/playplus-1.3.0/target.h` (`DISP_*`) plus disassembly for `SET_POS` (`+0x18`) and `SET_TEXT` (`+0x34`).

---

## 3. The 12 sites — targets and allocator reachability

Register load pattern (all display sites):

```
r0 = [toast]           ; display
r3/r5 = [[r0] + slot]  ; method from vtable 0x60076b88
```

Clock site: `r0 = [toast+8]`; `r3 = [[r0]+0]`.

| # | Site | Insn | Object | Vtable slot | Stock target (S) | Direct alloc? |
|---|---|---|---|---|---|---|
| 1 | `0x600d991c` | `blx r5` | disp | `+0x18` SET_POS | `0x600aadec` | No (leaf field stores) |
| 2 | `0x600d992a` | `blx r5` | disp | `+0x1c` SET_SIZE | `0x600aae08` | No |
| 3 | `0x600d9938` | `blx r3` | disp | `+0x34` SET_TEXT | `0x600aaeac` → type0 `vt+0x10` `0x600b47e8` | No (`str r1,[r0,#0x10]; bx lr`) |
| 4 | `0x600d9948` | `blx r5` | disp | `+0x18` SET_POS | `0x600aadec` | No |
| 5 | `0x600d9952` | `blx r3` | disp | `+0x24` SHOW | `0x600aae48` | No |
| 6 | `0x600d995c` | `blx r3` | disp | `+0x24` SHOW | `0x600aae48` | No |
| 7 | `0x600d9966` | `blx r3` | disp | `+0x28` HIDE | `0x600aae60` | No |
| 8 | `0x600d9970` | `blx r3` | disp | `+0x08` REFRESH | `0x600ab134` | No (queue slot) |
| 9 | `0x600d997a` | `blx r3` | disp | `+0x08` REFRESH | `0x600ab134` | No |
| 10 | `0x600d9982` | `blx r3` | disp | `+0x0c` MARK_COMPOSE | `0x600aaf44` | No |
| 11 | `0x600d998a` | `blx r3` | disp | `+0x14` FLUSH | `0x600ab350` → compose `0x600ab198` | **See §4** |
| 12 | `0x600d9992` | `blx r3` | clock | `+0x00` get-time | millis reader family (`0x600b1394`) | No (counter load) |

Unique display methods: 8. Sites 1/4, 5/6, and 8/9 share targets.

Toast-owned widget methods exercised when FLUSH composes only those slots:

| Widget | Vtable | begin `+0` | render `+8` | Direct alloc? |
|---|---|---|---|---|
| type 0 (text/bg) | `0x600776f4` | `0x600b4808` | `0x600b4d40` | No (EVE helpers only) |
| type 6 (aux) | `0x60077170` | `0x600b19fc` | `0x600b1c38` | No |

Clock: exact flash vtable symbol for the platform clock object was not recovered; `fw_millis` reader `0x600b1394` is a load from `0x200064c8` with no allocator edge (S).

---

## 4. FLUSH residual (why not proven free)

`FLUSH` (`0x600ab350`) loops calling compose `0x600ab198` until the dirty queue and EVE idle. Compose performs **indirect** calls:

- widget `vt+0` (begin/draw) at `0x600ab288`
- widget `vt+8` (render) at related sites
- widget `vt+8` style path at `0x600ab1f6`

Those targets are **any** widget currently in the display table dirty set, not only toast slots.

Static scan of all CREATE types 0–12:

| Type | begin direct alloc? |
|---|---|
| 0–6, 8–12 | No |
| **7** | **Yes** — `0x600b43c8` → `0x601517e0` (sniprintf) → `0x60153bf4` → **`_malloc_r` `0x60150bf4`**; also `operator new` in that closure |

So:

1. If FLUSH runs with a dirty type-7 widget, the toast show path **can** reach the allocator (S, over-approximate on “which widgets are dirty”, exact on type-7 begin).
2. Toast-only type-0/6 compose has no direct allocator edge (S), but FLUSH does not isolate toast slots.
3. Shared EVE helper closures still contain secondary indirect/table sites (SPI/GPIO style); none of those closures hit `_malloc_r` / `new` over **direct** edges in this scan (S). They are not a separate proven residual beyond type 7.

**Emulator (E):** not run. Offline unicorn stubs toast/allocator/EVE (`cfw/tools/emu.py`). Closing the dirty-set question needs either a device trace or an EVE-capable harness that records `blx` targets at the 12 sites during `say()`.

---

## 5. Claim boundary

| Claim | Status |
|---|---|
| Probe + `say` stack format allocation-free | Yes (P1A) |
| `fw_toast_show` strncpy + redraw: no **direct** alloc edge | Yes (A2H + this work) |
| All 12 redraw virtuals resolved to alloc-free targets in every reachable context | **No** |
| Toast safe as sole diagnostic output under “proven allocation-free UI” | **Reject / do not claim** |
| Residual if toast kept for UX | FLUSH ⊕ dirty type-7 (and any future widget begin that gains alloc edges) |

**Decision for P1A-R:** treat stock toast as **not proven allocation-free**; prefer a non-toast output path (`ALTERNATIVE_OUTPUT_PATHS.md`) for the diagnostic.

---

## 6. Key addresses (quick index)

| Symbol / role | Address |
|---|---|
| `fw_toast_show` | `0x600d99c0` |
| toast redraw | `0x600d9908` |
| toast ctor | `0x600d9758` |
| display manager vtable | `0x60076b88` |
| FLUSH / compose | `0x600ab350` / `0x600ab198` |
| type 0 / 6 / 7 vtables | `0x600776f4` / `0x60077170` / `0x600776b4` |
| type 7 begin | `0x600b43c8` |
| `_malloc_r` | `0x60150bf4` |
| `operator new` | `0x600ad664` |
| `fw_millis` reader | `0x600b1394` |
