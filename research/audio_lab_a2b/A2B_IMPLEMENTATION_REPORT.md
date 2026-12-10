# A2B Implementation Report — Embedded Resource Validation & Integration Preflight

## A. Phase status and primary decision

**Phase A2B complete (research only).**

Primary decision: **`AUDIO_DSP_EMBEDDED_RESOURCES_PARTIAL`**

Target ABI and Thumb object compilation are evidenced. Projected DSP core text (~5.7 KiB `-Oz`) **exceeds** the G6D tip feature budget (~2 212 B after reserve). Verified CFW static RAM is **256 B full**; A1 scratch remains **41 280 B** with **no evidence-backed ownership** of a large scratch region. Isolated linked ELF measurement is **blocked** here (no ARM-capable `ld.lld`). Firmware-backed acquisition e2e remains blocked (no PPF/unicorn).

Independent acquisition decision (unchanged): **`NATIVE_AUDIO_ACQUISITION_SUPPORTED`** (not OFFLINE_VALIDATED).

A2C readiness: **`READY_FOR_A2C_RESTRICTED_RESEARCH`** (size recovery / RAM hunt / vdev identity only — not full offline execution readiness).

## B. Git provenance and baseline preservation

| Baseline | Full commit | Decision |
|---|---|---|
| A0 | `e46de7a442afc7cb4e66a64c8a73ca2c29e9328f` | `AUDIO_LAB_FEASIBILITY_PARTIAL` |
| A1 | `76eeccabbd41d41d4f08aec8c37acb3d0e93b744` | `AUDIO_DSP_HOST_VALIDATED` |
| A2A | `3fb8eebbda5086cd9c3d50512826ba16d6d576cb` | `NATIVE_AUDIO_ACQUISITION_SUPPORTED` |
| A2B branch | `cursor/audio-lab-a2b-embedded-resources` | this phase |
| Latest validated Genesis tip (independent) | `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c` (`0.2h` / G6D) | not merged into Audio Lab |

Inherited constraints preserved. No merge to main. No flash. A1 algorithms untouched.

## C. Frozen regression results

| Suite | Result |
|---|---|
| A1 fixtures/eval hard acceptance | Pass (100% / F1 1.0 / F1 1.0 / silence) |
| A1 unit tests | Pass |
| Genesis host regression | Pass |
| A2A acquisition tests | Pass (mock/layout) |
| A2A Thumb objects | Pass |
| clang ASan | Skipped (env) |
| vdev / PPF | Unavailable |

Logs: `results/a1_frozen_*`, `results/a2a_frozen_console.txt`, `results/a2b_env.txt`.

## D. Target architecture / ABI

Play+: Cortex-M7, Thumb-2, `thumbv7em-none-eabihf`, hard-float, clang freestanding (`target.json`). See `TARGET_ARCHITECTURE_REPORT.md`.

## E. Footprint

| Kind | Value | Class |
|---|---|---|
| Core objects `-Oz` text | **5686 B** | Measured |
| + sample_source | **6546 B** | Measured |
| + stubs projected | **5958 / 6818 B** | Projected |
| Isolated linked ELF | — | **BLOCKED** (no ARM ld) |
| CFW incremental on tip | — | Not measured (would require rebuild) |

See `TARGET_LINKED_FOOTPRINT.md`.

## F. Executable capacity

Ext `0x60190B00`..`0x601A0B00` (64 KiB). G6D tip used 61 276 → free 4 260; reserve 2 048 → **feature budget 2 212**. Cave free 474. Core DSP alone does not fit. See `FIRMWARE_CAPACITY_MAP.md`.

## G. Runtime memory

`cfw_ram` 256 B verified and full. Sample PCM in stock pool. Audio Lab scratch 41 280 B — strategies A–D evaluated; **no verified exclusive large region**. See `RUNTIME_MEMORY_MAP.md`.

## H–I. Budget / profiles

Complete budget in `AUDIO_LAB_RESOURCE_BUDGET.md`. Config-only profiles (reference / low-memory / high-accuracy) in `DSP_RESOURCE_PROFILE_COMPARISON.md` — code size shared; host time varies; compile-time scratch still 41 280 B.

## J–K. Cost / cooperative execution

Host cost report: `results/cost_report.txt`. Device timing **UNKNOWN**. Cooperative design: UI/`cfw_app_update` chunks; never audio IRQ. See matching docs.

## L. Acquisition reassessment

Still SUPPORTED structurally; OFFLINE_VALIDATED gates unmet. `>> 15` mapping unit-checked in harness. See `ACQUISITION_GATE_REASSESSMENT.md`.

## M. Offline integration

Host mock chain pass (`make test`). No Apply. No firmware-backed input. See `OFFLINE_INTEGRATION_RESULTS.md`.

## N. Acceptance gates

| Gate | Result |
|---|---|
| R1 Target compilation | **PARTIAL** (objects yes; linked ELF blocked here) |
| R2 Executable capacity | **BLOCKED** (5.7 KiB ≫ 2.2 KiB budget) |
| R3 Runtime memory | **BLOCKED** / UNKNOWN ownership for 41 KiB |
| R4 Execution model | **PARTIAL** (design; watchdog UNKNOWN) |
| R5 Acquisition | **PARTIAL** (SUPPORTED ≠ validated) |
| R6 Offline integration | **PARTIAL** (host mock only) |

## O. Risks

See `RISK_REGISTER.md`.

## P. A2C readiness

**`READY_FOR_A2C_RESTRICTED_RESEARCH`** — investigate size recovery, scratch placement evidence, vdev PCM identity. Not `READY_FOR_A2C_OFFLINE_EXECUTION`. See `A2C_IMPLEMENTATION_PLAN.md`.

## Q. Reproduce

```bash
cd research/audio_lab_a2b
make frozen && make test && make profiles && make cost && make thumb-link
```

## R. Hardware deployment status

**No hardware deployment. No flashable Audio Lab image. No production CFW integration. No native MIDI Apply.**
