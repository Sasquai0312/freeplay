# Regeneration and file access

Path: `/AudioLab/source.gar`. Each completed open allocated one 592-byte FIL and freed it before Generate returned. The extension caller for open was `0x6019a90a`. Two reads on a full record are the 80-byte body and the one-byte trailing check. One close at `0x600aa8de` is inside `fw_file_open`. The extension's own close is `0x6019a938`.

`cfw_sample_get` on this image is `0x6018dbc8`. Counts below are entries to that function. A count during a redraw of the Sample caption is not PCM acquisition. Generate of the reference record had zero sample-get calls.

## Same visit

| Action | Opens | Reads | Snapshot | Preview |
|---|---|---|---|---|
| First Generate, 64 / sens 55 / tempo 120 | 1 | 2 | `GA_DONE`, the seven reference velocities | 7 events, valid |
| Second Generate, same settings | 0 | 0 | unchanged | same ticks, notes, velocities, durations |
| Shift+Click Regen | 0 | 0 | unchanged | identical events |
| Root 67, then Generate | 0 | 0 | unchanged | note 67, same ticks and velocities |
| Clamp 100, gate 80, gate 25 | 0 | 0 | unchanged | velocity or duration changed, file stayed closed |
| Sample slot +1, then Generate | 0 | 0 | still `GA_DONE` at the old sens and tempo | preview rebuilt, file stayed closed |

Root, gate, and the velocity clamp do not retire the snapshot. The Sample knob clears the preview through the normal parameter path and does not retire the snapshot. The next Generate reused it.

A second successful Generate is not, by itself, the evidence. The open/read/close counters stayed at zero while the preview was rebuilt from the published grid.

Regeneration under an unchanged configuration is deterministic.

## When the file is opened again

Phrase length and sensitivity retire a finished snapshot as soon as the knob moves, before the next click. Tempo is not a knob. Writing the project tempo float leaves the snapshot in place until the next Generate; that click then retires it because the tenths no longer match, and it opens the file.

| Change | Snapshot before the next click | Result of the next click |
|---|---|---|
| Phrase 64 to 32, old 64-step record still on the card | retired by the knob (`GA_CANCELLED`), preview valid cleared | `GA_ERR_CHANGED`, no new preview |
| Matching 32-step record | none | `GA_DONE`, 7 events, one open |
| Sensitivity 55 to 15, old record | retired by the knob | `GA_ERR_CHANGED` |
| Matching sens-15 record at tempo 120 | none | `GA_DONE`, one open, same seven velocities |
| Tempo poked to 110 while a 120.0 snapshot was valid | still `GA_DONE` and the preview still valid until the click | matching 110.0 record published the 110 grid and opened once |
| Sample slot after that success | stays `GA_DONE` | Generate opens zero times |

A mismatched record did not publish a grid and did not leave `GA_DONE`. No automatic analysis was added.
