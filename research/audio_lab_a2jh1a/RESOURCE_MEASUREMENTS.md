# Resource measurements

The prototype was not edited. These figures are the relink of A2J-H1, confirmed against that phase's recorded hashes.

| Item | Value |
|---|---|
| Extension span | 62,832 bytes |
| Executable ceiling | 63,488 bytes |
| Feature margin | 656 bytes |
| Protected reserve | 2,048 bytes, not reduced |
| Persistent session | 84 bytes |
| `do_generate` | 5,392 bytes (`0x1510`) at `0x6019adec` |
| `generate_audio` | 340 bytes (`0x154`) at `0x6019c364` |
| `genesis_audio_load` | 468 bytes (`0x1d4`) at `0x6019a8a8` |
| `hash_dest` | 128 bytes (`0x80`) at `0x6019c91c` |
| `genesis_audio_get` | `0x6019a7b4` |
| Native FIL request | 592 bytes through `operator new` at `0x600aab64` |
| File wrapper | 112 bytes |
| Record | 80 bytes |
| Stack | unchanged from A2J-H1: `genesis_audio_load` subtracts 260 bytes (`sub sp, #0x104`) plus 36 bytes of callee-saved registers. The object hash matches, so the frame was not re-derived from a new disassembly |
| Cave | `0x60190b00` through `0x601a0070` |
| Merged TBB/TBH | 0 |
| Native rhythm engine | absent (`alr_init` / `alr_process` not in the map) |
| PCM streaming buffer | absent |

## File traffic on the UI path

A completed acquisition, including a failed one that returned to the UI, allocated one 592-byte FIL and freed it. The session allocation of 84 bytes happens on the first Generate and is reused. A second Generate in the same visit, with the snapshot still valid, did not allocate a FIL and did not open the file.

The in-flight `operator new` failure did not free a 592-byte object because `fw_malloc_r` was forced to return before an object existed, and the open did not return. That is the blocker in `ALLOCATION_FAILURE_RESULTS.md`, not a second retained buffer.

## Verifier

`check_code_errors 0`. `verify.py` hash unchanged. The ceiling was not raised. The reserve was not reduced.
