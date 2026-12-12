# P1A acceptance gates

| Gate | Result | Scope | Notes |
|---|---|---|---|
| P1A-1 Read-only bounded traversal | **PASS** | S, H | `genesis_heap_probe_run`; host model tests |
| P1A-2 Transitive zero-allocation (investigated scope) | **PARTIAL** | S | Probe+format: yes. Toast redraw virtuals unresolved |
| P1A-3 Safe execution context | **PASS (design)** | S | Thread-mode, Shift+Top in CFG; not IRQ/audio callback |
| P1A-4 Nonallocating output | **PARTIAL** | S | Fixed buffer + stock toast; redraw unresolved |
| P1A-5 Offline validation | **PASS** | H | Host walk cases; firmware-backed build produced |
| P1A-6 Executable placement / verifier | **PASS** | S | F1a+probe ext **61 416 B** (+576 vs F1a); margin **+2 072** above reserve; verify tool unchanged; **no PPF retained for flash** |
| P1A-7 Recovery / abort protocol | **PASS (doc)** | S | `OWNER_DIAGNOSTIC_PROTOCOL.md`; P0 availability recorded |

## Decisions

| Decision | Value |
|---|---|
| Diagnostic | **`P1_DIAGNOSTIC_OFFLINE_PARTIAL`** (toast redraw / trigger review open) |
| Readiness | **`READY_FOR_RESTRICTED_FOLLOWUP`** for packaging — or owner may treat as ready for **package review** only after accepting toast residuals. **Not** automatic physical execution. P0 passed; hashes still required before any flash |
| P2 | **BLOCKED** |
