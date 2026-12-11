# A2G §15: native Apply validation boundary and plan

**Status: NOT_TESTED.** Native Apply of Audio Lab results was not executed in A2G, and no native
pattern was written. This document draws the boundary of what is established and plans a separate,
offline validation for later owner authorization.

## 1. What is established, and by what

| Layer | Established | Evidence |
|---|---|---|
| UI confirmation | Bottom on a preview opens "Replace? Apply again"; Back cancels with "Replace cancelled"; the preview returns unchanged. Input is swallowed while an analysis runs | R2 on F6g (emulator) |
| Genesis event mapping | Audio Lab per-step onsets become `gen_event` {tick = step·480, root note, velocity clamped to Vel min/max, duration from Gate}. They equal the S1 engine reference for every fixture | R2 (emulator), session ARM tests |
| Hand-over to the shared Apply path | The shared Apply path calls `genesis_midi_apply_ex(ctx, track, step0, ev, n, ...)` with exactly the preview events and the current track. Observed at the entry by an offline boundary that returns `GEN_MIDI_ERR_OCCUPIED` before any instruction of the native writer runs | R2 (emulator) |
| Native Apply infrastructure (G5/G6 lineage) | Validated for the existing seven labs by the Genesis suites: G5C-2 84/84; G6D scale/seed 44/44 | emulator, earlier phases |
| **Audio Lab events through the native writer** | **Not established** | — |

The A2F and A2G walkthroughs stop at the `genesis_midi_apply_ex` entry. Nothing below that point was
run with Audio Lab output.

## 2. Plan: offline Apply validation (emulator only, separate phase, owner authorization required)

**Environment**
- The virtual Play+ (stock v1.3.0 + candidate). Synthetic fixtures on a virtual SD card. An isolated
  scratch project created by the harness; never an owner project.
- Native pattern state is read back through `genesis_midi_read_step` and the stock pattern structures.
- Undo is checked through the native undo stack.

**Matrix**

| Area | Cases |
|---|---|
| Destinations | External MIDI tracks: each supported MIDI channel, including the channel-range errors (`GEN_MIDI_ERR_CHANNEL`). Sample tracks are refused (`GEN_MIDI_ERR_UNSUPPORTED` or `BAD_TRACK`) |
| Pattern lengths | 16, 32 and 64 steps; Phrase shorter than, equal to, and longer than the pattern (`BAD_STEP`) |
| Collisions | Empty destination (`EMPTY_ONLY`); occupied destination, which must give `OCCUPIED` and then "Replace?"; confirmed replace (`REPLACE_REGION`); protected steps (`pstep`) are kept |
| Capacity | 0, 1 and the maximum event count (64); event-store full (`CAPACITY`) |
| Edit policies | Native edit lock busy (`BUSY`); monophonic replace (`MONO`); chord ids forced to None (`chords == NULL`) |
| Scale and chord modes | Native scale on and off; chord mode on the destination track. The root note is written as is; no silent re-quantization |
| Readback | Every written step (note, velocity, duration) equals the preview event; untouched steps are byte-identical |
| Preview isolation | Generating or cancelling a preview writes nothing (already PASS); Apply writes only after confirmation |
| Cancellation and failure | `fail_at` diagnostic stages 1..10. Snapshot and restore return the pattern to its exact prior bytes (`RESTORE`) |
| Empty or invalid results | "No onsets" offers no Apply; `ERR_*` states offer no Apply |
| Undo | One native undo step restores the prior pattern |

**Acceptance.** Every case passes with a byte-exact pattern comparison, and no owner data is touched.

## 3. Out of scope until authorized

- Native Apply on hardware.
- Apply into owner projects.
- Any change to the Genesis Apply infrastructure itself.
