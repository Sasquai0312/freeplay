# Acceptance gates

Primary decision: `A2JS0_NATIVE_ACQUISITION_LIFETIME_BLOCKED`

Architecture approval does not turn an unsupported native guarantee into a pass. S05 and S06 record the requirements. S07 records that the lifetime guarantee is not met.

| Gate | Result | Why |
|---|---|---|
| S01 Owner-approved snapshot contract recorded | PASS | `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED` is in `OWNER_ARCHITECTURAL_DECISION.md`. `A2JD0_DEPENDENCY_AUDIT_COMPLETE` is accepted. The current image is explicitly not that contract |
| S02 Snapshot lifecycle specified | PASS | `SNAPSHOT_STATE_TRANSITIONS.tsv` covers the owner table. Project invalidation is specified and marked not yet implementable. No persistent store |
| S03 Derived-data independence established | PASS | `vel[64]` plus captured scalars is sufficient for Generate and Regenerate. `ch0` and `ch1` are the native references that continue after `GA_DONE` and can be logically retired. Preview and destination fields are on the UI object |
| S04 PCM acquisition access paths mapped | PASS | `PCM_ACQUISITION_ACCESS_MAP.tsv` separates Audio Lab loads from the voice path. The voice alias is source. The stock sample-block load was not disassembled again |
| S05 Required source lifetime guarantees identified | PASS | The frames named at begin must stay mapped through the last load. Pointer equality is not that guarantee. Identified in `ACQUISITION_CONSISTENCY_REQUIREMENTS.md`. Not met |
| S06 Acquisition consistency requirements established | PASS | A valid transcription is one stable buffer for the whole run. Mixed chunks must not publish. No mechanism was adopted |
| S07 Native ownership or enforceable acquisition mechanism assessed | PARTIAL | The `ST_RUN` input swallow is a real UI boundary against stock menu import, delete, and project UI. The voice can hold the same address during the load, and the free path is untraced. The envelope is not a guarantee |
| S08 Cancellation and publication ordering assessed | PASS | Publication is the same tick that sees `GA_DONE`, before the tick returns. A cancel between ticks does not publish. Cancel does not release voice references. The recommended flag has to outlive `GA_IDLE` |
| S09 Project transition requirements assessed | PARTIAL | Required behavior is specified. The leave tick covers exits that fail the view check. A load that skips that check was not executed. The missing piece is a project-open gesture, not a new theory |
| S10 Generate, Regenerate, and Apply contracts specified | PASS | Separate checks. Content-identity pool re-reads are named and not removed. Destination and recovery checks stay |
| S11 Snapshot regression expectations documented | PASS | `SNAPSHOT_REGRESSION_SPECIFICATION.tsv`. Historical PCM failures stay FAIL. New rows are expectations, and this phase executed none of them |
| S12 Resource feasibility assessed | PASS | No extra heap for the snapshot. Code-size recovery is unmeasured. Margin stays 204. No link |
| S13 Remaining deployment blockers preserved | PASS | Listed in `NEXT_PHASE_RECOMMENDATION.md`. The snapshot decision does not close them. Playback coexistence is the one that touches acquisition, through the voice alias |
| S14 Frozen implementation baselines unchanged | PASS | Documents only, on `cursor/audio-lab-a2js0-snapshot-acquisition-3a35`, parent `3547cef3937087740a93a7d1748edc7057ae768d` |

`A2JS0_SNAPSHOT_ACQUISITION_CONTRACT_SUPPORTED` is not the result. The product contract is written. The read that would fill a snapshot is not yet safe.
