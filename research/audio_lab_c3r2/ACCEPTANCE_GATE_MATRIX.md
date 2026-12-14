# C3-R2 acceptance gates

| Gate | Requirement | Result | Evidence |
|---|---|---|---|
| C3R2-1 | Baseline provenance established | PASS | R0 container hash matches the historical A2J-A image. `BASELINE_PROVENANCE.md`. |
| C3R2-2 | Acquisition-specific code mapped | PASS | `ACQUISITION_CODE_OWNERSHIP.tsv`. Shared functions were split by the work they do. |
| C3R2-3 | Safety dependencies classified | PASS | `SAFETY_DEPENDENCY_CLASSIFICATION.md`. Destination, project, cancel, and recovery stay. |
| C3R2-4 | Subtraction candidates independently measured | PASS | R2 span 63,280. R3 span 63,176. R4 span 63,128. `SUBTRACTION_CANDIDATE_MATRIX.tsv`. |
| C3R2-5 | Replacement resource model linked | PASS | R5, R6, R7, and R7b linked. Containers shredded. |
| C3R2-6 | Net executable cost established | PASS | Smallest replacement is R7 at 63,744, which is 256 bytes over the 63,488 ceiling. The cost is known, and it does not fit. |
| C3R2-7 | WAV format alternatives assessed | PASS | General 63,912, envelope 63,892, canonical 63,744. `WAV_FORMAT_RESOURCE_COMPARISON.md`. No layout adopted. |
| C3R2-8 | Existing Genesis labs preserved | PASS | No lab branch was removed. Measurement edits live in the research tree and in discarded worktrees. |
| C3R2-9 | Required safety protections preserved | PASS | Destination hash, recovery, cancel, heap precheck, and the verifier file stay. R5 fails the unchanged verifier, which is the verifier doing its job. |
| C3R2-10 | Full executable reserve preserved | PASS | The 2,048-byte reserve and the 63,488 ceiling were not moved. Images that cross the ceiling were shredded. |
| C3R2-11 | Regression limitations documented | PASS | `REGRESSION_RESULTS.md`. New `check_code` on R5 failed with two numeric literals. Emulator, Apply, staleness, scale, seed, G5C-2, eighth-lab, allocation, and recovery suites were not re-run. |
| C3R2-12 | Remaining deployment blockers preserved | PASS | Listed in `NEXT_PHASE_RECOMMENDATION.md`. Capacity does not clear them. |

No gate is BLOCKED. C3R2-6 passes because the net cost was measured. The measured cost is over the ceiling, which is the capacity decision, not a failed measurement.
