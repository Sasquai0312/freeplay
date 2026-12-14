# BASELINE_PROVENANCE — A2J-H1G3

## Accepted / preserved

| Marker | Status |
|---|---|
| `A2JH1G2_STARTUP_INITIALIZATION_FEASIBILITY_SUPPORTED` | **Accepted** |
| `STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED` | Preserved |
| `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED` | Preserved |
| `HYBRID_RHYTHM_SNAPSHOT_PROTOTYPE_APPROVED` | Preserved |

## Pins

| Item | Value |
|---|---|
| Branch | `cursor/audio-lab-a2jh1g3-startup-ownership-correction-3a35` |
| A2J-H1G2 | `b661e39dc9abe183f6e345483083d1343fbdfe09` |
| A2J-H1G1 | `73e262bb57fe4f94180384061ac449b31e823f00` |
| A2J-H1G | `b88b8f66e35108a192029d665df8cc6778cd64a0` |
| A2J-H1D | `392251e36e8d17dd97da2b5156f43aac0cfd2d1e` |
| Stack parent | PR #20 |

## Unchanged baseline (before edit)

| Metric | Expected | Measured |
|---|---|---|
| PPF SHA-256 | `3840fb65…e25e08cb` | `3840fb65d8532c4ae0740f0d2310cd7480b196f4bd584c5979b0e758e25e08cb` |
| Extension span | 62,856 | 62,856 |
| Feature margin | 632 | 632 |
| Reserve | 2,048 | preserved |
| CFW region | 256 B | `0x20002700`..`0x200027ff` |
| Session | 84 B | unchanged |
| Compiler | clang 18.1.3 | recorded |
| `verify.py` | `30019d8d…` | match |

```bash
C2A_KEEP_PPF=1 STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh1/tools/a2jh1_build.sh /tmp/a2jh1g3-base-wt /tmp/a2jh1g3-base
```

## Gate HG3-A01

**PASS**
