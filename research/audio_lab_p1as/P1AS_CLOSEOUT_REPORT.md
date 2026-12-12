# P1A-S closeout: alternative diagnostic safety

## A. Decision

| Item | Value |
|---|---|
| Primary decision | **`P1AS_CAPTURE_VALIDATED_PRESENTATION_PARTIAL`** |
| Capture | Numeric heap probe on Shift+Top; no toast; no extension BSS |
| Presentation | **Not implemented**; remains PARTIAL |
| Image | **63 484 B** (margin **+4**); tbb 0 |
| Baseline | C2-A `c2noj_keep` preserved; C1 preserved |
| Verifier | Unchanged |
| Packaging / hardware / P2 / A2J | **BLOCKED** / not started |

## B. Git provenance

| Ref | Value |
|---|---|
| Branch | `cursor/audio-lab-p1as-alternative-diagnostics` |
| C2-A tip | `cf73079b8c874903039c9542d7430ddce1dce9f3` |
| P1A-R reference | `facf6e62…` / closeout `404c399` (not cherry-picked) |
| Tip | `c9f54305c2738ba0cbea29e7f8a4a2c0c5b485da` |
| PR | **Blocked** — GitHub “must be a collaborator”; branch pushed |

## C–K. Evidence pointers

See `BASELINE_RECONCILIATION.md`, `MINIMUM_DIAGNOSTIC_REQUIREMENTS.md`, `ALTERNATIVE_MECHANISM_COMPARISON.md`, `SELECTED_ARCHITECTURE.md`, `ALLOCATION_PATH_EVIDENCE.md`, `MEMORY_OWNERSHIP_BOUNDS.md`, `REGRESSION_RESULTS.md`, `FIRMWARE_SIZE_HASH_MANIFEST.md`, `SAFETY_GATE_REGISTER.md`, `P1B_ENTRY_CONDITIONS.md`, `results/`.

## L. Recommended next action

Accept capture-only offline baseline for diagnostics. Do **not** package or flash. Any presentation work needs separate authorisation and a capacity plan (margin is only +4 B).

## M. Hardware deployment status

Nothing packaged, flashed, or merged to main. P2 BLOCKED.
