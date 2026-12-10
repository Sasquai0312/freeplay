# Route C acquisition report

## Verdict

Sequential open/read/close: **SUPPORTED** (symbols + CFW usage). Seek: **UNSUPPORTED** (no Play+ symbol). Overall Route C remains **PARTIAL** for Audio Lab (A0 constraint preserved).

## Verified APIs (`cfw/targets/playplus-1.3.0/symbols.ld`)

| Symbol | Address | Notes |
|---|---|---|
| `fw_file_open` | `0x600aa8d1` | File wrapper 0x70 B; mode e.g. `FA_READ` |
| `fw_file_read` | `0x600aa921` | bytes or -1 |
| `fw_file_write` | `0x600aa95d` | used by export |
| `fw_file_close` | `0x600aa895` | |

Used in `export.c`, `mod.c`, `colors.c`, `ccpreset.c`, `screen.c`.

## Seek

Repo search: **no** `f_lseek` / `fw_file_seek` in Play+ symbol set. Do not assume random access.

## WAV decoding

CFW does **not** decode WAV for the pool. Stock `fw_import_files` loads files. Route C Audio Lab would need a sequential RIFF parser (A1/`al_wav_fwd`).

## A2A host experiment

`al_wav_fwd`: forward-only RIFF walk via `fread` skips (no `fseek`). Analyzes A1 fixture A4 successfully. This is **host** evidence that a seek-free parser works — **not** native SD verification.

## Risks

Card latency; USB storage remount; path `/Samples/...` vs workspace copies; handle lifetime (`FILE_OBJ` 0x70 on stack in export); read errors; truncated files.

## Policy

Prefer Route A for loaded samples. Keep Route C as independent fallback research; do not abandon Route A because host WAV already exists.
