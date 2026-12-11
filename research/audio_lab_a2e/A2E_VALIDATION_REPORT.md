# Audio Lab A2E-R: Firmware-Backed Acquisition and Runtime Memory Validation

Primary decision: **`COMPACT_RHYTHM_OFFLINE_INTEGRATION_PARTIAL`**
Readiness decision: **`NATIVE_INTEGRATION_BLOCKED`**
Branch: `cursor/audio-lab-a2e-firmware-backed-validation` (from A2D `7ddb777`). G6D reference
`5fbdddf`.

## Outcome

The compact rhythm chain now runs end to end on the **authentic** stock 1.3.0 + G6D firmware in the
virtual Play+:

- stock WAV import;
- Route A pool PCM, byte-exact;
- one native `fw_operator_new` allocation beside the live Genesis object;
- cooperative analysis inside the real `cfw_app_update` slot.

Its events are bit-identical to the host reference.

Two findings change the picture from A2D:

1. **A2D's compiler-runtime helpers were ABI-broken.** `__aeabi_uldivmod` wrote through the
   numerator as a pointer, and `__aeabi_ul2f` returned in the wrong register. A2D linked them but
   never executed them. A2E's corrected helpers pass the run-time ABI checks and every
   firmware-backed case.
2. **A production-shaped integration does not fit.** With correct helpers, the core alone (single
   allocation, Route A adapter, step, cancel, invalidate) leaves a **−20 B** feature budget. Adding
   the heap-slot accessor (24 B) and any UI (at least about 400 B by precedent) puts it further
   out of reach under the fixed 2048 B reserve and no-removal rules.

## What was done (sections of the brief)

| Area | Result | Report |
|---|---|---|
| A2D reproduction | `frozen` OK. `dry-link-all` byte-identical. `test-e2e` failed only from a working-directory bug, now fixed (`research/audio_lab_a2d/Makefile`). | `results/repro_*.txt` |
| L3 vs L4 | −14 B retained: L4 drops cancel paths (−42) and error checks (−32) and adds `a2d_diag_pack` (+60) | `LINKED_CAPACITY_RECHECK.md` |
| Stock firmware | Recovered from the owner's Drive. 4098017 B, SHA-256 `535a903d…` matches. Not committed. | `STOCK_FIRMWARE_PROVENANCE.md` |
| G6D image | Rebuilt byte-identical (`b2150ceb…`). Build's emulated suite 43/43. Kept in `/tmp`, emulator only. | same |
| Fidelity boundaries | Authentic firmware and allocator. Sector-level SD substitute. USB / LED stubbed. No audio DMA. Modelled time. | `VDEV_FIDELITY_BOUNDARIES.md` |
| Allocator | newlib-nano, 137216 B arena. OOM after boot lights all pads and halts. One 1992 B allocation validated. | `NATIVE_ALLOCATOR_VALIDATION.md` |
| Session | One allocation, 18 binds, count constant. Pointer storage (`struct pg` slot) design only. | `SESSION_OWNERSHIP_VALIDATION.md` |
| Memory budget | Min 656 / practical 2000 (tested) / max 7376 B heap. 280 B stack. | `RUNTIME_MEMORY_BUDGET.md` |
| Route A | 6 fixtures byte-exact, 7 offset / boundary cases, invalidate / cancel, source untouched | `ROUTE_A_PCM_VALIDATION.md` |
| Firmware-backed DSP | 16 analyses bit-identical to host. F1 clean 1.0, hard 0.5714. | `FIRMWARE_BACKED_DSP_RESULTS.md` |
| Cooperative | `cfw_app_update` modelled and real. 55065 instructions per 4-chunk slot. | `COOPERATIVE_EXECUTION_REPORT.md` |
| Capacity | L4c 84 B. **L5c −20 B.** | `LINKED_CAPACITY_RECHECK.md` |
| UI | No fit. Smallest comparable features are 416–688 B. | `PRODUCTION_UI_CAPACITY_ASSESSMENT.md` |
| Gates | E1 PASS, E2 FAIL, M1 PARTIAL, M2 PARTIAL, A1 PASS, D1 PASS, C1 PARTIAL, R1 PASS | `ACCEPTANCE_GATE_MATRIX.md` |

## Constraints honoured

The following were all respected:

- No hardware, no flashing, no new firmware package. The G6D rebuild is a byte-identical existing
  release, used in the emulator only.
- No production UI or CFW source changes, no Apply, no pattern or sample writes. Pool PCM hashes
  were identical before and after.
- No unverified allocator or deallocator calls; only `fw_operator_new` from `symbols.ld`.
- No exhaustion or progressive allocation, no `cfw_ram` use, no reserve change, no Genesis
  removal, no algorithm tuning, no loader or linker reopening.
- `fw_audio_out` not used. Route C unused.
- Stock firmware not committed.

## Reproduce

See `README.md` and `EVIDENCE_INDEX.md`.
