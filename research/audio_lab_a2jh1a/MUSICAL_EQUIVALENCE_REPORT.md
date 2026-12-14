# Musical equivalence

The numbers below were read from the preview event buffer after a Generate click, and from the native step getters after an Apply click. Internal step indexes are zero-based (`tick / 480`). The on-screen track caption is one greater than the internal track: track 8 is shown as `trk 9`. Displayed step numbers were not treated as the internal indexes.

Reference record, sensitivity 55, tempo 120.0, 64 steps. Nonzero velocities:

`2:127, 4:126, 6:126, 8:126, 10:126, 12:126, 14:126`

Source audio SHA-256 `92d4097485b86b9af948a06f75d7984a5b59a143ba1ea385b8c68208262cc17b` (`a2e_rhy_clean.wav`). Record SHA-256 `6c69fcdf0e750c5f7ca6a7c6beeedc8096a2017163d46ff680d81e92b1e3d158`.

Gate duration in the preview is `(480 * gate + 50) / 100`, minimum 1. Native duration written by Apply is `min(3840, (preview_duration * 60 + 240) / 480)`.

## Preview readback

| Case | Root | Gate | Clamp | Tick of step 2 | Note | Velocity | Preview duration | File opened |
|---|---|---|---|---|---|---|---|---|
| First Generate | 60 | 50 | 127 | 960 | 60 | 127, then 126 | 240 | yes, once |
| Generate again | 60 | 50 | 127 | 960 | 60 | 127, then 126 | 240 | no |
| Shift+Click Regen | 60 | 50 | 127 | 960 | 60 | 127, then 126 | 240 | no |
| Root 67 | 67 | 50 | 127 | 960 | 67 | 127, then 126 | 240 | no |
| Velocity clamp 100 | 67 | 50 | 100 | 960 | 67 | 100 on every hit | 240 | no |
| Gate 80 | 67 | 80 | 100 | 960 | 67 | 100 | 384 | no |
| Gate 25 | 67 | 25 | 100 | 960 | 67 | 100 | 120 | no |
| Gate 100, 16-step phrase | 60 | 100 | 127 | 960 | 60 | 127, then 126 | 480 | yes |
| Tempo 110 matching record | 60 | 50 | 127 | 960 | 60 | 127, then 126 | 240 | yes |

Tempo 110 replaced the grid. The preview steps were `2, 4, 6, 7, 9, 11, 13`. Ticks were `960, 1920, 2880, 3360, 4320, 5280, 6240`. That is the exported 110.0 grid, not the 120.0 grid.

Every examined event used channel 0. Events were stored in increasing tick order. Every internal step was inside the requested phrase (16, 32, or 64). The 16-step and 32-step exports of this recording happen to occupy the same seven steps; the records still differ in the step count and the checksum, and a 64-step record was rejected when the phrase was 32.

The algorithm is deterministic. Shift+Click still calls the seed update and then Generate. The preview did not change, and the file was not opened. No random variation was required.

## Native readback after Apply

| Destination | Gate | Preview duration | Native duration | Note | Velocity | Chord |
|---|---|---|---|---|---|---|
| Empty 64-step | 50 | 240 | 30 | 60 | 127, then 126 | 0 |
| Empty 32-step | 50 | 240 | 30 | 60 | 127, then 126 | 0 |
| Empty 16-step | 100 | 480 | 60 | 60 | 127, then 126 | 0 |
| Occupied step 2, after Replace | 50 | 240 | 30 | 60 | 127, then 126 | 0 |

Before Replace, step 2 held note 40, velocity 20, duration 10. The first Apply click entered confirmation and left that step unchanged. The second click wrote the preview.

Generate itself did not change an empty destination, and it did not change the prefilled step. Apply is the write.

These reads are emulator pattern memory. They are not a measurement of a physical MIDI port.
