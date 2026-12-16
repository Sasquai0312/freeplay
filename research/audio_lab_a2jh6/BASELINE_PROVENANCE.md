# A2J-H6 baseline and scope

PlayPlus 1.3.0, Genesis hybrid GAR1 Audio Lab. The owner-authorized H6 scope covers H5B preservation and evidence assessment. H6 introduces no device execution, instrumentation, firmware edits, new link, candidate, new hooks or changed limits. The installed baseline remains owner-reported `1.3.0-FreePlay0.2g` [O32]. The running device was not queried.

| Boundary | Identifier |
|---|---|
| H5A, [PR #28](https://github.com/Sasquai0312/freeplay/pull/28) | `0091111299f2f88efc744ed0d4ae8fe5ed4cf343` |
| H5B, [draft PR #29](https://github.com/Sasquai0312/freeplay/pull/29) | `521c339dbc28e4ac5fc234515cf01f2c1e4e73c4` |
| H6 branch from H5B | `codex/audio-lab-a2jh6-deployment-residual-assessment` |
| Historical H4 source commit [S05] | `dd80db2d8fc34abb39b4d0d6ba02bed16dea3415` |
| Effective build base [S01, S34] | Detached G6D `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c` plus documented overlays |
| Frozen H4 image | `6042e06212d80a15fea20c40223542da7511d856307c3ed6e85b68cfb99c5524` |
| Stock image | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |

The H5B preflight record and H6 local rehashes agree [S01, S36, S39]. H6 found no material contradiction requiring any accepted investigation to reopen. Historical pre-correction traces retain their original image scope. H5B evidence is pinned before H6 content. See [the index](EVIDENCE_INDEX.md) for the evidence notation.

## Accepted decisions preserved under H6 §1

- `A2JH5B_INTEGRATED_OFFLINE_ACCEPTANCE_VALIDATED`
- `A2JH4_ERROR_INPUT_CORRECTION_OFFLINE_VALIDATED`
- `A2JH1G3_STARTUP_OWNERSHIP_CORRECTION_OFFLINE_VALIDATED`
- `A2JH2A_ROLLOVER_OWNERSHIP_CORRECTION_OFFLINE_VALIDATED`
- `A2JH3_STORAGE_LIFETIME_OFFLINE_SUPPORTED`
- `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED`
- `HYBRID_RHYTHM_SNAPSHOT_PROTOTYPE_APPROVED`
- `STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED`
- `RESET_HANDLER_BYPASS_RESIDUAL_DEFERRED_NOT_WAIVED`
- `STOCK_STORAGE_COMPLETION_RESIDUAL_DEFERRED_NOT_WAIVED`

P2 remains BLOCKED. A2J-S1/B/C remain unauthorized. No earlier PR was merged or rewritten.
