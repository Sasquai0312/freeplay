# Route A acquisition report

## Verdict

**SUPPORTED** structurally; live firmware-backed offline validation **BLOCKED** in this environment.

## Candidate path

`cfw_sample_get` / `cfw_pool_sample` → `struct sample` planar int16 → sequential `al_sample_source` feeder (experimental host/layout adapter in A2A).

## Why this is real PCM (not display-only)

1. Waveform draw samples `ch[]` amplitudes.
2. `write_wav` emits those exact samples to card as PCM and reimports — production feature.
3. Emulator export tests read the same memory layout from a booted image when available.

A pointer alone is insufficient; the export consumer chain is the decisive evidence.

## Ownership

Buffers owned by stock sample pool. FreePlay/Audio Lab must be **read-only**. No CFW writes from A2A adapter.

## Bounds

- Index `[0,254]`
- Frames &gt; 0; channels 1–2
- Analysis window `[start_frame, end_frame)` ⊆ `[0, frames)`
- Overflow guard on `frames * channels * 2` in adapter validate

## Invalidation

- Slot cleared / null channels
- Generation counter in experimental adapter simulates replace
- After `fw_import_files` / folder load: re-get sample (A0)

## A2A implementation scope

- Layout-compatible `al_sample_view` / `al_sample_source`
- Host pool-entry image parse (32-bit synthetic vector addresses + host `chan_ptrs`)
- **No** calls into firmware; **no** CFW link

## Blocker for OFFLINE_VALIDATED

Missing stock `PlayPlus_v1.3.0.ppf` and Python `unicorn` — cannot boot `cfw/vdev` to dump pool after stock load and compare to fixture WAV (`tools/vdev_pool_pcm_probe.py` exit 2).
