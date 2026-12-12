# P1A-R acceptance gates

| Gate | Result | Scope | Notes |
|---|---|---|---|
| P1A-R-1 Read-only bounded traversal | **PASS** | S, H | Hardened probe |
| P1A-R-2 Transitive zero-allocation (full path) | **FAIL** | S | Toast FLUSH → type-7 `_malloc_r` |
| P1A-R-3 Heap consistency / fail-closed | **PASS (offline)** | S, H | Cycle + double-walk; not race-free |
| P1A-R-4 Safe execution context (design) | **PASS** | S | Thread-mode Shift+Top; not IRQ/audio |
| P1A-R-5 Nonallocating output mechanism | **BLOCKED** | S | Toast rejected; no alternate closed |
| P1A-R-6 Firmware-backed activation | **NOT_TESTED** | — | No retained image; EVE stub |
| P1A-R-7 Link placement / no PPF retained | **PASS** | S | 61 684 B; shred policy |
| P1A-R-8 Recovery / abort protocol | **PASS (doc)** | S | Inherited owner protocol; not to execute |

## Decisions

| Decision | Value |
|---|---|
| Diagnostic | **`P1_DIAGNOSTIC_OFFLINE_PARTIAL`** |
| Packaging | **`DIAGNOSTIC_PACKAGING_BLOCKED`** |
