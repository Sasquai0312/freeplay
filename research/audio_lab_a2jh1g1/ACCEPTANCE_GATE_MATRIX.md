# Acceptance gates

Stopping condition **B**: no safe independently resettable marker.

| Gate | Result | Class | Evidence |
|---|---|---|---|
| HG1-01 Exact baseline | PASS | hash compare | Container `3840fb65…`, span 62,856 |
| HG1-02 Early-reset defect reproduced | PASS | synthetic_defect_repro | Short miss / long detect in `defect_repro.json` |
| HG1-03 Safe marker ownership | FAIL / BLOCKED | marker_audit | `RESET_MARKER_OWNERSHIP_AUDIT.md` |
| HG1-04 Persistent layout compatibility | PASS | layout review | Window full at 256; partner moot |
| HG1-05 Init/publication contract | PASS | design only | Contract written; not instantiated |
| HG1-06 Interrupt-side early access | PASS | audit | Dependency recorded; no code change |
| HG1-07 Minimal correction implemented | BLOCKED | prerequisite | Blocked by HG1-03 |
| HG1-08 Short-alive corrected | BLOCKED | prerequisite | No correction |
| HG1-09 Long-alive preserved | NOT_TESTED | blocked_before_correction | Detect path unreproduced as a post-fix gate; defect repro shows detect still works on baseline |
| HG1-10 Cold-start preserved | NOT_TESTED | blocked_before_correction | No correction that could break it |
| HG1-11 Repeated checks preserve owners | NOT_TESTED | blocked_before_correction | No correction |
| HG1-12 Prior-lifetime roots invalidated | FAIL | synthetic_defect_repro | Early miss still present on baseline |
| HG1-13 Musical functionality preserved | NOT_TESTED | blocked_before_correction | No correction |
| HG1-14 Production verifier | PASS | hash compare | Unchanged image; `check_code` not re-run |
| HG1-15 Full reserve preserved | PASS | measurements | Reserve 2,048; no link delta |
| HG1-16 Rollover separately tracked | PASS | inventory | `ROLLOVER_DEPENDENCY_STATUS.md` |
| HG1-17 Independent blockers preserved | PASS | preserved | `REMAINING_DEPLOYMENT_BLOCKERS.md` |
