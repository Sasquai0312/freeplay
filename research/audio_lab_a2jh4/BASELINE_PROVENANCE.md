# A2J-H4 baseline provenance

## Authorization tokens

| Token | Role |
|---|---|
| `A2JH3_STORAGE_LIFETIME_OFFLINE_SUPPORTED` | Accepted |
| `A2JH1G3_STARTUP_OWNERSHIP_CORRECTION_OFFLINE_VALIDATED` | Preserved |
| `A2JH2A_ROLLOVER_OWNERSHIP_CORRECTION_OFFLINE_VALIDATED` | Preserved |
| `STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED` | Preserved |
| `RESET_HANDLER_BYPASS_RESIDUAL_DEFERRED_NOT_WAIVED` | Preserved |
| `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED` | Preserved |
| `HYBRID_RHYTHM_SNAPSHOT_PROTOTYPE_APPROVED` | Preserved |
| `STOCK_STORAGE_COMPLETION_RESIDUAL_DEFERRED_NOT_WAIVED` | **Recorded this phase** |

P2 remains BLOCKED. No stock storage correction, allocator modification, or hardware execution.

## Git / container

| Label | Value |
|---|---|
| A2J-H2A | `82a151aaaa6f6cda8113ff0718f3cfec21995869` |
| A2J-H3 (PR #25 head) | `f8d4813c65384bcd60dae00d6a41bca4a7dce289` |
| Branch | `cursor/audio-lab-a2jh4-error-input-isolation-3a35` |
| Unchanged H2A PPF (pre-correction) | `3fe9405180ccee66ad6c38350112c0c4d6f07780322e00bb7ec221f833c2fef3` |
| Corrected H4 PPF | `6042e06212d80a15fea20c40223542da7511d856307c3ed6e85b68cfb99c5524` |

## Resource baseline (measured)

| Item | Pre (H2A/H3) | Post (H4) |
|---|---|---|
| Extension span | 62,856 | 62,856 |
| Cave usage | 15,930 | 15,930 |
| Cave remaining | 454 | 454 |
| Feature margin | 632 | 632 |
| Protected reserve | 2,048 | 2,048 |
| `tbb` / `tbh` | 0 / 0 | 0 / 0 |
| Verifier | 43/43 | 43/43 |

Exact cave/span deltas: **0 bytes** (Thumb insertion absorbed without growing the linked cave blob).
