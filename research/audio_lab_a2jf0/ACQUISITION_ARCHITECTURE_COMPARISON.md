# Architecture comparison

This comparison does not approve a change. Native pointer acquisition stays unresolved, not impossible.

| | A. Native SDRAM pointers | B. File of a loaded sample | C. Explicit WAV selection | D. Restricted directory |
|---|---|---|---|---|
| Source lifetime | The pool pointer can stay while the bytes are replaced (S0C). | No path on the entry. The workspace copy is replaced by import and by project load. | A selected path, if one were returned. It is not. | A documented path the traced loader does not open. The file can still be replaced. |
| Content consistency | Requires a byte copy into a snapshot. A live pointer is not a snapshot. | Filename and slot are not identity. | Would be the selected file. | One pass, length fixed at open, any short read fails the pass. |
| Reverse engineering | Placement, cursor, and project overwrite are mapped. Middle relocation and in-acquisition load are not. | Would still need a path that the pool does not store. | Needs a browser result that was not found. | Uses `fw_file_open/read/close`, which are mapped. Seek is not required if the `FIL` stays open. |
| Filesystem safety | Does not use the filesystem during analysis. Project load still writes PCM. | Reads a file that other native actions rewrite. | Browser ownership during Genesis is untested. | Main-thread reads. No lock was found. Heap `FIL` of `0x250`. |
| Latency | PCM is already in SDRAM. | One card read per chunk, unmeasured on hardware. | Same, plus the browser. | Same as B. |
| Memory | The existing session buffer. The source is the pool. | Existing 1,024-byte buffer plus a heap `FIL`. | Same, plus a path. | Existing buffer plus one heap `FIL`. Constant path. |
| Executable | Already linked. Further native guards do not fit the open questions. | A reader plus path recovery. Likely past the 204-byte margin. | A reader plus browser glue that does not exist. | A reader and a header check. Likely past 204. |
| Workflow | Analyze the loaded sample. The bytes can change underneath. | Looks like the loaded sample and is not reliably that file. | Familiar, and blocked on the browser. | The user puts a WAV in a documented directory. |
| Snapshot | Compatible only as a copy. | A file read can fill the same snapshot. The association is the weak part. | Same, if a path existed. | Same snapshot. The source is the file, not the pool. |
| Reuse | Current `genesis_audio_step` and `alr_process`. | `alr_process` and the file wrapper. Not the importer. | Same, plus an unverified browser. | `alr_process` and the file wrapper. |
| Physical validation | Still required for DMA and the audio IRQ. | Card latency, removal, and replacement. | Those, plus the browser. | Card latency and removal. |

## Recommendation

D is the only file design whose source can be named with the evidence in hand. It avoids the pool pointer, it does not write sample storage, and the host run shows the rhythm engine accepts a sequential feed.

It is not a deployment path yet. The reader is estimated, not measured, to exceed 204 bytes. `fw_file_open` allocates on the DTCM heap. Hardware completion of `disk_read` is unknown. Those are prerequisites, not reasons to go back to the pool.

A remains the loaded-sample workflow, with the lifetime gap S0C recorded. B transfers that gap into a path the entry does not have. C transfers it into a browser result that was not found.
