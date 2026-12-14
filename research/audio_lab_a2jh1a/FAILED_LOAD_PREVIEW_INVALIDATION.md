# Failed acquisition and the preview

Each case started from a valid snapshot and a valid preview (7 events, `prev.valid == 1`, state Preview). The next Generate was forced to reopen by a tempo change or because the previous failure had already left the snapshot unfinished. Bottom was then pressed. The destination stayed empty in every case. Apply's `applied` flag stayed 0.

| Case | Phase after the click | File activity | Preview valid | Event count | UI state | Destination |
|---|---|---|---|---|---|---|
| Missing record | `GA_CANCELLED` | open, no read, wrapper closes, 592 allocated and freed | 1 | 7 | Error | unchanged |
| Invalid magic | `GA_CANCELLED` | open, 2 reads, extension close, 592 freed | 1 | 7 | Error | unchanged |
| Invalid checksum | `GA_CANCELLED` | same completed read | 1 | 7 | Error | unchanged |
| Truncated record | `GA_CANCELLED` | one read, then close | 1 | 7 | Error | unchanged |
| Trailing byte | `GA_CANCELLED` | two reads, then close | 1 | 7 | Error | unchanged |
| Sensitivity mismatch | `GA_ERR_CHANGED` | completed read | 1 | 7 | Error | unchanged |
| `disk_read` forced to 4 before open completed | `GA_CANCELLED` | open failed, no record read, 592 freed | 1 | 7 | Error | unchanged |
| `disk_read` forced to 4 on the record read | `GA_CANCELLED` | open, one read, close, 592 freed | 1 | 7 | Error | unchanged |
| Second `f_close` forced to 9 | `GA_CANCELLED` | two reads, injected close, 592 freed | 1 | 7 | Error | unchanged |

The status glyph in the captured frame is `ERR`. The Apply caption is not shown. The Apply key is drawn disabled. Bottom does not call Apply from the error state, and the pattern bytes did not change.

The toast strings "No record" and "Record mismatch" are what the failure path passes to the toast helper. They were not still present in the text log after the 600 ms settle. The durable on-screen mark that was captured is `ERR`.

## Snapshot retirement is not preview retirement

The snapshot is retired before a failed publish. `GA_DONE` does not survive these cases. The velocity grid is empty.

The preview object is not cleared on that path. `generate_audio` sets the error state and returns without `invalidate()`. `prev.valid` stays 1 and `n_ev` stays 7. A zeroed snapshot therefore does not prove the old preview is gone.

That preview is not eligible for the Apply button while the state is Error. Bottom was pressed and wrote nothing. Back from the error state does call `invalidate()`: `prev.valid` becomes 0, `n_ev` becomes 0, and the state returns to configuration. A later Generate with the good record on the card opens the file again and builds a new preview.

This was not patched. Clearing the preview on the failure return is a small call to the existing `invalidate()`, and it was left for the owner. The 656-byte margin was not spent. The safety checks were not removed.

While the error state is up, an encoder turn is not swallowed. The handler returns to the stock UI for that event. That was observed when a later knob search printed menu captions (`Project`, `Play`, `Perform`) instead of moving Sensitivity. It did not write the destination in the measured cases. It is recorded, and it was not patched.
