# A2F S4: minimum Audio Lab UI floor

**Result:** all ten required behaviors are built into the existing Lab+ screen. There is no new screen,
menu or view. Every behavior is demonstrated on the linked F6 candidate image through the stock main
loop and real button, pad and encoder input in R2 (`results/r2_audio_lab_vdev/`). The UI costs 616 B
(F3 → F4, merged-IR codegen). The UI plus the preview and Apply hand-off costs 728 B (F3 → F5).

## Workflow

Menu > Genesis, then Lab+ (Top) until "Audio". Shift+Turn selects a parameter and Turn edits it.

| # | Requirement | Implementation (reuse) | R2 demonstration |
|---|---|---|---|
| 1 | Select a source sample | New parameter "Sample" (`P_ASRC`, pool slots 1..255), shown as slot number plus pool name, or "Empty". Read through the G6D slicer accessor `cfw_sample_get` (Route A) | Turn selects the slot of `a2e_rhy_clean`; the label shows `6 a2e_rhy_clean` |
| 2 | Configure analysis parameters | Existing parameters: Phrase (`len`) sets the window in 16th steps at the project tempo; Dens, relabelled "Sens", sets sensitivity; Root, V.min/V.max and Gate shape the events | Reference comparison uses the live values |
| 3 | External MIDI destination | Existing Track parameter and Select pad (MIDI tracks only) | Track 8 (MIDI) |
| 4 | Bounded analysis | Click allocates once (if needed), validates source, rate, tempo and steps, and enters `ST_RUN`. Every `cfw_genesis_tick` then processes 4×256 frames | 88 200-frame window, 87 RUN ticks, then the preview |
| 5 | Progress | "Analyzing", the percent and "Back: cancel" are drawn in the config panel while running | Percentages rising 1, 2, 3 … drawn |
| 6 | Cancel | Back while running cancels (session `CANCELLED`, toast "Cancelled"). All other input is swallowed while running | Cancel at frame 8192 of 88 200. Click, Lab+, Bottom and turns are ignored while running |
| 7 | Read failure and invalidation | Empty or invalid slot: "No sample" (no analysis). Source changed between slices (channel pointers, channel count or frame count): "Sample changed". Engine error: "Analysis failed". No onsets: "No onsets" | Empty slot 11 gives "No sample"; frame count changed mid-run gives "Sample changed"; silent fixture gives "No onsets" |
| 8 | Preview without modifying the destination | Shared G6D preview (`SHARED_EVENT_INFRASTRUCTURE.md`) | Destination unchanged; no `cfw_edit_begin`, no native Apply |
| 9 | Explicit Apply confirmation | Shared G6D Apply: Bottom is the explicit Apply action, and an occupied destination needs a second explicit "Replace?" confirmation | Bottom then "Replace?", Back then "Replace cancelled", through an offline boundary at `genesis_midi_apply_ex` (see below) |
| 10 | Exit without modification | Back from preview returns to config. Back while running cancels; Back again leaves Genesis | Destination unchanged; re-entry keeps the lab, the sample and the same session object |

**Apply boundary.** Native Apply was never executed. In R2 the entry of `genesis_midi_apply_ex` is
replaced by a harness that returns `GEN_MIDI_ERR_OCCUPIED` before the writer's first instruction, and
records the track and events the shared Apply path handed over. They equal the preview. This exercises
the real confirmation UI without mutating anything. The non-confirmed path (Back) and the error
paths are therefore demonstrated. The confirmed Replace path is linked but not run.

## Footprint (merged-IR codegen; per-file numbers in `LINKED_OPTIMIZATION_RESULTS.md`)

| Increment | Bytes | Content |
|---|---|---|
| F3 → F4 (UI floor) | +616 | `generate_audio` start path, RUN branch in `cfw_genesis_tick`, cancel and swallow in `cfw_genesis_input`, progress render, `P_ASRC` tables, `value_str`, "Audio"/"Sample"/"Sens" strings, `project_bpm` |
| F4 → F5 (preview/Apply integration) | +112 | Step-to-event loop and `gen_buf_push` hand-off |
| RAM | +4 B heap | `struct genesis_ui` gains `u8 asrc` (in existing padding) and `void *audio` (3208 → 3212 B; nano-malloc chunk 3216 → 3220 B). CFW RAM and `.data`/`.bss`: 0 B |

No estimate or stub is used: F4 and F5 are linked builds of the real UI code, compiled with the
`GA_NO_PREVIEW` / `GA_NO_PRECHECK` switches removing only what the next configuration adds.
