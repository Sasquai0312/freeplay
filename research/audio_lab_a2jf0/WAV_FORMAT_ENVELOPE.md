# Initial WAV envelope

Unsupported files are rejected. They are not reinterpreted as 16-bit PCM.

The native checker at `0x600cb21c` accepts format tags 1 and 3 and bit depths 8, 16, 24, and 32. That checker is not the Audio Lab envelope.

## Accepted

| Field | Requirement |
|---|---|
| Container | `RIFF` then `WAVE` |
| Format tag | 1 (PCM) only |
| Channels | 1 or 2 |
| Bits | 16, little-endian, signed |
| Rate | 8000 through 96000, matching the engine's lower bound |
| Data | `data` chunk length divisible by `channels * 2` |
| Frames | `data_bytes / block` at most 10,000,000 |
| File | `data` offset and length lie inside the bytes actually available |

Unknown chunks before `data` may be skipped by reading them, including the extra byte when a chunk size is odd. The `fmt ` chunk may be longer than 16 bytes. Extra bytes are skipped, not interpreted.

## Rejected

- Format tag 3 (float) and any tag other than 1.
- 8-bit, 24-bit, 32-bit, and any other depth.
- More than two channels, or zero.
- A data length that is not a whole number of frames.
- A data range that extends past the file.
- A truncated read while the header is still being parsed.
- A file whose frame count does not fit the 32-bit division above.

The host harness checked this envelope separately from the engine. Accepts: plain PCM16, and stereo PCM16 whose `data` chunk is not at offset 44. Rejects: float, 24-bit, 8-bit, a data range past the file, an odd data length, and six channels. See `results/stream.txt`.

Broader format support is outside this phase. The engine itself will process any interleaved `int16` buffer it is given, so the rejection has to happen before the first `alr_process` call.
