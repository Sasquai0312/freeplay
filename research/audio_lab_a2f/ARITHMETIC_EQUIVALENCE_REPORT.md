# A2F S1: arithmetic equivalence (64-bit hop arithmetic removed)

**Result: PASS.** The S1 engine (`src/al_rhythm_s1.c`) produces bit-identical events, status
codes and final state compared with the frozen engine (`research/audio_lab_a2c/src/al_rhythm_min.c`).
This holds on the host (3125 engine cases at `-O2` and `-O0`), on ARM Thumb-2 under Unicorn
(324 cases), inside the A2E firmware-backed experiment (R1, 33/33), and inside the Genesis Audio lab
on the F6 candidate image (R2). It calls no 64-bit compiler helper. The frozen engine and all historical
references are unchanged.

## 1. The change

Two lines change. The struct layout is unchanged: `hop_energy_q` stays `uint64_t`, and its upper word
is always zero. Full diff: `results/s1_source_diff.txt`.

| Frozen | S1 |
|---|---|
| `s->hop_energy_q += (uint64_t)(acc / (int32_t)ch);` | `s->hop_energy_q = (uint32_t)s->hop_energy_q + (uint32_t)(acc / (int32_t)ch);` |
| `rms = (float)(s->hop_energy_q / (uint64_t)s->hop_fill) / 32768.0f;` | `rms = (float)((uint32_t)s->hop_energy_q / s->hop_fill) / 32768.0f;` |

The frozen lines compile to `__aeabi_uldivmod` and `__aeabi_ul2f` on Cortex-M7. The S1 lines compile
to `udiv` and `vcvt.f32.u32`.

## 2. Input domain (explicit, not narrowed)

The domain is everything `alr_init` accepts plus every `alr_process` input. S1 adds no new check and
rejects nothing that the frozen engine accepts.

| Quantity | Source | Range |
|---|---|---|
| `cfg.sample_rate` | `alr_init` rejects `< 8000` | 8000 .. 2^32−1 |
| `cfg.channels` | `alr_init` rejects outside 1..2 | 1, 2 |
| `s->hop` | `c->hop` (`uint16_t`) if non-zero, else `(uint16_t)(sample_rate / 100)`, then raised to ≥ 32 | 32 .. 65535 |
| sample `v` | `int16_t` | −32768 .. 32767, so `|v|` ≤ 32768 |
| `acc` | sum of `|v|` over `ch` channels | 0 .. 65536 |
| `acc / ch` | integer division | 0 .. 32768 |
| `hop_fill` | +1 per frame, reset to 0 when it reaches `hop`; zeroed by `alr_init`'s `memset` | 0 .. `hop` |

## 3. Bounds proof

Let `q_k` be `hop_energy_q` after `k` frames of the current hop (1 ≤ k ≤ hop).

- `q_0 = 0`. Both `alr_init` (via `memset`) and the reset after every hop set it.
- `q_k = q_{k−1} + t_k`, where `0 ≤ t_k = acc/ch ≤ 32768`.
- Therefore `q_k ≤ 32768·k ≤ 32768·65535 = 2 147 450 880 < 2^31 < 2^32`.

1. Every partial sum fits in 32 bits, so the 32-bit sum equals the 64-bit sum. The stored `uint64_t`
   gets the same value, because zero-extending the 32-bit result reproduces the frozen upper word, which
   is zero.
2. `hop_fill ≥ 1` at the division, which is only reached when `hop_fill == hop ≥ 32`. Unsigned 32-bit
   division of the same operands gives the same quotient as 64-bit division.
3. The quotient is ≤ 32768, so it converts to `float` exactly in both versions. `(float)(uint64)` and
   `(float)(uint32)` agree for any value < 2^24.

Cancellation, capacity and parameter errors take the same paths, because only these two expressions
changed. The worst-case sum is checked numerically in Part A of the host test (`worst_case_hop_sum=2147450880`).

## 4. Tests

| Test | Scope | Result | Evidence |
|---|---|---|---|
| Identity checks (host): exhaustive `q ≤ 32768`; every divisor 1..65535 with edge quotients; a sweep of partial sums up to the bound | Arithmetic identities | 1 277 934 checks, 0 mismatches | `results/s1_host_equivalence.txt` |
| Engine differential (host, `-O2` and `-O0`) | 3125 cases: 5 signal kinds; channel counts 0..3, where 0 defaults to 1 and 3 is rejected; hop 0, 1, 31, 32, 33, 441, 1000, 4096, 32768, 65535 and random 16-bit values; rates 0 (defaults to 44100), 7999, 8000 .. 192000; random chunking, cancel points, output capacities 0..7 and 512 | Output identical (SHA-256 `a6493ad5e68c50f3`). Outcomes: 2816 ok, 16 init-param, 145 cancelled, 148 capacity; 37 499 events | `results/s1_host_cases_O2.txt`, `tests/s1_equiv_host.c`, `tools/s1_equiv.sh` |
| ARM differential (Thumb-2, Unicorn, production `link.py`) | 324 cases (status, events, final 0x60-byte state) | 324/324 bit-identical, 2721 events | `results/s1_arm_equivalence.txt`, `results/s1_arm_results.json`, `tests/s1_arm_unicorn.py` |
| ARM ABI | Undefined symbols of the engine object; helper calls executed | Frozen object needs `__aeabi_uldivmod` and `__aeabi_ul2f`, which executed 56 936 times. S1 needs only `memset` and executed 0 helper calls | same |
| Firmware-backed (A2E experiment, unchanged, S1 harness) | 16 analyses, plus invalidation, cancel and reuse | 33/33; every event and confidence bit-exact against the host | `results/r1_a2e_harness_s1/` |
| Genesis Audio lab on F6 (R2) | UI-driven analyses of all 6 fixtures | Preview events equal to the S1 reference | `results/r2_audio_lab_vdev/` |

No fixture or threshold was tuned; the engine's numeric behavior is unchanged by construction.

## 5. Cost

| Measure | Frozen | S1 | Δ |
|---|---|---|---|
| ARM test image (driver + engine) | 1430 B | 1218 B | −212 B |
| A2E production-shaped harness (`tools/link_harness_s1.py`) | 2666 B | 2454 B | −212 B |
| Instructions per 1024 stereo frames (4×256, Unicorn) | 45 044 | 41 088 | −8.8 % |
| Stack depth (driver + engine) | 256 B | 200 B | −56 B |
| A2E cooperative step (4×256 frames, firmware-backed) | 55 065 | 51 891 | −5.8 % |

Instruction counts are emulator counts. They are not device timings.
