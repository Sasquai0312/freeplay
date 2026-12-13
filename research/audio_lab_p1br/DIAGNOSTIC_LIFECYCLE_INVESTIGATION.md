# Diagnostic lifecycle investigation

## Conclusion

The diagnostic arm lives on the `genesis_ui` object. Closing Genesis destroys the type-9 display widget and leaves that object in place. `diag_valid` and the numeric probe fields stayed set. The next open painted the previous line. The 14/14 suite stopped when the view mode left Genesis, so it never opened Genesis again.

## The object and the widget

`state()` in `cfw/src/genesis_ui.c` allocates `struct genesis_ui` once with `fw_operator_new` into the `cfw_pages_genesis` slot and returns that pointer until the slot is cleared. The slot lives in `cfw_ram.pages` (`cfw/src/pages.c`, `pg()`). The Back handler's recovery comment states that the heap object is gone at the next power-on.

`view_close` in `cfw/src/sliceview.c` calls `DISP_FLUSH` and then `DISP_DESTROY` on the slot, then sets `wmode` to 0 and `widget` to 0. That destroys the display widget. It does not free the `genesis_ui` object.

On both the frozen image and the corrected image the object address stayed `0x2004d670` from the first open through Back and the next open. `lit` went to 0 while the view was closed, which is the hidden-view flag being cleared on an object that still exists. The widget was destroyed. The owner object was not.

`cfw_genesis_tick` runs every frame from `cfw/src/mod.c`. When the view magic is wrong, `wmode` is not Genesis, or the view is not alive, the tick sets `g->lit = 0` and `g->scr = 0` and returns. Before this phase that return did not write `diag_valid` or `g->diag`.

## Entry, Back, and the next open

`cfw_menu_screen_update` creates a new type-9 widget (stock vtable replaced by `cfw_wave_render`) when Genesis is the wanted submenu, then calls `cfw_genesis_enter`. Enter, when `!g->lit`, sets `st` to config, clears `prev.valid`, picks a track, and sets `lit` to 1. It does not clear `diag_valid`.

Back on the config screen returns 0 from `cfw_genesis_input` (`return 0; /* stock leave */`). That is the native leave. Back is swallowed only for recovery, confirm, error, and preview. The diagnostic test sits on `ST_CFG`, so Back is the stock path, `view_close` runs, and the widget is destroyed.

The next menu update calls enter again. `lit` is 0, so enter reinitializes the visit and sets `lit`. Render then sees `diag_valid == 1` and formats the stored numbers with `put_u` and `text_f` at y=194. No new Shift+Top is required. That is the line the owner still saw after reopening Genesis.

## Frozen-image trace

Command, from the repo worktree, against the frozen container:

```
VPLAY_DIR=/tmp/p1asr-vplay python3 research/audio_lab_p1br/tools/p1br_lifecycle_repro.py \
  /opt/cursor/artifacts/PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf \
  --out research/audio_lab_p1br/results/frozen
```

Trace SHA-256 `de3ff73d54bf8a6afcbf00e417f84e369dfcaafb80fa84eb7cb1f0d3b173ffc9`. Container SHA-256 `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100`.

| Tag | wmode | lit | diag_valid | count | largest | heap line |
|---|---:|---:|---:|---:|---:|---|
| entered | 7 | 1 | 0 | 0 | 0 | absent |
| capture | 7 | 1 | 1 | 17 | 54108 | `n17 f57048 L54108Y` |
| repeat | 7 | 1 | 1 | 17 | 54108 | `n17 f57048 L54108Y` |
| after_back | 0 | 0 | 1 | 17 | 54108 | absent from the display log |
| after_leave_ticks | 0 | 0 | 1 | 17 | 54108 | absent from the display log |
| reopened | 7 | 1 | 1 | 17 | 54108 | `n17 f57048 L54108Y` painted again |

`reproduces_hardware_stale_line` is true. The same object is open after reentry. While the view is closed the display log has no heap line, because the widget is destroyed. The arm and the numbers are still in the object, and the next open paints them.

The recorded `lines` arrays also contain `need MIDI` when that ordinary panel string is drawn. It starts with `n`. The heap line is the `n<count> f<total> L<largest>Y|N` string, or `heap bad`.

## Correction

The leave tick is the boundary that already drops `lit` after the widget is gone, and it is the boundary Audio Lab already uses to cancel an in-flight analysis. The inject adds, at that site only:

```
g->diag_valid = 0;
for each byte of g->diag: store 0 through a volatile byte pointer
```

The loop is 32 stores. It does not call malloc or free and it does not write the free list. Render is unchanged. Shift+Top still stores the probe and sets `diag_valid`. The type-9 jump in `cfw_wave_render` remains the paint path.

Enter was left unchanged. The tested sequence is Back until the view is closed, then a later open. Ticks run between those gestures, so the leave path has already cleared the arm before the next enter. A close and an open inside one menu update was not the hardware sequence and was not tested separately.

The corrected image was built only for this offline check and was removed afterward. See `LINKED_RESOURCE_REPORT.md`. It is not an install candidate.
