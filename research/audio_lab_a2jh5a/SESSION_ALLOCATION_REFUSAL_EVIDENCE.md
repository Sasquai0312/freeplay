# Session allocation refusal (H5-D11/D14)

- Cleared `OFF_AUDIO` slot so `genesis_audio_get` takes `fw_malloc_r(..., 0x54)`.
- `malloc_fail=0x54` hit; no GA session published; returning failure; emulator responsive.
- After disarm: Generate DONE (D14). Evidence: `evidence/D11.json`, `D11_recover.json`.
