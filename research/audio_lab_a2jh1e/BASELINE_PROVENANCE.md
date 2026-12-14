# Baseline provenance

A2J-H1E reproduces the A2J-H1D image and does not link a correction.

| Item | Value |
|---|---|
| A2J-H1B | `b4b9b31802dfa09f4403c15767a603ea0aa79a62` |
| A2J-H1C | `1245b7a146c381610deca9af1ff640d7a7ba7250` |
| A2J-H1D | `392251e36e8d17dd97da2b5156f43aac0cfd2d1e` |
| Accepted decision | `A2JH1D_FILE_ALLOCATION_PREFLIGHT_OFFLINE_VALIDATED` |
| Preserved decisions | `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED`, `HYBRID_RHYTHM_SNAPSHOT_PROTOTYPE_APPROVED` |
| This branch | `cursor/audio-lab-a2jh1e-allocator-concurrency-3a35` |

```bash
C2A_KEEP_PPF=1 STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf \
  G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh1/tools/a2jh1_build.sh \
  /tmp/a2jh1e-wt /tmp/a2jh1e-out
```

Relink finished `2026-12-14T08:19:49Z` (1:19 AM America/Phoenix). Clang 18.1.3. Build exit 0. Provenance `repo_head` is the A2J-H1D commit. `verify.py` SHA-256 `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`. Stock SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`.

| Artifact | SHA-256 |
|---|---|
| `genesis_ui.c` | `f326e673be64fb46c0d0fb8b5a1381c485101a1d8e470371913c941abd985400` |
| `genesis_audio.c` | `12fa68e873615b2aea01baf8bc4b3405ecafda4f0fbe5adc20fdd680e87bdcbf` |
| `snapshot_load.c` | `1f53506d10fa75f4531bdae3e7be75c79f19571ecc6d622825b4f2da71fd2772` |
| Link report | `0d48287b45c625e321c2d4ee865a78de9d6f6d1e051b045f09d73b7267f765b0` |
| Container | `3840fb65d8532c4ae0740f0d2310cd7480b196f4bd584c5979b0e758e25e08cb` |
| Link map | `b23c3ecb75fd9d607d044648d4ce9483d4908a5f4b0fd266719d237d3a358054` |

These match the A2J-H1D corrected container. Extension span 62,856. Margin 632. Reserve 2,048. Session 84. FIL payload 592, chunk request 600. Merged-object `tbb`/`tbh` count 0.

`check_code` on this relink reported 0 errors and 0 `tbb`/`tbh`. Log SHA-256 `dd66dce83e4438ab0350d61c83e1c1e7011758babfd22ad476d8cdf11dae2d73`. The container was shredded after the trace and is not committed.
