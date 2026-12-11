# A2F acceptance gate matrix (§15)

Every PASS below is emulator-only, host-only or static evidence. Nothing ran on a physical device.

| Gate | Result | Evidence scope | Evidence |
|---|---|---|---|
| **S1 Arithmetic equivalence** | **PASS** | Host (3125 cases, 1 277 934 identities, `-O2`/`-O0`), ARM Thumb-2 under Unicorn (324 cases, 0 helper calls), firmware-backed in emulation (R1 33/33; R2 events = reference), bounds proof over the full accepted domain | `ARITHMETIC_EQUIVALENCE_REPORT.md` |
| **S2 Executable recovery** | **PASS** | Production linker. Dry links equal full builds byte for byte (F1 60 840, F6 63 228). Re-measured after the header move: 18/18 extension SHA-256 identical. 880 B recovered (S1 212 + C1 668, no overlap). 1024/2048 B objectives not met | `LINKED_OPTIMIZATION_RESULTS.md`, `results/configs.json` |
| **S3 Existing functionality** | **PASS** | No existing source changed by C1. F1: `verify.py` PASS, Slice/menu 43/43, Genesis G5C-2 84/84 and G6D scale/seed 44/44, the same as F0. F6: `verify.py` PASS, 43/43, G6D 44/44, and G5C-2 85/85 after adapting it only for the eighth lab in the Lab+ cycle (`tests/g5c2_interact_8lab.patch`). The unadapted G5C-2 run gives 81/84; its 3 failures are exactly the cycle-position checks. Genesis host suites pass | `FIRMWARE_BACKED_REGRESSION_RESULTS.md` |
| **S4 Complete production-shaped footprint** | **PASS (merged-IR codegen)** | F6 = core + session + UI floor + preview/Apply integration + allocation pre-check, built and verified: 63 228 B, budget +260 B, reserve 2048 B intact. On default per-file codegen it is **FAIL** (−408 B). Core-only (F3) fits on both | `COMPLETE_FEATURE_RESOURCE_BUDGET.md` |
| **S5 Runtime ownership** | **PASS** | Emulator. One 1256 B object owned by `struct genesis_ui::audio`, allocated once, reused in place, never freed. Read-only Route A PCM. +0 B CFW RAM. ARM unit tests 29/29; R2 one allocation across 12 analyses, exit and re-entry | `SESSION_OWNERSHIP_REPORT.md` |
| **S6 Allocation safety** | **PARTIAL** | Static and emulator. The fatal path and the allocator's success condition are established from disassembly. The read-only pre-check runs immediately before the single allocation, so the check guarantees success unless an exception handler changes the heap in between. That is not proven: 161 handlers checked; none reaches the allocator via direct calls or 29 resolved indirect transfers; **40 indirect transfers in 18 handlers unresolved**; only SysTick modelled. All 901 emulated allocator calls ran in thread mode. **Physical-device allocation gate: BLOCKED** | `ALLOCATION_SAFETY_REPORT.md` |
| **S7 Acquisition and DSP** | **PASS** | Firmware-backed in emulation. A2E experiment reproduced on G6D (33/33, identical to committed) and re-run with the S1 engine (33/33, all 16 analyses bit-exact). R2 preview events = S1 reference for all 6 fixtures through the Genesis UI | `FIRMWARE_BACKED_REGRESSION_RESULTS.md` |
| **S8 Cooperative execution** | **PASS** | Emulator. 4×256 frames per `cfw_genesis_tick` in the stock main loop; bounded window; cancel, invalidation, read failure, input swallowing and exit all demonstrated through the UI. Instruction counts recorded as emulator counts only; no device-time claim; no audio-callback execution | `SESSION_OWNERSHIP_REPORT.md`, `results/r2_audio_lab_vdev/` |
| **S9 Regression** | **PASS** | Frozen A1, A2C, A2D and Genesis host suites; A2E `stock-verify aeabi-check dry-link vdev` reproduced; G6D image SHA reproduced; candidate suites as under S3 | `FIRMWARE_BACKED_REGRESSION_RESULTS.md` |

## Decisions

- **Primary (§16): `AUDIO_LAB_CAPACITY_RECOVERY_VALIDATED`.** The complete production-shaped feature
  was measured as a built image. With C1 there is no executable placement blocker, the 2048 B reserve
  is preserved, and the required behavior is demonstrated in emulation. This depends on C1 being the
  build mode. On the default per-file build the result would be PARTIAL: only the core fits.
- **Readiness (§17): `READY_FOR_RESTRICTED_FOLLOWUP`.** S6 is PARTIAL and the physical-device
  allocation gate stays BLOCKED. Adopting C1 is an owner decision. See `NEXT_PHASE_RECOMMENDATION.md`.
