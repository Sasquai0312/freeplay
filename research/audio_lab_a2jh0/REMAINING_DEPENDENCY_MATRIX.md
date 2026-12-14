# A2J-H0 remaining dependency matrix

A cell says **retired** only when that architecture removes the dependency. **remains** means the architecture still has it. The hybrid columns assume the measurement design: analysis is external, and the device reads a small record with `fw_file_*`.

| Dependency | Native PCM | On-device WAV | Hybrid rhythm or events | External MIDI only |
|---|---|---|---|---|
| PCM pointer lifetime | remains | retired, if the file path replaces the pool view | retired | retired, because no Audio Lab acquisition runs |
| Live-bound source identity | remains | retired with the pointers | retired with `same_source` | retired |
| Cooperative PCM stepping and the rhythm engine | remains | remains | retired. H1 step is 14 bytes and the engine file is omitted. | retired |
| 1,024-byte streaming buffer | remains | reused | retired from the session | retired |
| 1,256-byte session | remains | grows to 1,368 | replaced by an 84-byte session | no new session |
| Storage read completion | not on this path | remains | remains for the record read | no new read |
| DMA buffer lifetime | remains while the pool view is live | remains for a native file buffer | retired with the PCM view. The record uses a stack buffer. | retired |
| SD card removal during the read | not on this path | remains | remains. A short file does not remove it. | no new read |
| Filesystem concurrency | not on this path | remains | remains | no new read |
| `FIL` allocation and cleanup | not on this path | remains, 592-byte heap request | remains if the guarded open is ever reached | no new open |
| Audio Lab session allocation concurrency | remains | remains | remains. The object is smaller and the allocator is the same. | no new session |
| Empty allocator locks | remains | remains | remains | remains for the rest of the firmware |
| Vectors 116, 128, and 129 | remains | remains | remains | remains |
| Early warm reset | remains | remains | remains | remains |
| Persistent pointer validity | remains | remains | remains. `genesis_ui` still holds the session pointer. | remains for other state |
| Millis rollover | remains in the redraw path | remains | remains | remains |
| Long-uptime leakage | remains | remains | remains | remains |
| Project destination invalidation | remains, and must | remains | remains. The record is not allowed to name the destination. | remains |
| Physical hardware readiness | remains | remains | remains | remains |

The hybrid retires the PCM lifetime, the pointer-identity check, the streaming buffer, and the on-device engine. It does not retire the allocator, the vectors, reset, the session pointer, the clock, leakage, destination invalidation, or hardware readiness. A file-backed record keeps the storage and `FIL` dependencies. An external-only workflow drops the Audio Lab acquisition dependencies and also drops the path into native Apply.
