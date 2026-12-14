# Baseline provenance

A2J-H1G characterizes warm-reset and persistent Genesis state on the unchanged A2J-H1D image. It does not link a correction, allocator patch, or reset-hook change.

| Item | Value |
|---|---|
| A2J-H1D | `392251e36e8d17dd97da2b5156f43aac0cfd2d1e` |
| A2J-H1E | `fc10ef71b36da0889fb6e9ec4b2806366d109b85` |
| A2J-H1F | `d92d3a225c8e3ae55ce56f0f5a4d2025d7a58d62` |
| A2J-H1F1 | `64b07a1918f7f67dfd5f1f17fa01a1ba83cb2b7e` |
| Accepted decision | `A2JH1F1_SECONDARY_PROJECT_CALLER_LIFECYCLE_SUPPORTED` |
| Recorded disposition | `STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED` |
| Preserved decisions | `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED`, `HYBRID_RHYTHM_SNAPSHOT_PROTOTYPE_APPROVED` |
| This branch | `cursor/audio-lab-a2jh1g-warm-reset-lifecycle-3a35` |
| Parent branch | `cursor/audio-lab-a2jh1f1-secondary-project-caller-3a35` |

```bash
C2A_KEEP_PPF=1 STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf \
  G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh1/tools/a2jh1_build.sh \
  /tmp/a2jh1g-wt /tmp/a2jh1g-out
```

Relink finished `2026-12-14T20:52:13Z` (1:52 PM America/Phoenix). Clang 18.1.3. Build exit 0. Provenance `repo_head` is A2J-H1F1 `64b07a1`. Stock SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`.

| Artifact | SHA-256 |
|---|---|
| `genesis_ui.c` | `f326e673be64fb46c0d0fb8b5a1381c485101a1d8e470371913c941abd985400` |
| `genesis_audio.c` | `12fa68e873615b2aea01baf8bc4b3405ecafda4f0fbe5adc20fdd680e87bdcbf` |
| `snapshot_load.c` | `1f53506d10fa75f4531bdae3e7be75c79f19571ecc6d622825b4f2da71fd2772` |
| Link report | `0d48287b45c625e321c2d4ee865a78de9d6f6d1e051b045f09d73b7267f765b0` |
| Container | `3840fb65d8532c4ae0740f0d2310cd7480b196f4bd584c5979b0e758e25e08cb` |
| Link map | `b23c3ecb75fd9d607d044648d4ce9483d4908a5f4b0fd266719d237d3a358054` |
| `RESET_EXECUTION_TRACE.tsv` | `c6efa4940e2550d66876000ebbc8544bf4b195eeb711219cea775b462f6ef130` |
| `evidence/early_window.json` | `0e4dbb9977ba0b70392bdad777d78390730166ceadd7211ce8271af4bd6def36` |
| `evidence/reset_execution_trace.tsv` | `de50fb1cd86831c9a64b24885769ea33e89e54cce3f2df0486ab61168929468d` |
| `evidence/reset_traces.json` | `0763ce9288f11d4d9f65dc3f14d494bb4090618a81423c7ae924fd7785b6f3cd` |

Extension span 62,856. Maximum 63,488. Feature margin 632. Protected reserve 2,048. Persistent session 84. Native FIL payload 592. Native FIL chunk 600.

The container matches the frozen A2J-H1D image. It was removed after the traces and is not committed. No implementation byte changed.

Obsolete PCM-session sizes from A2G–A2JA (1,256-byte analysis session) are not current hybrid measurements. The hybrid session is 84 bytes. The warm-reset detector and `cfw_ram` placement are unchanged from that earlier research.
