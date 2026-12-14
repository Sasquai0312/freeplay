# Stock disk_read completion

`disk_read` at `0x600bbcd0` rejects a drive other than 2 with result 4 and branches to `0x600bbc08`. That body checks the drive again, loads the card object `0x20006d28`, and calls `0x600c04c4(card, buffer, sector, count)`. A zero result from that call becomes `disk_read` result 0. Any other result becomes 1. Arguments r1, r2, and r3 are preserved across the branch, so the destination, sector, and count are the values FatFs passed.

## What `0x600c04c4` does before it returns

The count-zero path takes the card lock at `card+0x2b8` through `0x600c0bf8` with timeout argument `-1`, then releases it and returns 0. A nonzero count loops over sectors.

The destination is used directly when it is 4-byte aligned and the card flag at `+0x25` is clear. Otherwise the transfer targets a 32-byte-aligned bounce buffer inside the card object (`(card+0x38)` aligned, plus `0x20`) and `memcpy` at `0x60150a40` copies 512 bytes into the caller buffer before the next sector. Sector size fields at `card+0x2b0` and the ops table `+0x64` must both be at least `0x200`, or the function returns `0x709` after unlocking. The command byte is `0x11` for one block and `0x12` for more than one.

Each chunk calls `0x600bfa30`, which calls `0x600c0f14`. That function:

1. Takes the host lock at `host+0x88` with timeout `-1`.
2. Starts the transfer at `0x600babb8`.
3. On a zero start result, clears an event at `host+0x6c` and waits at `0x600c0b94` with flag mask `0xf` and timeout argument `0x7d0`. A second wait uses mask `0xc` when the data descriptor is present and the first result does not already show the data bit.
4. The wait calls `0x600b6764`, which samples event bits under a short `cpsid i`, and if they are not set calls `0x600ad658` and returns `0x37df`. The outer wait repeats until the result is 0 or `0x37de`. Result 0 is success. A compare equal to `0x37de` becomes the timeout failure 1.
5. If host byte `+0x84` is 1, `0x600b74c8` invalidates the destination range through `DCIMVAC` at `0xE000ED5C`, 32 bytes at a time, with a `dsb sy` before the walk. The clean counterpart `0x600b74f4` runs before the transfer on that same flag.
6. Releases the host lock and returns.

`0x600bfa30` then requires `0x600bf98c(card, 0x258)` to return `0x734` before it treats the sector as finished. Failure becomes `0x709`. There is no return of success on the path that skips the event wait.

## Successful return

On every success path that was disassembled, `disk_read` returns only after the event wait has returned success, the optional cache invalidate has finished, and any bounce copy has finished. The function does not leave the caller buffer address stored in a register that outlives the epilogue. No success path returns while `0x600c0f14` is still waiting.

An asynchronous completion would be a success return that happens before that wait. None was found in this function. The wait itself can yield (`0x600ad658`), so the thread may block, but the caller of `disk_read` does not continue until the wait ends.

## What this does not establish

The emulator replaces `0x600bbcd0` and never enters `0x600c04c4`. A run with that replacement removed did not return from `fw_file_open` within 50,000,000 instructions (`call_fn`, PC at the limit `0x6010b8a4`). That is the stock path failing to finish without a modeled controller, not a measurement of hardware.

The ISR that sets the event bits was not located. A DMA beat that continued after that ISR is not ruled out by a register trace of the USDHC, and it is not modeled here. Cache maintenance is conditional on host `+0x84`. The timeout argument `0x7d0` was not converted to milliseconds. Alignment of 4 bytes is required for the direct path; the bounce path covers a destination that fails that test. No separate maximum sector count was found beyond the per-chunk cap loaded from the ops table at `+0x60`.

Static completion and physical completion are different claims. Only the static one is made here.
