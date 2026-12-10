# Acquisition validation (Route A)

## Preserved evidence (prior)

- Frame mapping `(pos * frames) >> 15`
- `RD_DATA` shares pool `ch[0]`
- `vdev_export.py` pool walk / byte-compare harness
- Descriptor limits; read-only ownership
- `fw_audio_out` forbidden as PCM source

## A2D actions

- Installed `unicorn` 2.1.4 for future vdev.
- Stock **`PlayPlus_v1.3.0.ppf` still missing** → firmware-backed pool dump **not executed**.
- Experimental `a2d_acq_min` implements sequential read + Q15 map helper for linked size / host E2E only.

## Gate A1 status

**PARTIAL / BLOCKED for genuine firmware-backed closure** — structural SUPPORTED (A2A) unchanged; offline-validated still blocked on stock PPF.

## Route C

SD forward-only WAV remains independent fallback; not required for this phase’s linked proof.
