# A2D Compact Rhythm Resource Proof

**Primary decision:** `COMPACT_RHYTHM_RESOURCES_SUPPORTED`  
**Readiness:** `READY_FOR_RESTRICTED_FOLLOWUP`  
**Hardware deployment:** NOT AUTHORIZED

## Executive summary

Isolated dry-links against the G6D tree (`5fbdddf`) using the production CFW linker (`cfw/tools/link.py`) show that a retained compact-rhythm diagnostic stack (**L4**) grows the extension by **+2112 B** and leaves a **100-byte** feature budget after the mandatory **2048 B** reserve. Executable placement for that experimental configuration is therefore **measured and fitting**.

Runtime heap capacity for the ~104 B session object remains **UNKNOWN** — `fw_operator_new` ownership model is evidenced, but free-arena size is not. Genuine firmware-backed acquisition remains **blocked** (stock `PlayPlus_v1.3.0.ppf` absent; unicorn now installed). Host offline E2E (mock reader → session → rhythm) matches A2C clean F1 **1.00** / hard **0.57**.

## Decisions

| Item | Value |
|---|---|
| Primary | `COMPACT_RHYTHM_RESOURCES_SUPPORTED` |
| Readiness | `READY_FOR_RESTRICTED_FOLLOWUP` |
| Why not VALIDATED | Runtime memory ownership/capacity not verified |
| Why not BLOCKED | Linked L4 fits with reserve intact; credible path exists |

## Key measurements

| Config | Ext size | Δ vs L0 | Feature budget |
|---|---:|---:|---:|
| L0 G6D ref | 61276 | 0 | 2212 |
| L1 rhythm core | 62448 | +1172 | 1040 |
| L2 + acquisition | 62928 | +1652 | 560 |
| L3 + session | 63400 | +2124 | 88 |
| L4 + diag | 63388 | +2112 | 100 |
