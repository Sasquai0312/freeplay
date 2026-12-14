# Evidence index

Harness: `tools/a2jh1a_ui.py`

```
python3 -u research/audio_lab_a2jh1a/tools/a2jh1a_ui.py \
  /tmp/a2jh1a-out/PlayPlus_FreePlay_01.ppf <scenario>
```

Scenarios: `happy`, `fail`, `tempo`, `len16`, `len32`, `occupied`, `stale`, `recovery`, `alloc`.

The harness presses Generate (encoder click) and Apply (Bottom). It does not call `genesis_audio_load` or `genesis_audio_event_word`. Disk bytes come from the emulator card fill. That fill is not hardware.

| File | What it holds |
|---|---|
| `BASELINE_PROVENANCE.md` | Relink identity and the hashes that match A2J-H1 |
| `UI_EXECUTION_TRACE.tsv` | One row per harness step: state, file counts, events, destination |
| `PREVIEW_EVENT_READBACK.tsv` | Tick, note, velocity, duration for every captured preview event |
| `NATIVE_APPLY_READBACK.tsv` | Native step getters before and after Apply, and the staleness and recovery destinations |
| `MUSICAL_EQUIVALENCE_REPORT.md` | Gate math and the readback comparison |
| `REGENERATION_AND_FILE_ACCESS.md` | Which clicks open the file |
| `FAILED_LOAD_PREVIEW_INVALIDATION.md` | Failed loads, the retained preview flag, and Back |
| `DESTINATION_STALENESS_RESULTS.md` | Bottom after a destination change |
| `RECOVERY_LOCK_RESULTS.md` | Fail-4 restore and fail-7 lock |
| `GENESIS_AND_PROJECT_LIFECYCLE.md` | Exit, reentry, and the project-menu limitation |
| `ALLOCATION_FAILURE_RESULTS.md` | Heap-fits, session malloc-null, and `operator new` |
| `REGRESSION_RESULTS.md` | `check_code` and the suites that were not re-run |
| `RESOURCE_MEASUREMENTS.md` | Span, margin, reserve, session, FIL |
| `ACCEPTANCE_GATE_MATRIX.md` | HJA01–HJA17 |
| `REMAINING_DEPLOYMENT_BLOCKERS.md` | Open hardware and lifetime items |
| `NEXT_PHASE_RECOMMENDATION.md` | The single next action |
| `evidence/ui_rows.json` | Happy-path raw rows |
| `evidence/fail.json` | Corruption, mismatch, read, and close |
| `evidence/tempo.json` | Tempo 110, sensitivity 15, sample slot, Back |
| `evidence/len16.json` | 16-step Apply, exit, reentry |
| `evidence/len32.json` | 32-step Apply |
| `evidence/occupied.json` | Empty-only confirmation and Replace |
| `evidence/stale.json` | Preflight rejects |
| `evidence/recovery.json` | Lock |
| `evidence/alloc.json` | Corrected `r1` size injection |
| `evidence/alloc_r0_attempt.json` | First injection matched the wrong register and is not a null-malloc result |
| `evidence/check_code.txt` | `check_code_errors 0` |

## Fixture hashes

| Fixture | SHA-256 |
|---|---|
| `a2e_rhy_clean.wav` | `92d4097485b86b9af948a06f75d7984a5b59a143ba1ea385b8c68208262cc17b` |
| `s64.gar` sens 55, bpm_x10 1200, 64 steps | `6c69fcdf0e750c5f7ca6a7c6beeedc8096a2017163d46ff680d81e92b1e3d158` |
| `s32.gar` | `4e7281fd0888e2a7e0dadf2b0927620abe5fdf78e49eb42198c7304cf7a2bf62` |
| `s16.gar` | `3fd4e0063a60546431a9906bdfd3c6936c1b07a124ea1a573dee076527f1fe75` |
| `sens15.gar` | `dec7df8ade586a0e238ef075a2a0f33070e5d05578039201721b2913fdb32f26` |
| `bpm110.gar` | `697b9870df87387d39560d14513679807870379e262ccb75899ac8a22611a8f2` |

The records were produced by the A2J-H1 host exporter from that WAV. The clean 64-step record hash matches the A2J-H1 clean record.

## Limitations

- The card is an emulator image. `disk_read` is the HLE fill.
- Pattern readback is not a physical MIDI transmission.
- `operator new` on a failing size does not return. It was not patched.
- A failed load leaves `prev.valid` set until Back.
- File > Open Project was not reached.
- The container hash is recorded. The container itself is not retained in the repository.
