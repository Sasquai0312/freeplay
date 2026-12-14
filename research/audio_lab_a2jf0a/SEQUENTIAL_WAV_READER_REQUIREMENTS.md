# Sequential WAV reader requirements

No production parser was added. The native checker at `0x600cb21c` is not the accept function. It still allows format tag 3 and bit depths 8, 16, 24, and 32.

A reader can stay inside `fw_file_read`. The fixture open left the position at 0, and each read advanced `FIL+0x38` by the returned count. No seek wrapper was called, and none was required for a forward pass.

## Required sequence

1. Open the documented path with mode `0x01`. A 0 return is a failure. Do not read.
2. Read 12 bytes. Require `RIFF` and, after the following size dword, `WAVE`. A short read here is a reject.
3. Read 8-byte chunk headers. For `fmt ` (`0x20746d66`), read the first 16 bytes of the payload. Format tag must be 1, channels 1 or 2, bits 16. Rate must sit in the engine range already used on the host (8000 through 96000). Extra `fmt ` bytes are consumed by further reads, not interpreted.
4. Any other chunk is skipped by reading its size, plus one byte when the size is odd. The skip is a bounded read into the same scratch buffer, in pieces no larger than that buffer. The native vtable skip at `+0x18` is not called.
5. Stop at `data` (`0x61746164`). The data length must be divisible by `channels * 2` and the frame count must fit the bound from A2J-F0 (at most 10,000,000 frames). A data range past the bytes the file still returns is a reject.
6. Feed payload reads of at most 1024 bytes to `alr_process`. Mono is one int16 per frame. Stereo is interleaved. Little-endian is the byte order the fixture and the engine already use.

The 12-byte and 32-byte reads in this run are the header shape. They returned `RIFF` and the following header bytes. The 512-byte read that started at file offset 44 crossed offset 512 and matched the file, which is the sector-boundary case for this layout. A 1000-byte chunking of the same file, which is not a multiple of 512, ended with a 140-byte read and then a 0. That is the short final read.

## Reject

Truncation, a zero return before the declared data length, a read of -1, an odd data length, and any format other than the subset above are rejects. The engine must not see those bytes. The native importer is not used to decide.

Chunk order is restricted on purpose: chunks are visited in file order, `fmt ` must appear before `data`, and a missing `fmt ` or `data` is a reject. Files that put `data` first are unsupported rather than reinterpreted.
