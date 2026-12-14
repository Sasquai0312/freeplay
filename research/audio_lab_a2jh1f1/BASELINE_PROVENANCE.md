# Baseline provenance

A2J-H1F1 identifies the direct project-initialization call at `0x60102b32`. It does not change the Audio Lab implementation, link a correction, or add a project hook.

| Item | Value |
|---|---|
| A2J-H1D | `392251e36e8d17dd97da2b5156f43aac0cfd2d1e` |
| A2J-H1E | `fc10ef71b36da0889fb6e9ec4b2806366d109b85` |
| A2J-H1F | `d92d3a225c8e3ae55ce56f0f5a4d2025d7a58d62` |
| Accepted decision | `A2JH1F_PROJECT_LIFECYCLE_OFFLINE_SUPPORTED` |
| Recorded disposition | `STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED` |
| Preserved decisions | `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED`, `HYBRID_RHYTHM_SNAPSHOT_PROTOTYPE_APPROVED` |
| This branch | `cursor/audio-lab-a2jh1f1-secondary-project-caller-3a35` |
| Parent branch | `cursor/audio-lab-a2jh1f-project-lifecycle-3a35` |

The observation image is an unchanged relink of the A2J-H1F tree:

```bash
C2A_KEEP_PPF=1 STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf \
  G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh1/tools/a2jh1_build.sh \
  /tmp/a2jh1f1-wt /tmp/a2jh1f1-out
```

Relink finished `2026-12-14T20:29:13Z` (1:29 PM America/Phoenix). Clang 18.1.3. Build exit 0. Provenance `repo_head` is the A2J-H1F commit. Stock image SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`. `verify.py` SHA-256 `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`.

| Artifact | SHA-256 |
|---|---|
| `genesis_ui.c` | `f326e673be64fb46c0d0fb8b5a1381c485101a1d8e470371913c941abd985400` |
| `genesis_audio.c` | `12fa68e873615b2aea01baf8bc4b3405ecafda4f0fbe5adc20fdd680e87bdcbf` |
| `snapshot_load.c` | `1f53506d10fa75f4531bdae3e7be75c79f19571ecc6d622825b4f2da71fd2772` |
| Link report | `0d48287b45c625e321c2d4ee865a78de9d6f6d1e051b045f09d73b7267f765b0` |
| Container | `3840fb65d8532c4ae0740f0d2310cd7480b196f4bd584c5979b0e758e25e08cb` |
| Link map | `b23c3ecb75fd9d607d044648d4ce9483d4908a5f4b0fd266719d237d3a358054` |
| Trace `evidence/caller.json` | `ae4a360ce57b4fa1ee5658d625e353176bc055a6fbe52288e3488faf966cdcac` |

The container matches the frozen A2J-H1D image. Extension span 62,856. Maximum span 63,488. Feature margin 632. Protected reserve 2,048. Persistent session 84. Native FIL request 592. Native allocation chunk 600. Merged-object `tbb`/`tbh` count 0.

`check_code` was not repeated. The container hash is the unchanged A2J-H1D image. The container was removed after the trace and is not committed.

A2J-H1F's project-load results stay as recorded. This phase did not repeat Gamma, Delta, Apply, confirmation, or recovery.
