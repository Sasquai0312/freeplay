# Next phase

## Decision

`A2JF0_STREAMING_ENGINE_SUPPORTED_NATIVE_IO_PARTIAL`

The rhythm engine accepts a sequential feed. Chunk size did not change onset frames, velocities, or the step map in the host run. The native file wrapper can supply that feed with `fw_file_open`, `fw_file_read`, and `fw_file_close`, and the importer must not be called to do it.

That is not a supported acquisition architecture. The wrapper allocates a `0x250` `FIL` on every open. A wrapped seek does not exist. Stock `disk_read` completion on hardware was not traced. The reader is likely to exceed the 204-byte margin, and that size was not measured because firmware was not linked.

## Next action

Targeted native filesystem mechanism validation.

The single mechanism is the stock `disk_read` body at `0x600bbc08`: whether `f_read` waits for the sector transfer before it returns, and whether that wait is a poll or a DMA completion. The experiment is a disassembly of that function and its completion flag, plus one emulator confirmation that a `0x250` `FIL` opened through `fw_file_open` still reads sequential chunks after a tick boundary. It is not another pass over the sample pool, and it is not an implementation.

## Why this action, and not the others

Owner review of an architecture would freeze F-C before the read-completion fact exists. The host engine does not need more isolated research. Capacity recovery is required before any implementation, and it should follow the completion result so the bytes recovered match a reader that is actually callable. Returning to native pointer acquisition does not answer the file question this phase was asked to bound. Stopping for missing evidence would drop a mechanism that is already located.

## Prerequisites before any implementation

- The `disk_read` completion result from the next action.
- A separate capacity-recovery phase. Do not assume the reader fits in 204 bytes.
- F-C only: one documented path, PCM16 mono or stereo, reject anything else.
- One open per acquisition, close after the in-flight read returns, discard partial results.
- Non-playback main-thread ticks. Do not hold the edit lock. Do not mask interrupts.
- Preserve destination-pattern staleness handling. This design does not repair it.

No token here authorizes implementation, a firmware link, a PPF, hardware, or P2.
