# Baseline provenance

A2J-H1G1 qualifies a reset-ownership handshake for the early warm-reset miss. No correction was linked: no safe independently resettable marker was established.

| Item | Value |
|---|---|
| A2J-H1D | `392251e36e8d17dd97da2b5156f43aac0cfd2d1e` |
| A2J-H1F1 | `64b07a1918f7f67dfd5f1f17fa01a1ba83cb2b7e` |
| A2J-H1G | `b88b8f66e35108a192029d665df8cc6778cd64a0` |
| Accepted decision | `A2JH1G_PERSISTENT_POINTER_DEFECT_ESTABLISHED` |
| Recorded disposition | `STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED` |
| Preserved decisions | `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED`, `HYBRID_RHYTHM_SNAPSHOT_PROTOTYPE_APPROVED` |
| This branch | `cursor/audio-lab-a2jh1g1-reset-ownership-handshake-3a35` |
| Parent branch | `cursor/audio-lab-a2jh1g-warm-reset-lifecycle-3a35` |

```bash
C2A_KEEP_PPF=1 STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf \
  G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh1/tools/a2jh1_build.sh \
  /tmp/a2jh1g1-wt /tmp/a2jh1g1-out
```

Relink finished `2026-12-14T22:23:54Z` (3:23 PM America/Phoenix). Clang 18.1.3. Build exit 0. Provenance `repo_head` is A2J-H1G `b88b8f6`. Stock SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`.

| Artifact | SHA-256 |
|---|---|
| `genesis_ui.c` | `f326e673be64fb46c0d0fb8b5a1381c485101a1d8e470371913c941abd985400` |
| `genesis_audio.c` | `12fa68e873615b2aea01baf8bc4b3405ecafda4f0fbe5adc20fdd680e87bdcbf` |
| `snapshot_load.c` | `1f53506d10fa75f4531bdae3e7be75c79f19571ecc6d622825b4f2da71fd2772` |
| Link report | `0d48287b45c625e321c2d4ee865a78de9d6f6d1e051b045f09d73b7267f765b0` |
| Container | `3840fb65d8532c4ae0740f0d2310cd7480b196f4bd584c5979b0e758e25e08cb` |
| Link map | `b23c3ecb75fd9d607d044648d4ce9483d4908a5f4b0fd266719d237d3a358054` |
| `evidence/defect_repro.json` | `5518627d6d376c1855f12c7d9122c8b30dd38f9d0ce8483674f1e7771c8fcd67` |
| `evidence/bss_prelude_access.json` | `07f7c0af71db0d8e8494190215918a23375b9a07450d22d470b403c770ed2438` |
| `evidence/bss_prelude_literals.json` | `b3e0656b2f743a02a5ef956430a29389831f0166cfafca48ddc60daa82051860` |

Extension span 62,856. Maximum 63,488. Feature margin 632. Protected reserve 2,048. Persistent session 84. Native FIL payload 592. Native FIL chunk 600. Merged-object `tbb`/`tbh` count 0.

The container matches the frozen A2J-H1D image. It was removed after the qualification traces and is not committed. No implementation byte changed.
