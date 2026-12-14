# Musical equivalence

Comparison is the host S1 engine against the grid the emulator stored, for the same fixture and the same analysis configuration. The device does not run the engine. `alr_init` and `alr_process` are not in the prototype link map.

## Grid

Clean fixture, 64 steps, sensitivity 55, tempo 120.0.

Host exporter and emulator session, same occupied steps:

`2:127 4:126 6:126 8:126 10:126 12:126 14:126`

Multi fixture, same configuration, host only (not loaded in the emulator):

`2:127 6:114 10:102 13:127`

No grid difference on the record that was loaded.

## Events

`genesis_audio_event_word` was executed on the published clean snapshot. Gate 360 and 240 are inside the helper's 1..960 check, so both calls returned events. The helper does not return the duration. The linked `generate_audio` assigns `e.duration = gate_ticks(g)`, which is `(480 * gate + 50) / 100` with a minimum of 1, and assigns `e.tick = step * 480`. Those two stores were not read back from a preview buffer. `gen_buf_push` and the preview builder were not called.

| Event index | Step | Root 60, clamp 1..127 | Root 67, clamp 100..100 |
|---:|---:|---|---|
| 0 | 2 | note 60, velocity 127 | note 67, velocity 100 |
| 1 | 4 | note 60, velocity 126 | note 67, velocity 100 |
| 2 | 6 | note 60, velocity 126 | note 67, velocity 100 |
| 3 | 8 | note 60, velocity 126 | note 67, velocity 100 |
| 4 | 10 | note 60, velocity 126 | note 67, velocity 100 |
| 5 | 12 | note 60, velocity 126 | note 67, velocity 100 |
| 6 | 14 | note 60, velocity 126 | note 67, velocity 100 |
| 7 |  | no event | no event |

Step placement matches the grid. Root replaces the engine MIDI note. The previous Audio Lab preview also used the local root and discarded the engine note (36). That difference from the raw engine is the existing preview rule, and this prototype keeps it. Clamp 100 replaces 126 and 127. Clamp 1..127 leaves 126 and 127 unchanged.

## What is not a preserved behavior

Sensitivity 15 and 95 did not change this clean fixture's grid. The loader still rejects a record whose stored percent differs from the request. A same grid is not permission to reuse the record under another analysis configuration.

Tempo 90.0 changed the host grid. That configuration was not the one loaded for the event helper.

Regeneration of the grid does not rerun analysis. A second load of the same file produced the same bytes. Root, gate, and clamp are applied at event time. Seed and scale are not inputs to this lab's grid. No claim is made that changing them regenerates audio.

The full preview object, including ticks and durations in a `gen_buf`, was not observed.
