# Native filesystem services

The services below are the FatFs wrappers the shipping custom firmware already calls. They are not a second filesystem and they were not invoked experimentally in this phase. Calling conventions come from the stock disassembly plus the callers in `cfw/src`.

No `fw_file_seek` symbol exists. A seek was not established as a wrapped service. Sequential `fw_file_read` is the verified read.

## File wrapper

`colors.c` sizes the wrapper as `FILE_OBJ` `0x70`. `fw_file_open` stores a heap `FIL*` at wrapper `+0x68` and the path pointer at wrapper `+0x6c`.

| Service | Address | Arguments | Return |
|---|---|---|---|
| `fw_file_open` | `0x600aa8d0` | r0 wrapper, r1 path, r2 mode | 1 opened, 0 failed |
| `fw_file_close` | `0x600aa894` | r0 wrapper | 1 if FatFs result is 0 or 9, else 0 |
| `fw_file_read` | `0x600aa920` | r0 wrapper, r1 buffer, r2 count | bytes read, or -1 |
| `fw_file_write` | `0x600aa95c` | r0 wrapper, r1 buffer, r2 count | bytes written, or -1 |

Mode values already used by callers: `FA_READ` `0x01` (`colors.c`, `mod.c`, `screen.c`) and `FA_WRITE_NEW` `0x0a` (`colors.c`, `export.c`). `f_open` at `0x600be558` masks the mode with `0x3f`. Other mode bits were not exercised.

### Open

`0x600aa8d0` closes any previous object on the wrapper, then calls `operator new` (`0x600aab64`) for `0x250` (592) bytes. That is the DTCM heap, not the SDRAM bump. It then calls `f_open` at `0x600be558`. A nonzero FatFs result logs `open error: %s` (`0x600303ec`), closes, and returns 0. The path pointer is retained, so the path bytes must stay valid while the wrapper is open.

### Close

`0x600aa894` loads the `FIL*` from `+0x68` and calls `f_close` at `0x600bef04`. If the pointer is nonzero it sized-deletes `0x250` bytes through `0x601546d8`. FatFs result 0 and result 9 (`FR_INVALID_OBJECT`) both return 1. Any other result logs `close - failed` (`0x600303dc`) and returns 0. Close frees the heap object. It was not shown to cancel a transfer that had not yet returned.

### Read and write

`fw_file_read` calls `f_read` at `0x600be90c` with an on-stack byte count. Result 0 returns that count, which can be short at end of file. Any other result logs `read error: %s` (`0x600303fc`) and returns -1. Write is the same shape around `f_write` at `0x600beab4`, with `write error: %s` at `0x6003040c`.

`f_read` zeros the count, calls `0x600bbf4c`, and checks the flag byte at `FIL+0x31` and the read-mode bit at `FIL+0x30`. It treats the file position at `FIL+0x10` as a 64-bit value. The function was not followed down to `disk_read`. The wrapper returns only after `f_read` returns, so the verified contract is synchronous from the caller's point of view. See `STORAGE_READ_EXECUTION_MODEL.md` for the emulator versus hardware distinction.

The caller owns the destination buffer. The wrapper does not allocate it.

## Directory services

Used by `cfw/src/delproj.c`, which deletes folders under `/Projects` and does not touch `/workspace`.

| Service | Address | Notes |
|---|---|---|
| `fw_f_opendir` | `0x600bf1f8` | FatFs `FRESULT` |
| `fw_f_readdir` | `0x600bf318` | `FILINFO` with LFN, `fname` at `+0x1a`, object size comment `0x120` |
| `fw_f_closedir` | `0x600bf2ac` | |
| `fw_f_mkdir` | `0x600bf490` | 0 created, 8 already exists |
| `fw_rmtree` | `0x600aa6cc` | recursive remove |

`delproj.c` comments the directory object as `0x60` while the firmware allocates `0x50`. This phase did not resolve that comment. A new caller should not invent a third size.

## What was not established

- A wrapped seek, tell, or size function. The importer's own object uses a vtable slot at `+0x18` to skip bytes. That slot is not `fw_file_read` and was not adopted as a callable service.
- Re-entrancy. No filesystem lock was identified. Callers in `cfw/src` run on the main thread.
- Removal of the card. The emulator `disk_status` reports the card present whenever the drive number is 2.

## Execution context

Open, read, and close in the shipping callers run on the main thread as part of a menu or import action. They were not observed from the audio callback. A file call from an interrupt is not supported by this map.
