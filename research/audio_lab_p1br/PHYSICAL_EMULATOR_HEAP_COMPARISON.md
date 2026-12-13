# Physical and emulator heap comparison

Both hardware observations were identical. The emulator column is the frozen diagnostic image (`d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100`) at Shift+Top on the config screen, recorded in `results/frozen/lifecycle_repro.json`.

| Measurement | Emulator | Hardware |
|---|---:|---:|
| Free chunks | 17 | 13 |
| Aggregate free bytes | 57048 | 57036 |
| Largest free chunk | 54108 | 55272 |
| Required session chunk | 1264 | 1264 |
| Fit indicator | Y | Y |

Emulator line: `n17 f57048 L54108Y`.

Hardware line, both times: `n13 f57036 L55272Y`.

The required session chunk is `GHP_NEED` 1264, the nano-malloc chunk for a 1256-byte Audio Lab session (1256 aligned plus an 8-byte header). Both environments reported Y.

These measurements apply only to the independent diagnostic image under the restricted test conditions. They do not establish allocator concurrency safety, exact Audio Lab heap availability, a safe Audio Lab allocation, memory availability under large projects, audio playback coexistence, or P2 deployment readiness.

The corrected offline image, container `e514569d0f32e650200e50b7b23418b8ecba23f41221fdc0e3bf1be108422d65`, captured the same emulator line `n17 f57048 L54108Y` after the lifecycle change. That image was an offline test build. It was not the image on the device.
