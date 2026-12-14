# Resource recovery target

Firmware was not linked. Measured figures come from the emulator trace. Estimates are marked.

## Measured

| Object | Value |
|---|---|
| `FIL` request | 592 bytes (`0x250`) through `operator new` `0x600aab64` |
| Free | sized delete `0x601546d8` of 592, same pointer, on every close including failed open and the read-error close |
| Reads | 0 allocations and 0 frees during `fw_file_read` |
| Wrapper | caller-owned, `0x70` used by `colors.c`; the harness allocated 128 |
| Path used | `/Samples/probe.wav`, 18 bytes plus a NUL |
| Bytes before the `FIL` | `58 02 00 00 fc ff ff ff` on every successful open (`0x258` in the first word). This is not treated as a proven chunk size. |
| Stream buffer exercised | 1200-byte region, reads of 512, 1000, and 1024, reused after each return |
| Session | 1,256 bytes, not written |
| Extension / margin / reserve | 63,284 / 204 / 2,048, unchanged |

Eight 592-byte allocations and eight frees. The harness scratch blocks (64, 128, and 1232) were not freed and are not a firmware cost.

The idle main loop did not allocate a `FIL`. The 592-byte traffic was only open and close. That does not show the DTCM heap is safe under concurrency. The allocator blocker stays.

## What a later reader would need

| Item | Target |
|---|---|
| Heap | One 592-byte `FIL` for the life of one acquisition, freed on close. Not one per tick. |
| Wrapper | `0x70` bytes that stay valid across ticks. Not in the session today. A static object in the extension, or a session layout change that does not touch preview, recovery, or destination fields. |
| Path | A constant documented path. No path bytes in the session for that design. |
| Stream buffer | The existing `buf[GA_CHUNK * 2]` is 1,024 bytes, which covers 256 stereo frames. This run's 1,024-byte read fit that size. A 256-frame mono read is 512 bytes. |
| Parser state | A handful of words: data bytes remaining, channels, rate, and whether the header was accepted. The file position already lives in the `FIL` at `+0x38`. |
| Executable | The open/read/close calls, the header walk, the PCM16 reject, and the per-tick read loop. Not measured. The 204-byte margin is not assumed to hold it. |
| Code that could be retired later | The native pointer loads and the pointer `same_source` check in `genesis_audio_step`, if that path is removed. Small next to the reader, and not measured. |

## Recovery phase target

The capacity phase should recover enough executable room for that reader and nothing else: one documented path, the restricted PCM16 walk, and reads of at most 1,024 bytes into the existing buffer. It should not lower the 2,048-byte reserve, and it should not treat the 592-byte heap request as free executable space. The heap request is a runtime cost, not a `.text` cost.
