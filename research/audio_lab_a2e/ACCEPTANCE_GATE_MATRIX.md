# A2E acceptance gate matrix

| Gate | Criterion | Result | Evidence scope |
|---|---|---|---|
| **E1 Target toolchain / ABI** | Target code links with the production linker and executes correctly under the platform ABI | **PASS** | Corrected helpers (`src/a2e_aeabi.c`): RTABI check 208/208 and 108/108 in Unicorn. The full harness executes bit-exact on the emulated target. **Correction to A2D:** A2D's E1 "ABI preserved" did not hold for its compiler helpers (0/208, 1/108). |
| **E2 Executable placement** | Production-shaped integration fits the extension with the 2048 B reserve intact | **FAIL** | L5c dry link with `link.py`: 63508 B, feature budget **−20 B** before the 24 B slot accessor and any UI. Diagnostic-only L4c still fits (84 B), but it is not an integration. |
| **M1 Runtime allocation** | Verified allocator behaviour and strategy for all state, buffers and stack | **PARTIAL** | Static: newlib-nano chain, 137216 B arena, OOM after boot is fatal (pads lit, halt). Emulated authentic firmware: one 1992 B allocation, 8-aligned, one chunk, beside live Genesis; stack 280 B with 13668 B headroom. Device free-heap margin not measured. |
| **M2 Session ownership** | Single persistent allocation, no cumulative allocation, pointer storage defined | **PARTIAL** | Emulated: allocation count 1 across 18 binds (16 complete analyses plus the STALE and CANCEL runs). Pointer storage in `struct pg` (through `cfw_ram.pages`) is design only, not exercised. |
| **A1 Audio acquisition (Route A)** | Firmware-imported PCM identity, format, bounds; source untouched | **PASS** | Emulated authentic stock importer and pool, sector-level SD substitute: 6 fixtures byte-exact (mono, stereo, < and > 32768 frames), 7 offset / boundary cases, invalidate and cancel, source SHA-256 unchanged. Stock replace hook and non-16-bit / 44.1 kHz formats not tested. |
| **D1 Offline DSP** | Rhythm analysis on firmware-backed audio matches the reference | **PASS** | Emulated Thumb-2/VFP execution: events and confidence bits identical to host in all 16 cases. F1: clean 1.0000, hard 0.5714 (unchanged from A2C / A2D). No tuning. |
| **C1 Cooperative execution** | Bounded work in an evidenced cooperative context | **PARTIAL** | Authentic main loop calls `cfw_app_update` (6622 per 500 emulated ms). Harness ran only there: 55065 instructions per 4-chunk slot, 280 B stack. Device timing and live audio coexistence not tested. |
| **R1 Regression** | Frozen baselines and G6D unchanged | **PASS** | `make … frozen` reproduces. `dry-link-all` L0–L4 byte-identical. G6D image rebuilt byte-identical (`b2150ceb…`) with the build's emulated suite at 43/43. No production source modified. One harness defect fixed (A2D `test-e2e` working directory). |

Summary: 4 PASS, 3 PARTIAL, 1 FAIL, 0 BLOCKED, 0 NOT_TESTED.

## Decisions

- Primary: **`COMPACT_RHYTHM_OFFLINE_INTEGRATION_PARTIAL`**
  - The offline chain is validated end to end on authentic emulated firmware: stock import, Route A
    read, one native allocation, cooperative analysis, results.
  - Placement of a production-shaped integration fails under fixed capacity.
  - Device memory and timing margins remain open.
  - Not VALIDATED or SUPPORTED, because E2 fails and M1 / M2 / C1 are partial. Not BLOCKED or
    UNSUPPORTED, because everything functional works.
- Readiness: **`NATIVE_INTEGRATION_BLOCKED`**
  - Native integration preflight cannot start until the owner decides how to find at least 44 B
    for a UI-less core, or at least about 440 B with a minimal UI, without the prohibited options.
  - See `NEXT_PHASE_RECOMMENDATION.md`.
