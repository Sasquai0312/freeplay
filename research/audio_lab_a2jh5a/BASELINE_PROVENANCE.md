# A2J-H5A baseline provenance

## Authorization tokens accepted / preserved

- Accepted: `A2JH5_INTEGRATED_OFFLINE_ACCEPTANCE_PARTIAL`
- Preserved: `A2JH4_ERROR_INPUT_CORRECTION_OFFLINE_VALIDATED`, `A2JH1G3_STARTUP_OWNERSHIP_CORRECTION_OFFLINE_VALIDATED`, `A2JH2A_ROLLOVER_OWNERSHIP_CORRECTION_OFFLINE_VALIDATED`, `A2JH3_STORAGE_LIFETIME_OFFLINE_SUPPORTED`, `STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED`, `RESET_HANDLER_BYPASS_RESIDUAL_DEFERRED_NOT_WAIVED`, `STOCK_STORAGE_COMPLETION_RESIDUAL_DEFERRED_NOT_WAIVED`, `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED`, `HYBRID_RHYTHM_SNAPSHOT_PROTOTYPE_APPROVED`
- P2 remains BLOCKED. No firmware changes. No deployment-residual assessment.

## Git / PR provenance

| Item | Value |
|---|---|
| A2J-H4 tip | `dd80db2d8fc34abb39b4d0d6ba02bed16dea3415` |
| A2J-H5 tip / parent | `28f86c1c0808f44cc7f18174239871e4c508987e` (PR #27) |
| H5A branch | `cursor/audio-lab-a2jh5a-acceptance-gap-closure-3a35` |
| Frozen H4 PPF SHA-256 | `6042e06212d80a15fea20c40223542da7511d856307c3ed6e85b68cfb99c5524` |

## Frozen resource baseline (inherited, unchanged image)

| Metric | Value |
|---|---|
| Extension span | 62,856 bytes |
| Max extension | 63,488 bytes |
| Feature margin | 632 bytes |
| Cave usage | 15,930 bytes |
| Remaining cave | 454 bytes |
| Protected reserve | 2,048 bytes |
| Persistent CFW | 256 bytes |
| Audio session / chunk | 84 / 92 bytes |
| Native FIL / chunk | 592 / 600 bytes |
| tbb/tbh | 0 / 0 |
| Unexpected stock diffs | 0 |

H5 effective-source manifest preserved under `research/audio_lab_a2jh5/EFFECTIVE_SOURCE_MANIFEST.tsv`. No corrective firmware candidate created.
