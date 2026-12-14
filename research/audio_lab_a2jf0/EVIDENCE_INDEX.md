# Evidence index

## This phase

| Item | Path or value |
|---|---|
| Host harness | `research/audio_lab_a2jf0/tools/a2jf0_stream.c` |
| Harness SHA-256 | `f60e90e70759bf00feaa89049982dff494436b9c88878ede3576b957d7840d3d` |
| Engine source | `research/audio_lab_a2c/src/al_rhythm_min.c` |
| Engine SHA-256 | `ef886719574c518fca13bf47a5aa0c4003f3a5449014d82c9d09bceaf0083116` |
| Log | `research/audio_lab_a2jf0/results/stream.txt` |
| Parent commit | `d36b18af648ccefa0f29075de1436fb11a9cb490` |
| Stock PPF | `/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf` |
| Stock PPF SHA-256 | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |

## Addresses used

| Site | Address | Role |
|---|---|---|
| `fw_file_close` | `0x600aa894` | close, free `0x250` |
| `fw_file_open` | `0x600aa8d0` | close, `operator new(0x250)`, `f_open` |
| `fw_file_read` | `0x600aa920` | `f_read`, return count or -1 |
| `fw_file_write` | `0x600aa95c` | `f_write` |
| `operator new` | `0x600aab64` | DTCM heap |
| sized delete | `0x601546d8` | frees the `FIL` |
| `f_open` | `0x600be558` | mode masked with `0x3f` |
| `f_read` | `0x600be90c` | 64-bit position at `FIL+0x10` |
| `f_write` | `0x600beab4` | |
| `f_close` | `0x600bef04` | |
| `disk_read` | `0x600bbcd0` | drive check, then `0x600bbc08` |
| `fw_f_opendir` | `0x600bf1f8` | |
| `fw_f_readdir` | `0x600bf318` | |
| `fw_f_closedir` | `0x600bf2ac` | |
| `fw_import_files` | `0x600ccea0` | not a streaming reader |
| placer | `0x600ca5fc` | writes the pool |
| RIFF walk | `0x600cb4bc`, `0x600cb454` | importer object, not reused |
| format check | `0x600cb21c` | wider than the envelope |
| payload setup | `0x600cb570` | closes the file after the header |
| CPU copy | `0x60150a52` | S0C import stores |

Strings: `open error: %s` `0x600303ec`, `read error: %s` `0x600303fc`, `write error: %s` `0x6003040c`, `close - failed` `0x600303dc`. Tags: `RIFF` `0x46464952`, `WAVE` `0x45564157`, `fmt ` `0x20746d66`, `data` `0x61746164`.

## Source references

- `cfw/src/colors.c` — `FILE_OBJ` `0x70`, `FA_READ` `0x01`, open/read/close.
- `cfw/src/delproj.c` — directory enumeration.
- `cfw/src/export.c` — WAV writer through the same wrapper. Not used as the reader.
- `cfw/vdev/hle.py` — emulator `disk_read` fills the buffer with `mem_write` before returning.
- `cfw/targets/playplus-1.3.0/symbols.ld` — wrapper and directory symbols.
- `research/audio_lab_a2i/src/genesis_integration/genesis_audio.c` — 256-frame tick.
- `research/audio_lab_a2js0c/` — pool cursor, project overwrite, host writes the CPU watch misses.

## Limitations

- Frozen image `74461dbe…` was not present. No substitute was hashed as if it were.
- `0x600bbc08` was not disassembled. Hardware DMA is NOT_TESTED.
- No seek wrapper was found. `0x600beb40` is inside `f_write` and is not a seek.
- The host run did not call native file services.
- Firmware was not linked, so the 204-byte judgment is an estimate.
