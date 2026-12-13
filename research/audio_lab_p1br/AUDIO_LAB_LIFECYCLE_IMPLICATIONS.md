# Audio Lab lifecycle implications

C2-A was not modified. `git diff cf73079b8c874903039c9542d7430ddce1dce9f3 -- research/audio_lab_c2a` is empty. No A2J code was written.

The notes below are from the frozen C2-A patch `research/audio_lab_a2i/src/genesis_integration/genesis_ui_audio_lab.patch` and `genesis_audio.c`, plus `cfw/src/slice.h` and `cfw/src/screen.c`. They were not run on a device.

## Confirmed shared mechanism

Genesis has one `genesis_ui` object for the boot, stored through `cfw_pages_genesis` in `cfw_ram.pages`. `view_close` destroys the type-9 widget and sets `wmode` to 0. The object remains. `cfw_genesis_tick` runs every frame. When the view is no longer Genesis it clears `lit` and `scr`.

The C2-A patch already uses that leave tick as the analysis-cancel boundary. If `g->st == ST_RUN` it calls `genesis_audio_cancel(g->audio)` and sets `st` back to `ST_CFG`, then clears `lit`. Back while `ST_RUN` also cancels, shows "Cancelled", and returns 1, so that Back stays on the screen instead of taking the stock leave.

The diagnostic flag was added later, on the independent image, and the leave tick did not clear it. The P1BR correction uses that same tick. Audio Lab's cancel was already there. The diagnostic arm was the field that missed it.

`genesis_audio_get` returns the existing session when its magic matches, and otherwise mallocs one session and stores the pointer on the `genesis_ui` object. The session therefore lives as long as the UI object lives. Enter's `!g->lit` path clears `prev.valid` and resets the visit to config. It does not clear `g->audio`.

`genesis_audio_cancel` changes the phase only when the phase is `GA_RUN`. A session already at `GA_DONE` is left at `GA_DONE`.

`generate_audio` treats `GA_DONE` as a finished analysis and turns it into preview events, then sets the phase to `GA_IDLE`. Any other phase starts a new analysis. `same_source` runs inside `genesis_audio_step` while the phase is `GA_RUN`. The `GA_DONE` consume path does not call it.

The tick calls `do_generate` in the same turn that `genesis_audio_step` returns `GA_DONE`. The leftover-`GA_DONE` window is the leave that happens after that return and before `do_generate` consumes it. Leave will cancel only a `GA_RUN` phase, so a `GA_DONE` session stays `GA_DONE` on the surviving object. The next generate can consume it without a new source check. That path is in the source. It was not executed on hardware in this phase.

## Hypothetical risks

These are not confirmed defects.

Warm reset. `slice.h` says `cfw_ram` survives warm resets and firmware updates, and that heap pointers kept there are valid within one boot. `cfw_ram_check` zeros `cfw_ram` when the layout word mismatches or `fw_millis` goes backwards, which drops `cfw_ram.pages` and with it the UI pointer. `screen.c` also says scratch RAM is not cleared on boot and a warm reset keeps the cached screen copy. This phase did not measure whether a warm reset rewinds `fw_millis`. If it does, the check drops the pointer. If it does not, the pointer can still name a heap object across the reset.

Long-uptime rollover. `now < cfw_ram.alive_ms` takes the same zero path, so a millis wrap drops the pages pointer and the next enter allocates a new zeroed UI object. An in-flight audio session would be abandoned with the old object, because the check zeros the pointer and does not call cancel. That is a leak of the old block if the heap itself survives the wrap. It is not a stale panel. It was not observed here.

Destination staleness. Source identity is checked during `GA_RUN` steps. A leftover `GA_DONE` consumed on a later visit is not re-checked by that function. Whether a sample can change in the gap before `do_generate` is not shown by this investigation.

Preview persistence. Enter clears `prev.valid` on each new visit, so the preview record is dropped when `lit` was 0. The audio session is a different object and is not dropped there. A preview that was already applied is a separate state (`prev.valid` and `applied` on the UI object). This phase did not trace those fields on a C2-A image.

## What was not found

No evidence in this pass says the C2-A cancel on `ST_RUN` fails to run. The diagnostic bug was a field that the leave tick did not clear. Audio Lab's in-flight cancel is already on that tick. The open question for A2J is the session that is no longer `GA_RUN` and the pointer lifetime across reboot detection.
