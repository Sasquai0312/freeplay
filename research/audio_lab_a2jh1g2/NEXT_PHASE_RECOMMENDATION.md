# NEXT_PHASE_RECOMMENDATION — A2J-H1G2

## Primary decision

`A2JH1G2_STARTUP_INITIALIZATION_FEASIBILITY_SUPPORTED`

## Immediate next action (exactly one)

**Authorize a separately scoped offline correction** that implements the Candidate B `kind: bl` wrap at `0x600303a0` (zero the existing 256-byte CFW region, then continue to `0x6015091c`), with the regression tests listed in `CORRECTIVE_PROPOSAL.md` — still without P2, without hardware flash, and without waiving `STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED` until those tests pass on the corrected image.

Do not implement that correction under this H1G2 authorization.

## Non-actions

- Do not reopen the writable-marker search.
- Do not start millis-rollover execution tests on the strength of this feasibility note alone.
- Do not treat synthetic traces as physical warm-reset sign-off.

Stop for owner review.
