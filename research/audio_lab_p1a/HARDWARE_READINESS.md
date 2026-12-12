# P1A hardware readiness assessment

**Current readiness for physical steps:** recovery baseline only. Offline diagnostic preparation may continue.

| Decision | Value | Basis |
|---|---|---|
| P0 physical baseline | **`P0_OWNER_HARDWARE_PREFLIGHT_PASSED`** | Owner report, 11 December 2026 (America/Phoenix). Details: `P0_OWNER_HARDWARE_PREFLIGHT.md` |
| P1A offline preparation | Authorised; not closed in this document | Allocation-free diagnostic prep only |
| `READY_FOR_OWNER_DIAGNOSTIC_PACKAGE_REVIEW` | **Not claimed here** | Requires completed offline P1A gates, a non-flashable artifact, and later owner review — not granted by P0 |
| Diagnostic packaging / flash | **Not authorised** | Explicit P0 closeout restriction |
| Diagnostic execution on device | **Not authorised** | Same; also requires independent SHA-256 verification of the exact artifact |
| Audio Lab allocation on device | **BLOCKED** | Outside P1A; A2H concurrency gate |
| P2 | **BLOCKED** | Separate authorisation required |
| Production merge | **Not authorised** | Same |

## How P0 feeds the future owner-facing protocol

A2H / A2G already sketched a later physical diagnostic protocol. After P0, the first three owner steps of that protocol are partially satisfied **as owner-confirmed availability and operation**, not as hash-verified readiness:

| Future protocol step (concept) | After P0 |
|---|---|
| Verify installed firmware | Owner-confirmed version string `1.3.0-FreePlay0.2g` |
| Verify recovery artifacts | Owner-confirmed **accessible**; SHA-256 **still required** before install |
| Verify SD / project backups | Owner-confirmed PASS |
| Identify exact diagnostic artifact and hash | **Not started** (no package authorised) |
| Approved installation method / heap observations / restore | **Not authorised** |

## Evidence scopes

| Scope | Use in P1A |
|---|---|
| Owner-confirmed (D-owner) | P0 baseline only |
| Independent hash (D-hash) | Mandatory before any packaging decision that could lead to install |
| Emulator (E) / static (S) | Offline probe validation and call-graph audit |

## Last hardware-validated firmware

**`1.3.0-FreePlay0.2g`.**

## Owner review gate

This assessment incorporates P0 and freezes the physical blocks. P1A work that remains in scope is offline only. Stop here for physical decisions; await a separate owner authorisation before packaging or executing a diagnostic.
