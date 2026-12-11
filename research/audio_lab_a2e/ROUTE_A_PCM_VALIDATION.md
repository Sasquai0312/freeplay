# Route A PCM validation (A2E-R)

Gate A1 result: **PASS**, scoped to the authentic stock importer and pool running in the emulator
with sector-level SD substitution, for 16-bit, 44.1 kHz PCM WAV.

## Method

1. `tools/gen_a2e_fixtures.py` writes six deterministic WAVs, listed with SHA-256 in
   `fixtures/manifest.txt`. The WAV files themselves are generated, not committed.
2. They are placed in `/Samples` on the emulated card before boot.
3. The **stock** Menu > Samples > Load Files flow loads each into the pool (`flows.load_samples`,
   stock UI, stock `fw_import_files`), producing 369 stock allocations.
4. The pool is reached the way `cfw_pool_sample` reaches it: project = `*(app + 0x4430)`,
   pool = `*(project + 0x418)`, entries at `*(pool + 4) + i·0x38`, channel-pointer vector at
   +0 / +4, frames at +0xc, float rate at +0x10, name at +0x14.
5. The test driver compares each channel buffer byte for byte with the source data. The Thumb
   harness then reads the same entries through its Route A adapter (`a2e_bind_pool`) and the A2D
   reader, folding every delivered sample into an FNV-1a checksum. That checksum is compared with
   the host reader over the original raw data.

## Fixtures and results (`results/a2e_vdev_console.txt`)

| Fixture | Ch | Frames | Purpose | Pool slot | PCM byte-exact | Reader checksum = host |
|---|---:|---:|---|---|---|---|
| `a2e_imp_mono` | 1 | 30000 | Impulses, < 32768 | 0 | PASS | PASS |
| `a2e_ramp_mono` | 1 | 40000 | Ramp, > 32768 (crosses the Q15 frame scale) | 1 | PASS | PASS |
| `a2e_ramp_st` | 2 | 20000 | Independent L/R ramps | 3 | PASS (both channels) | PASS |
| `a2e_rhy_clean` | 1 | 88200 | A2C rhythm fixture | 5 | PASS | PASS |
| `a2e_rhy_hard` | 1 | 88200 | A2C hard rhythm fixture | 7 | PASS | PASS |
| `a2e_rhy_st` | 2 | 88200 | Stereo rhythm (R = L delayed 10 ms, halved) | 9 | PASS (both channels) | PASS |

Every entry reported rate 44100.0 and a frame count equal to the WAV. Channel buffers are separate
planar int16 arrays in SDRAM (`0x80xxxxxx`); stereo files stay stereo on the Play+.

## Offsets, boundaries, replace / invalidate

Start and end are Play+ Q15 positions mapped with the stock rule `(pos · frames) >> 15`; 32768
means the full length.

| Case | Frames read | Result |
|---|---|---|
| ramp_mono [8192, 24576) | [10000, 30000) | PASS |
| ramp_mono [1, 32767) | [1, 39998) | PASS (rounding at both edges) |
| ramp_mono [16384, 32768) | [20000, 40000) | PASS (reads across frame 32768) |
| ramp_st [8192, 30000) | [5000, 18310) | PASS (stereo, non-power-of-two end) |
| imp_mono [0, 16384) | [0, 15000) | PASS |
| rhy_clean / rhy_st [4096, 28672) | [11025, 77175) | PASS |
| 256-frame chunk boundaries | every case | PASS (checksum covers every delivered sample) |
| Invalidate mid-analysis | — | STALE (−3), session READY, next bind clean: PASS |
| Cancel mid-analysis | — | CANCEL (−2), session READY: PASS |
| Source untouched | all six entries | SHA-256 of every channel buffer identical before and after: PASS |

## Not covered

- **Stock replace or delete of a sample while it is being analysed.** Invalidation was modelled by
  a generation bump. No stock hook that would raise it on sample replacement was identified or
  exercised. A production design must find or create one, or bind only at analysis start.
- Formats other than 16-bit / 44.1 kHz PCM: 8-bit, 24-bit, float, other rates, or how the stock
  importer converts them.
- Route C (SD WAV) remains fallback only and was not used.
- `fw_audio_out` was not used as a source.
