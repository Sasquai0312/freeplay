# Acceptance gates

Research only. Unknown native mechanisms stay unknown.

| Gate | Status | Evidence |
|---|---|---|
| D01 Baseline and evidence reconciled | PASS | `BASELINE_PROVENANCE.md`, `EVIDENCE_RECONCILIATION.md`. A2J-A2 tip `f901a3434f498f3a5b77fdc9124d9b34c014de89`. Image digest cited, not rebuilt. |
| D02 PCM ownership and lifetime mapped | PARTIAL | `PCM_OWNERSHIP_AND_LIFETIME.md`, `PCM_POINTER_ACCESS_MAP.tsv`. Audio Lab’s loads are mapped. The SDRAM owner, the free path, and the sample voice are unknown. |
| D03 Acquisition and cancellation model | PASS | `ACQUISITION_EXECUTION_MODEL.md`, `CANCELLATION_DEPENDENCY_AUDIT.md`. PCM loads are confined to `GA_RUN`. Stored pointers after cancel are not loads. Voice release is not claimed. |
| D04 Allocator concurrency assessed | PASS | `ALLOCATOR_CONCURRENCY_DEPENDENCIES.md`. The device gate stays blocked. The DTCM race is not the SDRAM race. |
| D05 Reset and persistent state | PASS | `RESET_AND_PERSISTENT_STATE_DEPENDENCIES.md`. Early warm reset remains a residual. The earliest safe publish point is after a clearing `cfw_ram_check`. |
| D06 Alternatives evaluated | PASS | `ARCHITECTURE_COMPARISON.md`, `SNAPSHOT_SEMANTICS_PROPOSAL.md`. No design was adopted. |
| D07 Dependency graph | PASS | `DEPLOYMENT_DEPENDENCY_GRAPH.md`, `DEPLOYMENT_DEPENDENCIES.tsv`. |
| D08 Regression limits recorded | PASS | `REGRESSION_FIXTURE_REQUIREMENTS.md`. 257/258 and 9/9 stay separate. 263/263 and 49/49 were not re-validated. |
| D09 Resource feasibility | PASS | `RESOURCE_FEASIBILITY.md`. Measured margin 204. New footprints are estimates. |
| D10 Roadmap | PASS | `REVISED_DEPLOYMENT_ROADMAP.md`. |
| D11 Frozen baselines preserved | PASS | No firmware, no patch to Genesis, no verifier edit, no reserve edit. |

D02 is PARTIAL because the map contains explicit unknowns. That does not leave the audit unfinished. The unknowns are the reason the next implementation is not authorized.

Primary decision: `A2JD0_DEPENDENCY_AUDIT_COMPLETE`.
