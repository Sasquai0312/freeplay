# Baseline provenance

A2J-H1F reproduces the A2J-H1D image. It does not link a correction, an allocator patch, or a project hook.

| Item | Value |
|---|---|
| A2J-H1D | `392251e36e8d17dd97da2b5156f43aac0cfd2d1e` |
| A2J-H1E | `fc10ef71b36da0889fb6e9ec4b2806366d109b85` |
| A2J-S0C project-load research | `d36b18af648ccefa0f29075de1436fb11a9cb490` |
| Accepted decision | `A2JH1E_EXECUTION_CONTEXT_PARTIAL` |
| Recorded disposition | `STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED` |
| Preserved decisions | `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED`, `HYBRID_RHYTHM_SNAPSHOT_PROTOTYPE_APPROVED` |
| This branch | `cursor/audio-lab-a2jh1f-project-lifecycle-3a35` |

```bash
C2A_KEEP_PPF=1 STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf \
  G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh1/tools/a2jh1_build.sh \
  /tmp/a2jh1f-wt /tmp/a2jh1f-out
```

Relink finished `2026-12-14T19:28:53Z` (12:28 PM America/Phoenix). Clang 18.1.3. Build exit 0. Provenance `repo_head` is the A2J-H1E commit, which did not change the prototype sources. `verify.py` SHA-256 `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`. Stock SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`.

| Artifact | SHA-256 |
|---|---|
| `genesis_ui.c` | `f326e673be64fb46c0d0fb8b5a1381c485101a1d8e470371913c941abd985400` |
| `genesis_audio.c` | `12fa68e873615b2aea01baf8bc4b3405ecafda4f0fbe5adc20fdd680e87bdcbf` |
| `snapshot_load.c` | `1f53506d10fa75f4531bdae3e7be75c79f19571ecc6d622825b4f2da71fd2772` |
| Link report | `0d48287b45c625e321c2d4ee865a78de9d6f6d1e051b045f09d73b7267f765b0` |
| Container | `3840fb65d8532c4ae0740f0d2310cd7480b196f4bd584c5979b0e758e25e08cb` |
| Link map | `b23c3ecb75fd9d607d044648d4ce9483d4908a5f4b0fd266719d237d3a358054` |

The container matches the frozen A2J-H1D image. Extension span 62,856. Maximum span 63,488. Feature margin 632. Protected reserve 2,048. Persistent session 84. Native FIL request 592. Native allocation chunk 600. Merged-object `tbb`/`tbh` count 0.

`check_code` was not repeated. The container hash is the A2J-H1E relink, which reported 0 errors. No byte of the implementation changed in this phase. The container is not committed.
