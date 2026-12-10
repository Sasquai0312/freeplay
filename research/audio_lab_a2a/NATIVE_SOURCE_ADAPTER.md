# Native source adapter (experimental)

## Files

| File | Role |
|---|---|
| `include/al_native_source.h` | `al_sample_view`, `al_sample_source`, pool image, `al_wav_fwd` |
| `src/al_sample_source.c` | Planar sequential reader + layout parse |
| `src/al_wav_fwd.c` | Seek-free host WAV |
| `tests/test_a2a_acquisition.c` | Unit / e2e host tests |

## Contract

Implements A1 `al_source`: `info` / `read` / `cancelled`.

- Sequential int16 interleaved output (planar→interleave on read)
- Honors `start_frame`/`end_frame`
- Cancel → `AL_ERR_CANCELLED`
- Generation mismatch → `AL_ERR_IO` (invalidation)
- Validate empty/unsupported/overflow
- No heap; no firmware calls; no source writes

## What this is / is not

| Is | Is not |
|---|---|
| Layout-compatible with `struct sample` | A live `cfw_pool_sample` call |
| Host proof that A1 accepts pool-shaped PCM | Firmware-backed identity proof |
| Ready shape for a future CFW feeder | Production CFW code |

## Future CFW feeder (A2B+, not implemented)

```text
cfw_sample_get(ctx, idx, &smp)
  → start_frame = (start_pos * frames) >> 15
  → end_frame   = ((end_pos + 1) * frames) >> 15   /* match export last-slice rule when full */
  → fill al_sample_view from smp + window
  → al_sample_source_init
  → al_analyze (frozen A1)
```

Must run off audio IRQ; re-resolve after imports; refuse USB-storage mode if detectable.
