# Resource profile (host measurements)

Methodology: host `size` on `-O2` objects; runtime `peak_scratch_bytes` from engine; wall times from CLI JSON. **Not** Thumb `-Oz` Play+ measurements. Do not invent device RAM ceilings beyond A0.

## Fixed scratch

`al_scratch_bytes()` = **41 280** bytes:

| Buffer | Count | Bytes |
|---|---|---|
| window float | 4096 | 16384 |
| yin/work float | 4096 | 16384 |
| energy ring float | 64 | 256 |
| read int16 | 2048×2 | 8192 |
| alignment pad | — | 64 |

Caller-owned; no heap inside `al_analyze`.

## Host object text sizes (`make thumb-size-estimate`)

| Object | text (bytes) |
|---|---|
| al_analyze.o | 6529 |
| al_pitch.o | 2269 |
| al_map.o | 1301 |
| al_source_mem.o | 722 |
| al_util.o | 558 |
| **Sum (x86_64)** | **≈11 379** |

Thumb firmware size remains **UNKNOWN** until compiled with `thumbv7em-none-eabihf` `-Oz` in a later size-spike (A0 budget concern: ~2 212 B free on tip).

## Event / note capacity

| Struct | Size (host) | Cap |
|---|---|---|
| `al_note` | ~32 B | ≤256 |
| `al_gen_event` | 12 B (matches `gen_event`) | ≤256 |

## Pitch window vs bass

| min_hz | Auto window @ 44.1 kHz | Usable intent |
|---|---|---|
| ~32.7 (C1) | 4096 | Low-memory still large; bass priority |
| ~65 (C2) | 2048 | Balanced |
| ~82 (E2) | 2048 | Default melody often fine |

**Low-memory config suggestion:** raise `min_hz` to 55–65, `window=2048`, `hop=512`, `max_notes=64`.  
**Higher-accuracy bass:** `min_hz=32.7`, `window=4096`, `hop=512`, YIN, `pitch_conf_min=0.75`.

## Complexity

Per hop: O(hop) energy + periodic O(W²) pitch when window ready. Rhythm mode skips pitch.

## Runtime (this host, illustrative)

~55–160 ms for 0.5–1.4 s @ 44.1 kHz melody; rhythm clicks ≪1 ms pitch-free. Desktop≠MCU.

## Fixed-point opportunities

YIN/NACF and energy are float today for host clarity. Fixed-point Q15/Q31 ports are feasible later; not done in A1.
