# Destination buffer completion

The destination was a 1200-byte region at `0x2004a828`, inside a 1232-byte heap block, with 16 `0xA5` bytes on each side. Before every read the region was filled with `0x5A`. The emulator `disk_read` hook writes the sector with `mem_write` and returns. FatFs then copies from its window when the read is not a direct sector fill. Both happen before `fw_file_read` returns.

## During the call

`disk_read` destinations in the trace were:

- `0x2004cf20`, which is `FIL+0x50` (`0x2004ced0+0x50`), the sector window inside the `FIL`.
- `0x200062c0`, a stable low-RAM window. Those calls used sector 32 and are filesystem metadata, not the WAV payload.
- `0x2004a828` and nearby, the caller buffer, when FatFs issued a direct sector read.

Every successful payload matched the fixture range at the moment `fw_file_read` returned. Guards stayed `0xA5`. IPSR was 0 on the wrapper entry and on every `disk_read`.

## After the return

The watch was armed when `fw_file_read` returned and stayed armed through the following 30 ms of native execution. The only writes into the buffer were two host stores used as a control: four bytes of `0x11 0x22 0x33 0x44`, then the original four bytes restored. The control was recorded both times on every read. No CPU store and no further host store hit the buffer during the native gap. The same address was then reused for the next read.

So, on this emulator, a successful return means the bytes that were requested are in the caller buffer and no deferred emulator write keeps the address. The buffer may be reused after that return.

## Stock path, not executed here

The static audit is the same shape: the event wait, the optional `DCIMVAC` invalidate, and the bounce `memcpy` all finish before `disk_read` returns 0. The emulator does not run that code. Cache effects and a DMA write after the completion interrupt are not modeled. The harness does not claim those are safe on a board. The practical rule for a later reader is unchanged: use the buffer only after `fw_file_read` has returned, and do not free or reuse it while that call is still inside `disk_read`.
