# Audio source interface

## Contract

`al_source` exposes:

1. `info` — sample rate, channels, bits, frame_count (0 if unknown)
2. `read` — sequential interleaved int16 frames; `*nframes==0` at EOS
3. `cancelled` — optional cooperative cancel

The DSP engine **never requires seek/random access** on PCM.

## Host WAV reader

`al_wav_open` parses RIFF/WAVE:

- Accepts PCM format 1, 16-bit, mono/stereo, 8–96 kHz
- Walks chunks; skips unknown chunks (host may `fseek` during **header** parse only)
- Reads `data` payload sequentially via `fread`
- Rejects float/ADPCM/extensible and other unsupported formats with `AL_ERR_UNSUPPORTED` / `AL_ERR_FORMAT`
- Truncated/malformed inputs fail cleanly (covered in unit tests)

**This is not verified native SD card access.** A0 Route C remains PARTIAL (no verified on-device seek). Do not treat host WAV success as Play+ filesystem proof.

## Stereo downmix

Default: average L/R (`downmix=1`).

**Limitation — phase cancellation:** equal-amplitude opposite-phase stereo can near-silence the mono mix (`AL_WARN_PHASE_CANCEL`). Prefer `channel_select` 0/1 when a single channel is authoritative.

## Future native feeders

Any feeder that implements `al_source_vt` works unchanged:

| Route | Feeder idea | A1 status |
|---|---|---|
| A — pool PCM | Cursor over `cfw_pool_sample` planar buffers | Documented for A2; not implemented |
| B — native APIs | Only if symbols verified | Not used |
| C — SD sequential | `fw_file_read` loop | PARTIAL per A0; not implemented |

Do not use `fw_audio_out` (post-mix DMA).
