# Snapshot and preview retirement

The leave path is the one already in the A2J-H1D image. This phase did not change it.

Back from preview invalidates and stays inside Genesis. Back from configuration returns 0. The next `cfw_genesis_tick`, once `wmode` is no longer Genesis, calls `genesis_audio_retire`, clears `prev.valid` and `dest_fp_hash`, forces preview or confirmation back to configuration, and sets `lit` to 0. It does not clear `recovery`. The next enter sees `lit == 0` and calls `invalidate`, which clears the event count, `applied`, `confirm_replace`, and the hash again. Recovery stays set.

## Measured on the leave that preceded every load

| Field | After a valid preview | After Back from configuration |
|---|---|---|
| Project name | `Project` | `Project` |
| Snapshot phase | `DONE` | `CANCELLED` |
| Preview valid | 1 | 0 |
| Event count | 7 | 0 |
| Destination hash | `882377695` | 0 |
| Confirmation | 0 | 0 |
| Recovery | 0 | 0 |
| `lit` | 1 | 0 |
| Audio pointer | `0x20046648` | `0x20046648` |

After Gamma replaced the project, those preview fields were still clear. Re-entering Genesis did not restore the seven events or the old hash. Apply toasted `Generate first` and did not change the notes.

A fresh preview in Gamma used `s16.gar` and produced hash `1813530031`, phase `DONE`, seven events. That hash is not Project A's hash. Apply in Gamma then wrote notes and set `applied` to 1.

Pattern switching is a different event. Storing pattern id 1 left the preview valid. Apply refused it and cleared valid, the event count, and the hash, while the project name stayed `Project`. The id store is a controlled write. The refusal is the Apply button.
