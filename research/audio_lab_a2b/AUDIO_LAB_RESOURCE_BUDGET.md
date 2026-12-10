# Complete Audio Lab resource budget

## Persistent (future native session)

| Component | Bytes (order) | Notes |
|---|---:|---|
| Acquisition state (`al_sample_source`) | ~32–64 | Pointers + pos + gen |
| Config / cancel flags | ~64 | |
| Result note buffer capacity | 12–32 × N | Caller-owned |
| Map event buffer | 12 × M | Caller-owned |
| Future UI state | UNKNOWN | Not built |

## Temporary working (per analyze)

| Component | Bytes | Notes |
|---|---:|---|
| `al_scratch` total | **41280** | window 16 KiB + yin 16 KiB + energy 256 + read 8 KiB + pad |
| WAV parser (Route C only) | ~0x70 file + small | Prefer Route A |
| Preprocess | in-window | Mean removal |
| Onset state | few floats | In analyzer locals / energy ring |
| Segmentation / confidence | in `al_note` | |
| Diagnostics | optional | |

## Peak concurrent

Assume notes+map buffers live with scratch during Analyze→Preview:

`41280 + O(notes) + O(events) + stack`.

Stack on device: **UNKNOWN** (not measured). Host tests use large static arrays — not MCU guidance.

## Min / typical / max (config intent)

| Profile | Pitch range intent | max_notes | Window intent | Scratch today |
|---|---|---:|---:|---|
| Low-memory | ≥55 Hz | 64 | 2048 | still 41280 (compile-time caps) |
| Reference | ≥32.7 Hz | 256 | auto | 41280 |
| High-accuracy | ≥32.7 Hz | 256 | 4096 | 41280 |

**Important:** `AL_WINDOW_MAX` is compile-time 4096; lowering `cfg.window` reduces work but **not** the bound scratch allocation until a later API change (explicitly out of frozen A1 modification scope).

## Simultaneous vs exclusive

YIN work reuses `scratch.yin`; window holds PCM history — simultaneous. Do not double-count as reusable with mutually exclusive lifetimes unless redesigned.
