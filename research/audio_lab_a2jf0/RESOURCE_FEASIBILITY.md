# Resource feasibility

Firmware was not linked. The byte counts below are estimates from the services that already exist, not a map file.

## Current image

| Item | Value | Source |
|---|---|---|
| Extension | 63,284 | A2J-A image, not rebuilt |
| Feature margin | 204 | same |
| Reserve | 2,048 | unchanged |
| Session | 1,256 | unchanged |
| Allocator chunk | 1,264 | unchanged |
| Existing chunk buffer | 1,024 bytes (`GA_CHUNK * 2` int16s) | `genesis_audio.h` |
| Host `alr_state` | 80 | this phase, host only |

## Per approach

| Cost | F-A | F-B | F-C |
|---|---|---|---|
| New executable | A path reconstruction plus a reader. Likely past 204. | A browser result that does not exist, plus a reader. | A reader and a header check. Likely past 204. |
| Code that could be retired | The pointer loads and `same_source` in `genesis_audio_step`, if the pool path is removed. Small compared with a reader. | Same | Same |
| Handle storage | `0x70` wrapper plus a `0x250` DTCM heap `FIL` | Same | Same |
| Path storage | Not available on the pool entry | A retained path, size unknown | A constant path, no session bytes |
| Stream buffer | The existing 1,024-byte buffer | Same | Same |
| Extra session fields | A file offset if the handle stays open. Do not reuse preview, recovery, or destination fields. | Same, plus the path | A file offset only |
| Heap | One `operator new(0x250)` per open, freed by close | Same | Same |
| Filesystem | `fw_file_open/read/close` | Those, plus an unverified browser | Those. Directory listing only if more than one file is shown |
| Runtime | One main-thread read per tick | Same | Same |

## Margin

A header walk, an envelope check, and an open/read/close loop are new Thumb in the extension. The stock importer cannot be called in their place. Two hundred and four bytes is the entire margin. This phase does not claim the reader fits, and it does not claim a measured size. A controlled recovery phase is required before an implementation is worth writing, because a reader that does not fit cannot be tested on the image.

The `0x250` heap allocation is a deployment cost even if the code fits. It is the DTCM heap, which is already on the blocker list for session allocation. Opening once per acquisition is one transaction. Opening once per tick is one transaction per tick.

Host `sizeof` values are not firmware costs.
