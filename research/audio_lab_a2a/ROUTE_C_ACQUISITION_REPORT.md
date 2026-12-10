# Route C acquisition report

## Verdict

Sequential open/read/close: **SUPPORTED** (symbols + CFW usage). Seek: **UNSUPPORTED** (no Play+ symbol). Overall Route C remains **PARTIAL** for Audio Lab (A0 constraint preserved).

## Verified APIs (`cfw/targets/playplus-1.3.0/symbols.ld`)

| Symbol | Address | Notes |
|---|---|---|
| `fw_file_open` | `0x600aa8d1` | File wrapper **0x70** B; **nonzero (1) = ok** |
| `fw_file_read` | `0x600aa921` | bytes or -1 |
| `fw_file_write` | `0x600aa95d` | used by export |
| `fw_file_close` | `0x600aa895` | return ignored inconsistently across call sites |
| `fw_f_opendir` | `0x600bf1f9` | FatFs dir open |
| `fw_f_readdir` | `0x600bf319` | |
| `fw_f_closedir` | `0x600bf2ad` | |
| `fw_f_mkdir` | `0x600bf491` | FRESULT; 0 ok, 8 exists |

Modes used in CFW: `FA_READ = 0x01`, `FA_WRITE_NEW = 0x0a`. Handle: stack `u8[0x70]`, zeroed before open (`export.c`). `screen.c` notes wrapper `+0x68` → FatFs `FIL*` (0 = closed).

Used in `export.c`, `mod.c`, `colors.c`, `ccpreset.c`, `screen.c`.

## Seek

Repo search: **no** `f_lseek` / `fw_file_seek` in Play+ symbol set. Do not assume random access.

## WAV decoding

CFW does **not** decode WAV for the pool. Stock `fw_import_files` loads files. Route C Audio Lab would need a sequential RIFF parser (A1/`al_wav_fwd`).

**No CFW path streams WAV PCM from the card for analysis** — only small config blobs plus WAV **write** then stock import. Prefer Route A once a sample is loaded.

## A2A host experiment

`al_wav_fwd`: forward-only RIFF walk via `fread` skips (no `fseek`). Analyzes A1 fixture A4 successfully. This is **host** evidence that a seek-free parser works — **not** native SD verification. Host header `fseek` in A1 `al_wav.c` likewise does not prove device seek.

## USB / remount

Play+ stock USB storage exists in firmware notes, but **`CFW_USB` is not enabled** on Play+ 1.3.0 targets. Remount helpers documented for Play RT are absent from Play+ `symbols.ld`. Card-failure UX today: export toast `"Card write failed"`; many readers silently no-op on open fail.

## Risks

Card latency; path `/Samples/...` vs workspace copies; handle lifetime (`FILE_OBJ` 0x70); read errors; truncated files; future USB-storage gating if CFW_USB lands.

## Policy

Prefer Route A for loaded samples. Keep Route C as independent fallback research; do not abandon Route A because host WAV already exists.
