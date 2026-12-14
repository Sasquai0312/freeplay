# BASELINE_PROVENANCE — A2J-H1G2

## Authorization markers (accepted / preserved)

| Marker | Status |
|---|---|
| `A2JH1G1_RESET_MARKER_OWNERSHIP_BLOCKED` | **Accepted** |
| `STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED` | Preserved |
| `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED` | Preserved |
| `HYBRID_RHYTHM_SNAPSHOT_PROTOTYPE_APPROVED` | Preserved |

## Git provenance

| Item | Value |
|---|---|
| Branch | `cursor/audio-lab-a2jh1g2-startup-initialization-feasibility-3a35` |
| Branch point / A2J-H1G1 | `73e262bb57fe4f94180384061ac449b31e823f00` |
| A2J-H1G | `b88b8f66e35108a192029d665df8cc6778cd64a0` |
| A2J-H1D | `392251e36e8d17dd97da2b5156f43aac0cfd2d1e` |
| Preferred stack parent | PR #19 (`cursor/audio-lab-a2jh1g1-reset-ownership-handshake-3a35`) |

## Frozen image

| Artifact | SHA-256 |
|---|---|
| Hybrid observation PPF (unchanged from H1D lineage) | `3840fb65d8532c4ae0740f0d2310cd7480b196f4bd584c5979b0e758e25e08cb` |
| Stock PlayPlus 1.3.0 PPF | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| Production `verify.py` (as linked this phase) | `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d` |

Unchanged reproduction command (observation only; no corrective link):

```bash
C2A_KEEP_PPF=1 STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh1/tools/a2jh1_build.sh /tmp/a2jh1g2-wt /tmp/a2jh1g2-out
# require: ppf_sha256 == 3840fb65…e25e08cb ; ext_span_bytes == 62856
# shred observation PPF after use
```

This phase reproduced `ppf_sha256 3840fb65…`, `ext_span_bytes 62856`, build exit 0. Observation PPF shredded after the startup-boundary trace.

## Resource baseline (unchanged)

| Quantity | Value |
|---|---|
| Extension span | 62,856 bytes |
| Maximum permitted span | 63,488 bytes |
| Feature margin | 632 bytes |
| Protected reserve | 2,048 bytes |
| CFW-owned persistent region | 256 bytes at `0x20002700`..`0x200027ff` |
| Audio Lab session | 84 bytes |
| Layout constant | `0xcf080100` (`CFW_RAM_VERSION` 8, size 256) |

## Scope of this phase

Bounded offline research only. No startup patch, reset hook, corrective linking, allocator change, peripheral write, verifier/linker/RAM-permission change, musical feature, packaging, flashing, or P2 / A2J-S1 / A2J-B / A2J-C work.

## Gate HG2-01

**PASS** — provenance pinned to H1G1 head and frozen container hash; implementation image unchanged.
