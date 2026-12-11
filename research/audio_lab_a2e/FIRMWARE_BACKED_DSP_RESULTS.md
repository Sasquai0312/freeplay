# Firmware-backed rhythm analysis (A2E-R)

Gate D1 result: **PASS**, scoped to emulated Thumb-2/VFP execution of the frozen A2C engine on PCM
imported by the authentic stock firmware. Results are bit-identical to the host reference.

## Defect found first: A2D compiler-runtime helpers violate the Arm run-time ABI

The first firmware-backed run faulted with an unmapped write inside `a2e_step` on the second fixture
(`a2e_ramp_mono`). The cause was in `research/audio_lab_a2d/src/a2d_aeabi.c`, which A2D linked but
never executed. Host tests on x86 never call these helpers.

| Helper | RTABI contract | A2D implementation | Effect |
|---|---|---|---|
| `__aeabi_uldivmod` | n in r0:r1, d in r2:r3 → quotient r0:r1, remainder r2:r3 | C function returning a 16-byte struct, so AAPCS passes a hidden result pointer in r0 (`strd r1, r1, [r0]`) | Writes 16 B to the address equal to the numerator's low word, and returns garbage. With silence (numerator 0) it wrote to address 0 in emulated ITCM; with signal it faulted. |
| `__aeabi_ul2f` | Base (soft-float) PCS: result in **r0** | Built hard-float: result in **s0** | The caller (`alr_process`, `vmov s0, r0` after the call) reads a garbage hop RMS |

Unicorn check (`tests/a2e_aeabi_unicorn.py` → `results/aeabi_rtabi_check.txt`):

| Helpers | `uldivmod` correct | `ul2f` correct | Notes |
|---|---:|---:|---|
| A2D original | **0/208** | **1/108** | `uldivmod`: 4 calls wrote low memory, 160 faulted |
| A2E corrected (`src/a2e_aeabi.c`) | **208/208** | **108/108** | — |

The fix in `src/a2e_aeabi.c` adds:

- a naked `__aeabi_uldivmod` trampoline around a plain C `a2e_udivmod64`, following the same
  naked-asm pattern as production `cfw_tramp_root` in `cfw/src/slice.c`;
- `__attribute__((pcs("aapcs")))` on `__aeabi_ul2f`.

The frozen engine and A2D sources are unchanged. A2D's files stay as the historical record. All A2E
firmware-backed results below use the corrected helpers, and the faulting run is not counted.

## Results (`results/a2e_vdev_console.txt`, `results/a2e_vdev_results.json`, `results/firmware_backed_f1.txt`)

Pipeline:

- PCM: stock pool entry → `a2e_bind_pool` (Route A adapter) → `a2d_reader` 256-frame chunks
  → `a2d_session_step` → `alr_process`.
- Driving: 4 chunks per `cfw_app_update` slot.
- Host reference: identical sources and chunking on x86-64 (`tests/a2e_host_ref.c`).

| Case | Events (firmware-backed) | = host (onset, MIDI, velocity) | Confidence bits = host | `cfw_app_update` slots |
|---|---:|---|---|---:|
| imp_mono full | 0 | PASS | PASS | 30 |
| ramp_mono full | 17 | PASS | PASS | 40 |
| ramp_st full | 5 | PASS | PASS | 20 |
| **rhy_clean full** | 7 | PASS | PASS | 87 |
| **rhy_hard full** | 2 | PASS | PASS | 87 |
| rhy_st full | 14 | PASS | PASS | 87 |
| 7 offset cases | 0–17 | PASS | PASS | 14–65 |
| rhy_clean × 3 reuse after STALE / CANCEL | 7, 7, 7 | PASS | PASS | — |

Rhythm accuracy against the reference onsets (20 ms tolerance). Firmware-backed events are
bit-identical to these:

| Fixture | F1 | TP / hyp / ref | Comparison |
|---|---:|---|---|
| rhythm_clean | **1.0000** | 7 / 7 / 7 | Same as A2C / A2D host |
| rhythm_hard | **0.5714** | 2 / 2 / 5 | Same as A2D host. Recall stays weak (known A2C loss). |
| rhythm_clean stereo variant | 0.6667 | 7 / 14 / 7 | Fixture artefact: R is L delayed 10 ms, and the stereo mix shows each hit twice. This is not a quality claim. |

No algorithm, threshold or engine code was changed. The impulse fixture yields 0 events on both
targets. Single-sample impulses carry too little energy per 10 ms hop for the frozen threshold.
This is recorded as behaviour, not tuned.

## Cost per step (emulated instruction count, not timing)

One `a2e_step(ctx, 4)` (4 × 256 frames) executed **55065** harness instructions, **13766 per
chunk**, about 54 per frame. Stack depth was 280 B. See `COOPERATIVE_EXECUTION_REPORT.md` for what
this does and does not imply about device time.
