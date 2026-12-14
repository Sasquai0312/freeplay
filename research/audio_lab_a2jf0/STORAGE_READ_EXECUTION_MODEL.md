# Storage read execution model

## What was verified

`fw_file_read` calls `f_read` (`0x600be90c`) and returns the byte count `f_read` wrote through the caller's pointer. The wrapper does not return first and complete later. In that sense the verified service is synchronous.

The emulator replaces `disk_read` (`0x600bbcd0`) in `cfw/vdev/hle.py`. The hook writes the sector bytes with `mem_write` and returns 0. When that hook is installed, the destination buffer is full before `disk_read` returns, and a CPU write watch does not see the store. S0C measured that on the import path. It is emulator behavior.

The stock `disk_read` prologue rejects a drive other than 2 and branches to `0x600bbc08`. That body was not traced to a DMA completion or a CPU copy. Physical SDMMC behavior is unknown. Emulator CPU traces are not evidence that hardware reads are DMA-safe or that they finish before the call returns.

## Caller-visible contract, emulator and wrapper only

| Question | Established answer |
|---|---|
| Destination lifetime | The caller buffer must stay valid until `fw_file_read` returns. |
| Completion | The wrapper's return is the completion of `f_read`. |
| Alignment | Not established. Callers in `cfw/src` pass ordinary buffers. |
| Maximum transfer | Not established. The engine only needs a chunk of at most 1024 bytes (256 stereo frames). |
| Writes after return | Not observed on the wrapper. The emulator hook finishes before return. Hardware was not measured. |
| Cancellation | No cancel argument exists on `fw_file_read` or `f_read`. |
| Reuse after cancel | There is no cancel to wait for. The buffer may be reused after the call returns. Closing the handle does not cancel a call that has not returned. |

`disk_write` is the same emulator shape. This phase does not use it.

## What a later experiment would have to show

One bounded question remains: on the stock `disk_read` path, does `f_read` wait for the sector transfer before it returns, and is that wait a CPU poll or a DMA completion. That is a disassembly of `0x600bbc08` and its completion flag, not another pass over the sample pool. Until that exists, a file reader may rely on the wrapper's return in the emulator and must not claim the same completion on hardware.
