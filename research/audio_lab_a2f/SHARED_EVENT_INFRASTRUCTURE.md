# A2F S2: shared Genesis event infrastructure

**Result:** the Audio lab is an eighth Genesis lab, `LAB_AUDIO = 7`. Like every other lab, it produces
`gen_event`s into the shared `gen_buf`. After that point nothing is new code: validation, preview,
pagination, destination checks, fingerprinting, Replace confirmation and Apply are the G6D paths.
The only Audio-specific event code is the loop in `generate_audio`, which turns per-step onset
velocities into events. It costs 112 B (F4 → F5).

## What is reused (all in `cfw/src/genesis_ui.c` at G6D, unchanged)

| Infrastructure | Reused as | Notes |
|---|---|---|
| Event structure `gen_event` {tick, note, velocity, channel, duration} | One event per occupied step: `tick = step·GEN_TPS` (480), `note = Root`, `velocity = clamp(onset velocity, V.min, V.max)`, `duration = gate_ticks(Gate)` | No new event type |
| Event storage | `do_generate`'s stack `storage[MAX_EV]`, wrapped by `gen_buf`, then copied into `g->events` | No second buffer. Ownership as for every lab: `do_generate` owns the stack buffer, and `struct genesis_ui` owns the preview copy |
| Quantization | `step = (u32)(onset / step_frames + 0.5)`, with `step_frames = rate·15/bpm` (one 16th at the project tempo). Only the first onset in a step counts (monophonic) | Done in the session (`genesis_audio_step`), because the onset frame is only known there. The engine's onsets are unchanged |
| Destination configuration | Track parameter and Select pad; `refresh_track` (MIDI-only check, "Need MIDI track") runs before the analysis starts | — |
| Pattern-length handling | `Phrase` (`g->len`, 1..64) bounds the analysis window: `limit = min(frames, step_frames·len)`. `preflight_apply` re-checks against the destination length | — |
| Collision detection | `genesis_midi_preview_build(..., GEN_APPLY_EMPTY_ONLY, &g->prev)` + `capture_fp` fingerprint + `pattern_now` | Occupied destination → explicit Replace confirmation (R2) |
| Preview rendering and pagination | The G6D preview screen (title shows "Audio" via `lab_name`) | — |
| Native Apply validation | `preflight_apply` (track, length, pattern id, fingerprint, note and velocity ranges), then `genesis_midi_apply_ex` | Linked (F5) and driven up to the native writer's entry by R2 through an offline boundary; never executed |
| Error reporting | `say()` toasts and the `ST_ERR` state | New strings: "No memory", "No sample", "Analyzing", "Sample changed", "Analysis failed", "No onsets", "Cancelled" |

## Buffer ownership and lifetime

- **Analysis state.** The analysis state (engine state, interleave buffer, per-step velocities) is in
  the single heap session object (`struct genesis_audio`, 1256 B). It doesn't share a buffer with any
  other lab. No buffer is assumed free just because another lab isn't visible.
- **Hand-off.** The per-step velocities are read only inside `do_generate`, which runs synchronously in
  the main loop. After that the session is set to `GA_IDLE`, so a later Click always runs a fresh
  analysis; a stale result is never reused.
- **Preview isolation.** `g->events` and `g->prev` are written only by `do_generate`, exactly as for
  the other labs. The destination pattern is read (fingerprint, occupancy), never written. R2 checks
  all of the following:
  - destination steps and notes are unchanged after preview, after Back and after confirmation;
  - `cfw_edit_begin` is never entered;
  - `genesis_midi_apply_ex` is never executed natively.

## Not reused, and why

| Item | Reason |
|---|---|
| Seed and Scale parameters | Hidden for the Audio lab (`vis_lab`), because onsets come from the sample, not from a seeded generator. Notes take Root, as in a rhythm lab |
| Lab RNG / rhythm generators | Not applicable |
