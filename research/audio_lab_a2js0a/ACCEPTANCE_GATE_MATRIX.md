# Acceptance gates

| Gate | Result | Why |
|---|---|---|
| SOA1 Voice pointer lifecycle | PARTIAL | The 128-frame loop reads PCM and one exit clears `RD_ACTIVE`. The note-on store and pointer retirement were not isolated. No new execution |
| SOA2 SDRAM ownership | PASS | The bump, its reset, the object at `0x20004d10`, and the snapshot invariant are established. Characterization, not a closed lifetime proof under every caller |
| SOA3 Release and reuse | PARTIAL | No per-block free. Reset's only direct caller is boot. No snapshot rewinds. Delete and project load were not paired with a cursor read |
| SOA4 Edit lock | PASS | Masks NVIC interrupt 0, nested, does not cover buffer lifetime or content, and is not held across analysis ticks |
| SOA5 Mutation paths | PARTIAL | Panel import and delete are excluded while `ST_RUN` by A2G. The voice loop is a reader. Project load and a destructive editor are NOT_TESTED |
| SOA6 Access validity | PASS | The requirements and the native assumptions are listed. An address in SDRAM is not treated as ownership |
| SOA7 Enforceable strategy | PARTIAL | The bump plus the existing UI ordering is the candidate. It is not closed |
| SOA8 Consistency | BLOCKED | No write watch. One read loop is not every store in the image |
| SOA9 Cancellation | PASS | SI10, historical. The load stays gated on `GA_RUN`. Not re-run |
| SOA10 Project lifecycle | PARTIAL | The dependency is the arena reset and the leave tick. The load was not executed |
| SOA11 Resources | PASS | Estimates are separated from the measured 63,284 / 204 / 2,048 / 1,256 / 1,264 figures. Nothing was linked |
| SOA12 Frozen baselines | PASS | Research files only. Image SHA unchanged |
| SOA13 Deployment blockers | PASS | Listed in `NEXT_PHASE_RECOMMENDATION.md`. The bump finding does not close them |

A recommendation does not need every gate. A deployment safety claim would need SOA8 and the remaining half of SOA3 and SOA10. Those are open, so there is no deployment safety claim.
