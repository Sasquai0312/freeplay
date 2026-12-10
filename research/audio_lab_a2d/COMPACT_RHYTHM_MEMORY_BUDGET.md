# Compact rhythm complete memory budget

## Components

| Item | Bytes | Placement candidate | Status |
|---|---:|---|---|
| Algorithm state (`alr_state`) | 80 | Inside session | Measured |
| Session shell | +24 → **104** total `a2d_session` | `fw_operator_new` once | Measured host sizeof |
| Acquisition adapter (`a2d_reader`) | ~40 | Inside session or stack | Estimate/host |
| Sample metadata / view | pointers only | Points at pool | Pool-owned PCM |
| Input chunk buffer | 256–1024 frames × ch × 2 | Stack per step or session | **Unplaced** until context chosen |
| Event output (streaming) | 12 × N (cap 8–32) | Caller/session | Cap-chosen |
| Quantization (future) | 0 in A2D | — | Not included |
| Cancel / progress | in session | session | Measured |
| Diagnostics mirror | 16 × N optional | caller | L4 pack only |
| Allocator overhead | UNKNOWN | stock | Unknown |
| Alignment padding | ≤8 typical | — | Unknown exact |

## Stack (compiler `-fstack-usage`, Thumb `-Oz`)

| Function | Frame |
|---|---:|
| `alr_process` | **128** |
| `a2d_session_begin` | 56 |
| `a2d_session_step` | 32 |
| `a2d_reader_read` | 24 |

Nested analyze step ≈ 128+32+24 ≈ **184 B** CFW frames, plus PCM chunk if on stack. Device stack headroom still **UNKNOWN**.

## Concurrent cases

| Case | Working set (order) |
|---|---|
| Minimum | session 104 + events 12×8 + stack ~200 ≈ **0.4 KiB** + pool RO |
| Typical | + 512-frame mono chunk (1 KiB) ≈ **1.5 KiB** |
| Worst (cap 32 events, 1024 stereo chunk) | 104 + 384 + 4 KiB + stack ≈ **4.5 KiB** |

## Unplaced

- Verified heap home for session  
- Verified stack budget in chosen pump context  
- Session pointer storage location  

Preview isolation preserved — no pattern writes in this design.
