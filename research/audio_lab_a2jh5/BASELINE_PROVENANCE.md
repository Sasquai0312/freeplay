# A2J-H5 baseline provenance

## Authorization tokens

| Token | Disposition |
|---|---|
| `A2JH4_ERROR_INPUT_CORRECTION_OFFLINE_VALIDATED` | **Accepted** |
| `A2JH1G3_STARTUP_OWNERSHIP_CORRECTION_OFFLINE_VALIDATED` | Preserved |
| `A2JH2A_ROLLOVER_OWNERSHIP_CORRECTION_OFFLINE_VALIDATED` | Preserved |
| `A2JH3_STORAGE_LIFETIME_OFFLINE_SUPPORTED` | Preserved |
| `STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED` | Preserved |
| `RESET_HANDLER_BYPASS_RESIDUAL_DEFERRED_NOT_WAIVED` | Preserved |
| `STOCK_STORAGE_COMPLETION_RESIDUAL_DEFERRED_NOT_WAIVED` | Preserved |
| `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED` | Preserved |
| `HYBRID_RHYTHM_SNAPSHOT_PROTOTYPE_APPROVED` | Preserved |

P2 remains **BLOCKED**. No firmware implementation changes under this phase.

## Historical commits

| Phase | Commit |
|---|---|
| A2J-H1D | `392251e36e8d17dd97da2b5156f43aac0cfd2d1e` |
| A2J-H1G3 | `5434e7608f31439552f6f8cbf1576fe793002483` |
| A2J-H1G3A | `736b174821b246c94720cd7f69e74cff16d80066` |
| A2J-H2A | `82a151aaaa6f6cda8113ff0718f3cfec21995869` |
| A2J-H3 (PR #25) | `f8d4813c65384bcd60dae00d6a41bca4a7dce289` |
| A2J-H4 (PR #26) | `dd80db2d8fc34abb39b4d0d6ba02bed16dea3415` |

## Frozen acceptance image

| Item | Value |
|---|---|
| Branch base | `cursor/audio-lab-a2jh4-error-input-isolation-3a35` @ `dd80db2…` |
| PPF SHA-256 | `6042e06212d80a15fea20c40223542da7511d856307c3ed6e85b68cfb99c5524` |
| Stock input | `PlayPlus_v1.3.0.ppf` `535a903d…` |
| Cave usage | 15,930 / 16,384 |
| Unexpected stock bytes | 0 |
| `emu_slice` | 43/43 |
| Staging path | `/tmp/a2jh5-frozen/` |

Exact H4 corrected container reproduced (byte-identical SHA-256). Effective source overlays are listed in `EFFECTIVE_SOURCE_MANIFEST.tsv` and `REPRODUCIBLE_BUILD.md`.
