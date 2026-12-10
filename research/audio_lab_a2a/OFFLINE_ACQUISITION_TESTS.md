# Offline acquisition tests

## Environment

See `results/a2a_env.txt`. Clang 18.1.3; no PPF; no unicorn.

## Ran

| Test | Class | Result |
|---|---|---|
| Planar stereo identity | Mock | Pass |
| Start/end window | Mock | Pass |
| Cancel | Mock | Pass |
| Generation invalidation | Mock | Pass |
| Pool entry layout parse | Layout | Pass |
| Empty reject | Mock | Pass |
| Planar A4 → frozen A1 MIDI 69 | Host e2e mock | Pass |
| Forward WAV A4 + malformed reject | Host Route C research | Pass |
| A1 frozen eval + Genesis regression | Frozen A1 | Pass |
| `vdev_pool_pcm_probe.py` | Firmware-backed | **Blocked** exit 2 |

## Not run (prerequisites)

- Stock load in `cfw/vdev` + pool dump vs WAV (`vdev_export.py` pattern)
- Mono/stereo impulse identity on emulator
- Nonzero start/end against stock params on emulator
- Physical device

## How to unblock firmware-backed tests

1. Place `PlayPlus_v1.3.0.ppf` at repo root (gitignored).
2. `pip install -r requirements.txt` (unicorn, numpy, pillow).
3. Ensure `mkfs.fat` + mtools.
4. Build patched image per `docs/DEVELOPING.md`.
5. Extend `tools/vdev_pool_pcm_probe.py` using `vdev_export.py` `entry()`/`pcm()` and `flows.load_samples`.

Until then, do not claim OFFLINE_VALIDATED.
