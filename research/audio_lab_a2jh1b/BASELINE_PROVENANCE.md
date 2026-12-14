# Baseline provenance

A2J-H1B starts from the A2J-H1A research tip and relinks that prototype before the preview correction.

| Item | Value |
|---|---|
| A2J-H1 commit | `163310b14d476bcebd70e71461b1b787b7175943` |
| A2J-H1A pull request | [#11](https://github.com/Sasquai0312/freeplay/pull/11) |
| A2J-H1A branch | `cursor/audio-lab-a2jh1a-ui-apply-validation-3a35` |
| A2J-H1A commit | `3ecf24f6c3450919bb0d525eff4da6b2a785e05b` |
| This branch | `cursor/audio-lab-a2jh1b-preview-lifecycle-3a35` |
| Accepted prior decision | `A2JH1A_HYBRID_UI_APPLY_PARTIAL` |
| Preserved decisions | `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED`, `HYBRID_RHYTHM_SNAPSHOT_PROTOTYPE_APPROVED` |

The GitHub head of pull request 11 is `3ecf24f6c3450919bb0d525eff4da6b2a785e05b`. That is the commit this branch was created from. Pull requests 1 through 11 were not modified.

## Unchanged prototype, relinked before the edit

Command, from the A2J-H1A commit, before `apply_candidate.py` was edited:

```bash
C2A_KEEP_PPF=1 STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf \
  G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh1/tools/a2jh1_build.sh \
  /tmp/a2jh1b-wt /tmp/a2jh1b-out
```

Relink finished `2026-12-14T04:28:07Z` (9:28 PM America/Phoenix, December 13, 2026). Clang and LLD 18.1.3. `verify.py` SHA-256 `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`. Stock image SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`.

| Artifact | SHA-256 |
|---|---|
| `genesis_ui.c` in the worktree | `acab2bd3be14b1de92d581fed0090d27b91921fffa19179707cc52dd2538e6e5` |
| `genesis_audio.c` | `12fa68e873615b2aea01baf8bc4b3405ecafda4f0fbe5adc20fdd680e87bdcbf` |
| `snapshot_load.c` | `9ed840d7c9845f1c582edfd62c9cf5c9a069aec43256e6c8d90d73cb596ac587` |
| Link report | `00a14d7c43949f401f5ee4ece17bd077129bfa054de7c9eb7c6c55184e26f7c8` |
| Container | `02af177b161c4813e0edb4d7a5816abad207048d3c363b4f9167366dc9f8b6e8` |
| Link map | `6375754f9f03748858a1fb3ec2ff79cc0641d0f679317959e5be5844d9275ee7` |

Those six hashes match the A2J-H1A prototype. Extension span 62,832 bytes. Merged-object `tbb`/`tbh` count 0. The container is a disposable emulator input. It is not a firmware package.

## Established resource baseline

| Quantity | Bytes |
|---|---|
| Extension span | 62,832 |
| Permitted span | 63,488 |
| Feature margin | 656 |
| Protected reserve | 2,048 |
| Persistent session | 84 (`movs r0, #0x54` in `genesis_audio_get`) |
| Native FIL allocation request | 592 |

Production `check_code` on the A2J-H1A image reported 0 errors. The allocator-failure and project-transition blockers stay open. This phase does not close them.

## Reference records

Host records reused from the A2J-H1A disposable card. SHA-256 of the 80-byte GAR1 bodies:

| Record | SHA-256 |
|---|---|
| `s64.gar` | `6c69fcdf0e750c5f7ca6a7c6beeedc8096a2017163d46ff680d81e92b1e3d158` |
| `s32.gar` | `4e7281fd0888e2a7e0dadf2b0927620abe5fdf78e49eb42198c7304cf7a2bf62` |
| `s16.gar` | `3fd4e0063a60546431a9906bdfd3c6936c1b07a124ea1a573dee076527f1fe75` |
| `sens15.gar` | `dec7df8ade586a0e238ef075a2a0f33070e5d05578039201721b2913fdb32f26` |
| `bpm110.gar` | `697b9870df87387d39560d14513679807870379e262ccb75899ac8a22611a8f2` |

Source wav used to export them, from the prior phase: `a2e_rhy_clean.wav`, SHA-256 `92d4097485b86b9af948a06f75d7984a5b59a143ba1ea385b8c68208262cc17b`. The exporter was not changed.
