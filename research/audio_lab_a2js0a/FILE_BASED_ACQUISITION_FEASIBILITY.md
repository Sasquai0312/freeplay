# File-based acquisition feasibility

This is a fallback architecture. It is not authorized work.

A2E recorded a file route and did not use it. The live path reads the pool pointers. A file path would read the WAV that was imported and would ignore the native pointer after the identity of that file was fixed.

| Topic | Assessment |
|---|---|
| File-to-sample identity | The pool entry has a name. The file under the sample path is a different object from the SDRAM span. A re-import can change the pointer without the research proving the file bytes changed |
| WAV support | The fixtures used so far are 16-bit PCM WAVs. Other encodings in the stock importer were not enumerated. Byte hits on "RIFF" and "WAVE" inside the image were Thumb encodings (`ldr` and `mov`), not a parser, and are not cited as one |
| Destructive edits | An edit that changes SDRAM and does not rewrite the file would make a file analysis disagree with what the voice plays. No such edit was isolated, so the disagreement is a risk, not a measured case |
| SD card access | The emulator already reads the card. The device path is the stock filesystem. This phase did not measure its cost or its locks |
| Filesystem concurrency | A project load or a delete can change the file while a stream is open. That is the same class of problem as the pointer, moved to the card |
| Streaming buffers | One chunk is 256 frames. The session already has a 1,024-byte stereo buffer. A file reader needs a handle and a position on top of that |
| Rhythm engine | The engine consumes `vel[64]`. It does not care whether the bytes came from SDRAM or a file, once the analysis result is the same shape |
| Footprint | The feature margin is 204 bytes. A WAV reader and a file state machine were not compiled. They are not assumed to fit. No measurement was taken, and no firmware was linked |
| Workflow | The user would be analyzing the file, not the buffer the voice is reading, whenever those differ |

Use this route only if the bump-cursor experiment shows a rewind or a writer. It does not need a firmware link to be rejected on footprint later. It needs a separate feasibility phase before any implementation.
