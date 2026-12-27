# GNI-2A3 actual generator placement and workspace qualification

Decision: `GNI2A3_GENERATOR_PLACEMENT_SUPPORTED`

The seven Genesis lab engines were measured as real Thumb objects and linked into the qualified font pools. The native Euclidean Fill path now calls the validated `gen_rhythm_euclidean` function from the pool. Rotation stays 0. The established Fill workflow, undo, destination checks, and `cfw_ext_ok()` guard are unchanged. No persistent Genesis state was added. `fill_to` stayed `0x23000`.

This is offline qualification. It is not hardware qualification. GNI-2B remains unauthorized.

## Baseline

- Accepted result: `GNI2A2_FONT_POOL_INTEGRATION_SUPPORTED`
- GNI-2A2 commit: `deca4e707b25f01d8e810d67238f6035e2f61076`
- Target: Polyend Play+ 1.3.0
- Validated rhythm source blob: `9e27ae5c34cbbd43c9c5abe5b960d2e976ec93ef`
- Validated `genesis.h` blob: `d81ced993b2e4f658e29297d08f25b9fe0d14419`

## Reports

| Deliverable | File |
|---|---|
| Per-generator executable and working-memory budget | `budget.md` |
| Actual font-pool placement map | `placement.md` |
| Link maps | `maps/` |
| Genesis workspace ownership proposal | `workspace.md` |
| Generator compatibility and regression results | `regression.md` |
| Recommended GNI-2B integration order | `risks.md` |

## What changed

Play+ compiles the byte-identical Genesis rhythm source as a pool object and defines `CFW_GENESIS_EUCLID`. Euclidean Fill builds one `gen_rhythm` on the stack and applies that mask through the existing step writer. Play 1.6.0 and K66 still call `cfw_euclid_hit`.

The other six labs were linked only in throwaway images under `/tmp`. They are not in the candidate.

Stop for owner review. Do not start GNI-2B from this report.
