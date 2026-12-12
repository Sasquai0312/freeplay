# P1AS-R Acceptance Gate Matrix

| Gate | Status | Evidence scope |
|---|---|---|
| **R1** Frozen P1AS and C2-A preservation | **PASS** | P1AS tip `d43c1e4…`, decision `P1AS_CAPTURE_VALIDATED_PRESENTATION_PARTIAL`; reconstructed P1AS ppf `d1d0c30e…` MATCH; P1AS `check_code` **0** with `fw_sbrk_end`; C2-A `c2noj_keep` `4485aa14…` MATCH; C2-A tree not modified |
| **R2** Independent diagnostic executable placement | **PASS** | Present 61436 B, margin +2052; no Audio Lab symbols; C1 irmerge |
| **R3** Numeric capture correctness | **PASS** | Host model PASS; firmware-backed fields match line `n17 f57048 L54108Y` |
| **R4** Bounded read-only heap traversal | **PASS** | Source + host; `GHP_WALK_MAX`; no writes; activation malloc audit |
| **R5** Presentation correctness | **PASS** | EVE TEXT shows formatted line matching capture fields |
| **R6** Transitive allocation-free diagnostic path | **PARTIAL** | Capture path clean; dirty→FLUSH/type-7 residual unresolved |
| **R7** Firmware-backed activation and dismissal | **PASS** | 14/14 Shift+Top→present→dismiss (`results/activation/`) |
| **R8** Heap snapshot consistency | **PASS** | Double-walk fail-closed; host UNSTABLE path; firmware OK snapshot |
| **R9** Existing functionality preserved | **PASS** | emu_slice **43/43**; G5C-2 **84/84**; scale/seed **44/44** (`results/genesis_emu/`); Audio Lab Apply N/A on diagnostic-only image (frozen C2-A/P1AS prior 49/49 + 263/263 cited) |
| **R10** Diagnostic-to-Audio-Lab resource comparison | **PASS** | `DIAGNOSTIC_AUDIO_LAB_RESOURCE_COMPARISON.md` with explicit non-equivalence |
| **R11** Unchanged verifier | **PASS** | `verify.py` `30019d8d…`; present/capture `check_code` **0** errors |
| **R12** Recovery and abort procedure | **PASS** | `OWNER_DIAGNOSTIC_PROCEDURE.md` |

## Primary decision

**`P1ASR_DIAGNOSTIC_OFFLINE_PARTIAL`**

## Readiness decision

**`DIAGNOSTIC_PACKAGING_BLOCKED`**

Reason: transitive presentation safety (FLUSH/type-7) remains unverified despite successful UI activation and on-panel values.
