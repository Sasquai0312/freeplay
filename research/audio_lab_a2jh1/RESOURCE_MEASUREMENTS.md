# Resource measurements

The prototype image is the one in `BASELINE_PROVENANCE.md`. Margin is `63488 - span`. The 1,256-byte H2 margin is a measurement-model result and is not reused as this image's margin.

| Quantity | Measured |
|---|---|
| Linked extension span | 62,832 bytes |
| Feature margin | 656 bytes |
| Protected reserve | 2,048 bytes, ceiling `0x601a0300` unchanged |
| Executable ceiling | Not increased |
| Persistent session | 84 bytes (`movs r0, #0x54` in `genesis_audio_get`, then `fw_malloc_r`) |
| `genesis_audio_load` stack subtraction | 260 bytes (`sub sp, #0x104`) plus 36 bytes of callee-saved registers |
| Stack contents | 112-byte wrapper and 80-byte record, both automatic |
| Native FIL request | 592 bytes, `operator new` at `0x600aab64`, observed on the successful loads |
| FIL chunk size | Not observed as a proven size. The A2J-F0A header word `0x258` is not reused |
| Extension BSS | None. The link would reject it |
| `tbb` / `tbh` | 0 |
| `do_generate` | 5,392 bytes (`0x1510`), same as the A2J-A image |
| `hash_dest` | 128 bytes |
| `generate_audio` | 340 bytes |
| `genesis_audio_load` | 468 bytes, file calls inlined |
| On-device rhythm engine | Absent. No `alr_init` or `alr_process` in the map |

## Heap during repeated loads

The session malloc happens once, in `genesis_audio_get`, before the file calls. The loads themselves do not allocate the session.

HJ1, the first successful load, saw two 592-byte `operator new` calls and two 592-byte frees in the same window. One is the prototype FIL. The other 592 happened while the live main loop was also running, and it was freed in that window. It is not identified as a second prototype buffer.

HJ15, the immediate second load, saw 592-byte requests three times and freed three 592-byte blocks. In that same window the live firmware also allocated 140, 204, 920, and 1,948 bytes that this call did not free. Those sizes are not the 84-byte session and not the 592-byte FIL. They are not classified as a prototype leak, and they are not evidence that long-uptime leakage is gone.

Later single loads in the same boot freed the 592-byte block they allocated, including the injected close failure.

## Stack and DMA

The 80-byte destination is a stack slot because the read is smaller than a sector and, on the emulator path, FatFs copies from the FIL window before `fw_file_read` returns. A small stack buffer is not assumed to be a physical DMA destination. The unresolved DMA and storage-completion dependencies are listed in `REMAINING_DEPLOYMENT_BLOCKERS.md`.

## What was not spent

The 656-byte margin is not assigned to a safety budget. The reserve was not used to absorb the prototype. The image is smaller than A2J-A by 452 bytes and smaller than the H2 model by 600 bytes, because this loader is the real call sequence rather than the H2 measurement frame, and the engine translation unit is not linked. Those comparisons are size facts. They do not close a deployment blocker.
