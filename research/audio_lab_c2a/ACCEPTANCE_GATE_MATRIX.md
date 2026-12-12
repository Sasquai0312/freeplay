# C2-A acceptance gates

| Gate | Result | Notes |
|---|---|---|
| WP1 Candidate differentiation | **PASS** | Sole delta = audio `gc_keep` (+72 B) |
| WP2 Regression parity | **PASS** | Both newly executed; keep clears all required Apply |
| WP3 Selection (safety > capacity) | **PASS** | **c2noj_keep** selected; c2noj rejected on Apply |
| WP4 Reproducible baseline | **PASS** | Clean rebuild hash identity vs C2-S |
| WP5 Safety register carried | **PASS** | Toast/FLUSH/packaging/P2 remain open/BLOCKED |
| No packaging / flash / main merge / A2J | **PASS** | |
| P2 still BLOCKED | **PASS** | |

## Primary decision

**`C2A_BASELINE_ADOPTED_OFFLINE`**

Adoption is limited to the offline development branch baseline (`c2noj_keep`). Not a production release or hardware authorization.
