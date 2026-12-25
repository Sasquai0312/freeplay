# GNI-0 architectural comparison

## Two baselines

Genesis 0.2 was built on this fork's FreePlay line, whose published research images identify as `1.3.0-FreePlay0.2h` on top of the 0.1-era cave and a 64 KiB extension window. The G6D production image used 61,276 of 65,536 extension bytes, with 4,260 free and a 2,048-byte reserve.

FreePlay 1.0.2 is a different firmware architecture on the same Play+ 1.3.0 stock image. This fork's `origin/main` is still `FreePlay 0.1 beta` and does not contain `fill.c`, `rnd.c`, or `scale.c`.

## Changes from 0.1 beta to 1.0.2 that affect Genesis

From upstream `CHANGELOG.md` and the 1.0.2 sources:

| Area | 1.0.2 | Relevance to Genesis |
|---|---|---|
| Code placement | Cave `0x6018ca40`..`0x60190a40` (16 KiB) plus an appended extension. `CFW_EXT_BASE` `0x60190b00`, `CFW_EXT_MAX` 256 KiB. | The 64 KiB Genesis extension ceiling is not the 1.0.2 ceiling. A port is a rebase, not a patch onto 0.2h. |
| Scratch RAM | `cfw_ram` remains a 256-byte window and is described as full. Larger state is heap or pool-arena allocated. | Genesis UI state (3,208 bytes on 0.2h) cannot live in `cfw_ram`. |
| Sample pool | Top 64 KiB reserved as `CFW_POOL_ARENA`. Play+ also reserves `CFW_STREAM_RESERVE` 0x130000 for streaming. | Audio Lab pool reads must account for a lowered pool capacity. |
| Fill | Four scale fills after stock Random+. | Native home for generative pattern writes. |
| Randomize | Nine types after stock's last type. Live preview, then apply. | Native home for mutation-style edits of existing trigs. |
| Scale | Per-track scale and root in `mod_save.tsc` / `trt`. 39 stock scale types. | Replaces a Genesis-only scale as the playback authority when Scale Filter is on. |
| Chords | Stock chord ids and `fw_chord_in_scale` remain. Fill Harmonize writes stock chord ids. | Chord Progression should write native chord ids, as G6B already did. |
| Arp | Real-time MIDI/synth arp and echo on the Repeat-page Shift layer. | Not the same function as Genesis offline arp, which writes steps. |
| Slicer | Redesigned Slice engine, cuts in `mod_save`, PLACE writes steps. | Overlaps any later sample-to-pattern research. |
| USB audio | Meters, computer input, recording to a sample. | Overlaps Audio Lab acquisition. |
| Streaming | Long samples keep a head in the pool and stream the rest. | Changes the PCM window Audio Lab previously assumed was fully resident. |
| Controls | Shift latches extra values. Settings → Controls can restore Stock behaviour for reworked pages. | Genesis pages must follow this control rule. |
| Boards | Play+ and both original Play processors. | Genesis 0.2 targeted Play+. A 1.0.2 port inherits three images unless scope is Play+ only. |

## Extension model

FreePlay adds code by hooks, a cave, and an appended extension. `cfw_ext_ok()` checks a header and checksum. If the appended records are missing, stock behaviour remains.

Fill and Randomize already use that model:

- Fill keeps stock types. Extra types live beside the stock Fill screen and replace only the generator call on the second Fill press.
- Randomize keeps the stock type table. Extra types pin the stock index at its last value and store the FreePlay type in `cfw_ram.rnd_x`.

That is the pattern Genesis should follow: add generators on the existing screens, and leave stock Fill and Randomize in place.

## Genesis shape today

The portable library (`genesis/`) emits MIDI-like events into a caller buffer. The 0.2h firmware UI is a separate lab: Melody, Euclid, Arp, Turing, Markov, Mutate, Chords. It owns its own page, preview, seed, and scale parameters, and it writes the pattern through a Genesis apply path.

The design principle for 0.3 is to extend Fill, Randomize, and the native arp, rather than keep a second instrument UI. The portable generators can still be the musical engines. The lab shell, the independent scale editor, and the 64 KiB packaging are the parts that should not be carried forward unchanged.

## Compatibility judgement

A native integration is architecturally open. It is not a drop-in. The missing pieces are parameter surface, preview semantics, stateful generators, and a measured link on the 1.0.2 image. Those are developed in the later GNI-0 reports.
