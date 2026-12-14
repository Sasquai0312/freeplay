# WAV import pipeline

The complete importer is `fw_import_files` at `0x600ccea0`. It selects a free pool slot and calls the placer at `0x600ca5fc`. The placer writes PCM into the native sample pool. This phase did not call it, and it is not a substitute for a streaming reader.

## What the placer calls

From A2J-S0C, the placer calls `0x600cb570` and then `0x600cb5ec` with the destination PCM address. This phase disassembled the first of those and the helpers it uses.

`0x600cb570` opens through a vtable, then:

1. `0x600cb4bc` reads 8 bytes and requires the tag `RIFF` (`0x46464952`). A short read or a different tag returns 0 and the opener closes the file.
2. It reads the next 4 bytes, then `0x600cb454` searches for `fmt ` (`0x20746d66`).
3. It reads 16 bytes of the format chunk into the parser object at `+0x14`.
4. It calls vtable `+0x18` with `chunk_size - 16` to skip any extra format bytes.
5. It searches for `data` (`0x61746164`).
6. `0x600cb21c` accepts the format, the opener stores the frame count and a channel count clamped to 2, then closes through vtable `+0x0c`.

The frame count is `data_bytes / (channels * (bits >> 3))`.

## Chunk walk

`0x600cb454` reads an 8-byte header. On a mismatch it takes the chunk size, adds 1 when the size is odd, and skips that many bytes through vtable `+0x18`. That is the RIFF pad. A read that does not return 8 bytes ends the walk.

## Format check at `0x600cb21c`

The native check is wider than an initial Audio Lab envelope should be.

- The format tag passes for 1 and also for 3, because the test clears bit 1 before comparing. Tag 3 is IEEE float. That must not be reused as an accept.
- The chunk tag must be `WAVE` (`0x45564157`).
- Bit depths 8, 16, 24, and 32 pass a mask. 12 does not.
- Channel count 1 or 2 passes. A larger count fails.

## Payload copy

S0C observed the payload copy, and it was not re-traced here. For `bb_long` the copy was 952 CPU byte stores at `0x60150a52` plus four host 512-byte writes straight into the sample buffer. The destination was the pool address the placer computed. Those writes are the part a streaming reader must not perform.

## Reuse decision

| Piece | Reusable without writing the pool? |
|---|---|
| `fw_file_open` / `fw_file_read` / `fw_file_close` | Yes. They are independent of the pool. |
| `0x600cb4bc` and `0x600cb454` | Not as callable services. They use the importer's file object and its vtable, including the unwrapped skip at `+0x18`. |
| `0x600cb21c` | Not as an accept function. It allows float and 8/24/32-bit audio. |
| `fw_import_files` and `0x600ca5fc` | No. They allocate a pool slot and write PCM into it. |
| `0x600cb5ec` | No. Its second argument is the destination address inside the pool. |

A streaming reader can reimplement the narrow header walk with sequential `fw_file_read` calls: read the RIFF header, skip unknown chunks by reading them into a small buffer, and then read the `data` payload. That does not need the vtable skip and does not call the importer.
