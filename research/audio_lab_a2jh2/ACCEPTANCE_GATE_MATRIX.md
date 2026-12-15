# A2J-H2 acceptance gates

| Gate | Requirement | Result | Evidence class | Limitations |
|---|---|---|---|---|
| H2-A01 | Exact corrected baseline | **PASS** | Hash match `23637235…` | Build not re-linked; container reused |
| H2-A02 | Firmware-matched fixtures | **PASS** | Snap+PPF digests; make_matched_snap provenance | Snap post-main |
| H2-A03 | Timer dependency inventory | **PASS** | `TIMER_DEPENDENCY_INVENTORY.tsv` | Stock timers out of scope |
| H2-A04 | Counter rollover mechanism qualified | **PASS** | `ROLLOVER_MECHANISM.md` | Controlled near-wrap, not 49-day HW |
| H2-A05 | Ownership invalidation characterized | **PASS** | Matrix H2-02..10; analysis md | Same |
| H2-A06 | Persistent allocation ownership measured | **PASS** | `PERSISTENT_ALLOCATION_INVENTORY.tsv` | Reachability via CFW roots + chunk walk |
| H2-A07 | Replacement allocation assessed | **PASS** | H2-12/14 | — |
| H2-A08 | Active snapshot/preview assessed | **PASS** | H2-06/07 | Magic-scan harness caveat |
| H2-A09 | Recovery-lock lifecycle assessed | **PASS** | H2-09; recovery md | Unlock defect demonstrated via chain() |
| H2-A10 | Interrupt-side behavior assessed | **PARTIAL** | Predicate probes | No authentic IRQ preemption capture |
| H2-A11 | Repeated rollover assessed | **PASS** | H2-14 TSV; 4 cycles | Stopped while free≫8 KB |
| H2-A12 | Leakage quantified/bounded | **PASS** | 6 560 B full chain; ~6.5 KB mean | Estimate for long uptime labeled |
| H2-A13 | Startup/runtime separation evaluated | **PASS** | Separation md | Bypass resets not HW-proven |
| H2-A14 | Specific corrective proposal assessed | **PASS** | `CORRECTIVE_PROPOSAL.md` | Not implemented |
| H2-A15 | Firmware implementation unchanged | **PASS** | No CFW source edits; PPF hash unchanged | — |
| H2-A16 | Independent deployment blockers preserved | **PASS** | Blockers md | — |

## Scenario matrix summary

| ID | Result |
|---|---|
| H2-01 | PASS |
| H2-02 | PASS |
| H2-03 | PASS |
| H2-04 | PASS |
| H2-05 | PASS |
| H2-06 | PASS |
| H2-07 | PASS |
| H2-08 | PASS (confirm raise weak in this run) |
| H2-09 | PASS (recovery unlock defect recorded) |
| H2-10 | PASS |
| H2-11 | PARTIAL |
| H2-12 | PASS |
| H2-13 | PASS |
| H2-14 | PASS |
| H2-15 | PASS |
