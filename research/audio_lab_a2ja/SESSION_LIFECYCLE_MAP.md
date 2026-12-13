# Audio Lab session lifecycle

Source of the map: frozen C2-A `genesis_ui.c` / `genesis_audio.c` at `cf73079`, plus the A2J-A leave and binding edits in `src/a2ja_session.patch`. The widget and the session are different objects.

## Two lifetimes

The Genesis panel is a stock type-9 widget. `view_close` destroys that widget (`DISP_DESTROY`). The `genesis_ui` object is allocated once into `cfw_ram.pages` and survives the close. `g->audio` is a separate 1,256-byte `genesis_audio` allocated on the first analysis (`GA_MAGIC` `0x47414131`) and reused. Widget destruction does not free either object and does not, by itself, invalidate analysis.

`cfw_genesis_tick` runs from the main loop. When `wmode` is no longer Genesis, that tick is the demonstrated leave observation. It already cancelled `GA_RUN`. It did not cancel `GA_DONE`. This phase does not assume the tick runs for every native navigation or project load. A path that never leaves `WMODE_GENESIS`, or that drops the pages pointer without the tick, is outside the tested set.

## Retained fields that own an analysis

| Field | Where | Role |
|---|---|---|
| `g->audio` | UI +3208 | Session pointer. Not cleared on enter or leave. |
| `a->magic`, `a->phase` | session +0, +33 | Reuse key, and `IDLE/RUN/DONE/ERR_*/CANCELLED`. |
| `a->ch0`, `a->ch1`, `a->channels`, `a->frames` | session | Pool tuple captured at `begin`. |
| `a->src`, `a->steps`, `a->pad` | session +32..+35 | Slot, phrase length, and (after this phase) sensitivity percent. `pad` was previously unused. |
| `a->step_frames`, `a->pos`, `a->limit`, `a->vel[]` | session | Tempo window and the onset result. |
| `g->asrc`, `g->len`, `g->dens` | UI | Current slot, length, sensitivity. |
| `g->st`, `g->n_ev`, `g->events[]` | UI | Preview screen state and the exact events Apply writes. |
| `g->prev` | UI | Preview contract. `prev.valid` is set by `genesis_midi_preview_build`. |
| `g->dest_fp_hash`, `g->pattern_id`, `g->fp[]` | UI | Destination and pattern binding for Apply. |
| `g->lit` | UI +27 | 0 after the leave tick. The next enter treats the visit as new. |

`genesis_audio_cancel` changes only `GA_RUN` to `GA_CANCELLED`. Clearing `lit` or `st` does not cancel a finished analysis and does not stop a native operation that is already outside this state machine.

## Visit sequence

1. **Create.** First `genesis_audio_get` after `genesis_heap_fits`. One malloc of 1,256 bytes. Later calls return the same object when the magic matches. Failure returns null and the UI says “No memory”.
2. **Enter.** `lit == 0` sets `st = CFG`, `param = P_LAB`, `prev.valid = 0`, chooses a MIDI track, sets `lit = 1`, then `invalidate()`. That drops `n_ev`, the destination hash, and evolution scratch. It does not free `g->audio` and it does not change `a->phase`.
3. **Source selection.** Encoder on the sample parameter writes `g->asrc`. Changing slot, length, or sensitivity calls `invalidate()` (preview drop). This phase also retires a `GA_DONE` analysis on those three parameters while the lab is Audio.
4. **Analysis start.** Click calls `do_generate` → `generate_audio`. If the phase is not a still-valid `GA_DONE`, `begin` binds the pool tuple, sets `step_frames = rate * 15 / bpm`, clears `vel[]`, stores the sensitivity in `pad`, and sets `GA_RUN` / `ST_RUN` / “Analyzing”.
5. **Progress.** While `wmode` is Genesis and `st == ST_RUN`, the tick calls `genesis_audio_step` for up to four chunks. Each chunk re-checks `same_source`. A mismatch becomes `GA_ERR_CHANGED`.
6. **Completion.** `step` returns `GA_DONE` and the same tick calls `do_generate`. On frozen C2-A that consume path did not re-check the source. This phase consumes only when `audio_binding_ok` passes, then sets `GA_IDLE` and builds the preview (`ST_PREV`).
7. **Failure.** `GA_ERR_READ` (“No sample”), `GA_ERR_CHANGED` (“Sample changed”), `GA_ERR_ENGINE` (“Analysis failed”), or an empty onset buffer (“No onsets”). `st` becomes `ST_ERR`. The object remains.
8. **Cancel.** Leave during `ST_RUN` calls `genesis_audio_cancel` and sets `ST_CFG`. A `GA_DONE` or `GA_IDLE` session is not cancelled by that call.
9. **Preview.** Successful `do_generate` fills `prev` (including `valid`), copies events, hashes the destination, and sets `ST_PREV`.
10. **Regenerate.** Shift+Click mixes a new seed and calls `invalidate()`, then `do_generate`. Audio analysis does not use that seed. A still-valid `GA_DONE` can be consumed; after a normal preview the phase is already `GA_IDLE`, so regenerate starts a new analysis.
11. **Apply.** Bottom on `ST_PREV` calls `do_apply`. `preflight_apply` is unchanged: preview valid, event count, track, pattern id, destination hash, and for Audio `genesis_audio_source_matches`. Mismatch toasts “Stale preview” and writes nothing.
12. **Exit.** The leave tick cancels `GA_RUN`. This phase also retires `GA_DONE` to `GA_CANCELLED`, clears `prev.valid` and `dest_fp_hash`, and if `st` is `PREV` or `CONFIRM` sets `CFG`. It does not call `invalidate()` (that would discard evolution state) and it does not allocate or free.
13. **Reentry.** Same UI object, same session object, `lit` set again, preview cleared by enter’s `invalidate()`. A completed analysis does not survive the leave tick.
14. **Project transition.** Not executed. No verified project-load gesture is wired in the harness. If the load closes the Genesis view, the leave tick runs. If it does not, this phase did not observe it.
15. **Source replacement.** A pool change that alters pointers, channel count, or frames fails `source_matches` on the next consume and on Apply. An in-place PCM edit does not.
16. **Session reuse.** The same 1,256-byte object is reused across visits. Reuse of its velocities requires a passing binding check and a phase that is still `GA_DONE`. Leave clears that phase.

## Same-turn completion

A normal analysis reaches `GA_DONE` and is consumed in the same tick, so the phase the user leaves behind is `GA_IDLE` plus a preview. `GA_DONE` remains only when `do_generate` returns before `generate_audio` (the synthetic track poke in `SL_UNCONSUMED` / `SL_LEAVE_DONE`). Frozen C2-A then lets the next Generate build a preview from that result with no “Analyzing” toast. After the correction, leaving retires that phase first.
