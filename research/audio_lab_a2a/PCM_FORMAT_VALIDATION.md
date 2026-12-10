# PCM format validation

## Verified representation (structural)

| Property | Value | Evidence |
|---|---|---|
| Sample type | signed 16-bit | `s16` / `int16` in CFW; WAV export 16-bit PCM |
| Endianness | little-endian on ARM LE device | export WAV header + Cortex-M7 LE |
| Layout | planar (L plane, R plane) | `ENT_CH_*` vector of `s16*`; export interleaves |
| Channels | 1 or 2 | `cfw_pool_sample` rejects others |
| Rate | `float` Hz on entry; export casts to `u32`, fallback 44100 if ≤0 | `export.c` |
| Scaling | full-scale int16 as stored after stock import | same bytes written to WAV |

## Test classes (A2A)

| Class | What ran | Result |
|---|---|---|
| 1. Mock / synthetic adapter | Planar ramps, windows, A4 sine → A1 | Pass (`make test`) |
| 2. Emulator stock load path | Requires PPF + unicorn; harness already exists (`vdev_export.py` byte-compares pool PCM to source slices) | **Blocked here** |
| 3. Physical device | Out of scope | Not run |

## Host vs pool comparison policy (for future vdev)

1. Load deterministic WAV via stock browser (`flows.load_samples`).
2. Dump pool planar via `vdev_export` offsets.
3. Compare to WAV data chunk (stereo remains planar in pool; interleave for byte-compare with file).
4. Tolerances: exact int16 match expected if importer is bit-preserving; if stock resamples, document rate/frames delta before DSP compare.

A2A did **not** observe a live importer transform — do not claim bit-identity without gate 4.

## Forbidden sources

- `fw_audio_out` mix buffer
- Voice `RD_DATA` playhead stream as offline source
