# Preliminary native resource budget

## Known sizes (do not invent RAM regions)

| Item | Size | Notes |
|---|---|---|
| A1 scratch (`al_scratch_bytes`) | **41280** B | Caller-owned; window+yin+energy+read |
| A1 note cap 256 × ~32 B | ≤8 KiB | Optional lower cap |
| `al_gen_event` × N | 12×N | Genesis-compatible |
| Thumb A1 core text `-Oz` | ≈5686 B | Objects only |
| A0 free extension tip | ≈2212 B | After 2048 reserve |

## RAM

Play+ CFW `target.json` lists a small dedicated RAM cave (`0x20002700`–`0x20002800`, 256 B class) for FreePlay static — **far below** 41 KiB scratch. Scratch must be stack/temporary elsewhere or redesigned.

**Claiming 41 KiB is available without a mapped free region would be unsupported.** Region hunt is A2B+ with evidence; A2A records the gap as **UNKNOWN** runtime memory feasibility.

## Profiles (config only — no A1 algorithm retune)

| Profile | window | hop | max_notes | Intent |
|---|---|---|---|---|
| Low-memory | 2048 | 512 | 64 | Raise min_hz; smaller yin |
| Default A1 | auto≤4096 | auto | 256 | Host validated |
| Bass-priority | 4096 | 512 | 128 | Low F0 |

Reducing window reduces scratch (`AL_WINDOW_MAX` is compile-time 4096 today — cutting requires a future bounded API, not silent accuracy hacks in A2A).

## Opportunities (deferred)

- Buffer reuse (yin/window overlap) — design only
- Smaller `AL_READ_FRAMES_MAX`
- Fixed-point to drop libm — large change; not A2A
- Caller scratch in a verified large heap — needs evidence

## Stack

Not measured on device. Host tests use large static arrays. ISR use forbidden.
