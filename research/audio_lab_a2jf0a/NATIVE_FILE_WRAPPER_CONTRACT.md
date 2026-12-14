# Native file wrapper contract

Conventions below were read from the stock image and then observed by calling those same entries. They match `cfw/src/colors.c`. They are not an assumption that the desktop FatFs headers apply unchanged.

| Call | Address | Arguments | Observed return |
|---|---|---|---|
| `fw_file_open` | `0x600aa8d0` | r0 wrapper, r1 path, r2 mode | 1 opened, 0 failed |
| `fw_file_read` | `0x600aa920` | r0 wrapper, r1 buffer, r2 count | byte count, 0 at EOF, or -1 |
| `fw_file_close` | `0x600aa894` | r0 wrapper | 1 if `f_close` returned 0, otherwise 0 |

Read-only mode used here is `FA_READ` `0x01`, the value `colors.c` passes. `f_open` at `0x600be558` masks the mode with `0x3f`.

## Handle and ownership

The wrapper is caller-owned and at least `0x70` bytes. Open stores the heap `FIL*` at wrapper `+0x68` and the path pointer at `+0x6c`. The path bytes must remain valid while the wrapper is open. The `FIL` is allocated with `operator new` (`0x600aab64`) for `0x250` (592) bytes. Close frees that object with sized delete `0x601546d8` and stores 0 at `+0x68`. The caller does not free the `FIL`.

Measured words on a live `FIL` after a successful open of the 4140-byte fixture: `+0x10` held 4140 and `+0x38` held the number of bytes already returned. The same pair was 844 and 0 for `/Samples/cc_new.wav`. Those are the file size and the read position in this image. An earlier note that placed the position at `+0x10` does not match this trace.

## Open

Open always calls close on the wrapper first. The wrapper must start zeroed, so that first close sees a null `FIL*`. `f_close(NULL)` at `0x600bef04` returns 9 immediately (`0x600bed3a`) and does not dereference. Close then returns 0. Open continues, allocates 592 bytes, and calls `f_open`.

`f_open` returns 9 when the `FIL*` is null (`0x600be560`). A nonzero `f_open` result calls close again, which frees a non-null `FIL`, and open returns 0. The missing-file run did that: one 592-byte alloc, two directory `disk_read` calls, one 592-byte free, return 0, wrapper `+0x68` clear. Allocation failure was not injected. The static path stores a null pointer and `f_open` returns 9, so close does not free.

The logging calls at `0x600aa68c` are `bx lr` in this image. The format strings exist. The call itself returns without printing.

## Read

`fw_file_read` passes the caller buffer and count to `f_read` at `0x600be90c` with an on-stack byte count. Result 0 returns that count, including a short count. Result nonzero logs through the stub and returns -1. The wrapper does not clamp the count. This phase requested 12, 32, 480, 512, 800, 1000, and 1024. No upper limit was found in the wrapper prologue.

EOF is a zero return after the position has reached the size, not -1. A request larger than the remaining bytes returns the remainder. The injected `disk_read` result 4 made `fw_file_read` return -1, left the position at 0, and did not free the `FIL`.

## Close

Close calls `f_close` even when `+0x68` is already 0. A null object returns 9 and the wrapper returns 0. A second close on a wrapper that had just been closed returned 0 and did not free again. FatFs result 0 is the only result that makes the wrapper return 1. Result 9 returns 0. That corrects the A2J-F0 note that treated result 9 as success.

Reads do not allocate. Every 592-byte allocation in the trace was an open, and every one was freed by the matching close, including the missing-file open and the read-error close.
