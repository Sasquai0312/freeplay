# Genesis event mapping

## Layout

`al_gen_event` matches portable `gen_event` (`genesis.h`): tick, note, velocity, channel, pad, duration (12 bytes).

## Supported mapping features

| Feature | Behavior |
|---|---|
| Pattern lengths | 16 / 32 / 64 steps |
| Destination tempo | `dest_bpm` |
| Preserve timing | Elapsed source seconds → ticks at dest tempo |
| Fit timing | Linear scale into `steps * ticks_per_step` |
| Quantize | Snap onset to step grid (`tick % ticks_per_step == 0`) |
| Subdivision | `subdivision` steps per beat (default 1) |
| Truncation | Notes past pattern counted in `truncated` + `AL_WARN_PAST_BOUNDARY` |
| Collisions | Same step: later note replaces earlier; `collisions++` |
| Capacity | Excess notes → truncated |
| Pitch | Chromatic MIDI as detected — **no silent scale snap** |
| Chords | **Not applied** |

## Native Apply constraints (from A0 — unchanged)

- Destination: **external MIDI tracks only** (future firmware integration)
- Off-grid microtiming: **unsupported** on Apply (`GEN_MIDI_ERR_TIMING`)
- Channel field: may be set for host SMF; **not stored** by native adapter
- Duration: mapper clamps gate ≤ one `ticks_per_step` for native-compatible monophonic steps
- One sounding event per absolute step under collision policy

Default A1 map uses `quantize=1`. Unquantized ticks may be emitted for host inspection if `quantize=0`, but must not be described as native-ready.

## Host MIDI export

CLI `convert --mid` uses `gen_smf_write_path`. **Host audition / validation only** — not a verified Play+ export path.
