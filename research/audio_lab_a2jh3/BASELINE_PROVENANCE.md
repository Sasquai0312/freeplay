# A2J-H3 baseline provenance

## Authorization tokens

| Token | Role |
|---|---|
| `A2JH2A_ROLLOVER_OWNERSHIP_CORRECTION_OFFLINE_VALIDATED` | Accepted this phase |
| `A2JH1G3_STARTUP_OWNERSHIP_CORRECTION_OFFLINE_VALIDATED` | Preserved |
| `STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED` | Preserved |
| `RESET_HANDLER_BYPASS_RESIDUAL_DEFERRED_NOT_WAIVED` | Preserved |
| `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED` | Preserved |
| `HYBRID_RHYTHM_SNAPSHOT_PROTOTYPE_APPROVED` | Preserved |

P2 remains BLOCKED. No firmware modification, corrective linking, storage-driver patch, DMA modification, or hardware execution was authorized or performed.

## Git / container baselines

| Label | Value |
|---|---|
| A2J-F0A | `30e29d7692a154841265f8e688a40e7fb7eccdcd` |
| A2J-H1D | `392251e36e8d17dd97da2b5156f43aac0cfd2d1e` |
| A2J-H1G3 | `5434e7608f31439552f6f8cbf1576fe793002483` |
| A2J-H2 | `1d3e7318edf8f3e791b97981b74731bc656df810` |
| A2J-H2A | `82a151aaaa6f6cda8113ff0718f3cfec21995869` |
| Corrected H2A PPF SHA-256 | `3fe9405180ccee66ad6c38350112c0c4d6f07780322e00bb7ec221f833c2fef3` |
| Branch | `cursor/audio-lab-a2jh3-storage-completion-dma-3a35` |
| Base | H2A tip (PR stack parent) |

## Resource baseline (unchanged)

| Item | Bytes |
|---|---|
| Extension span | 62,856 |
| Maximum permitted extension | 63,488 |
| Extension feature margin | 632 |
| Executable cave usage | 15,930 |
| Remaining cave capacity | 454 |
| Protected reserve | 2,048 |
| Persistent CFW region | 256 |
| Audio Lab session | 84 |
| Native file wrapper | 112 |
| Native FIL payload | 592 |
| Native FIL allocation chunk | 600 |
| GAR1 record | 80 |

No corrective candidate was linked. Firmware implementation is unchanged in this phase (research + harness only).

## Reproduction

```bash
# Matched valid snap (GAR before stage)
python3 research/audio_lab_a2jh1g3a/tools/make_matched_snap.py \
  --work /tmp/a2jh3-work \
  --ppf /path/to/PlayPlus_FreePlay_01.ppf \
  --map /path/to/link.map \
  --sd-src /tmp/a2jh1f-vplay/sd.img \
  --gar s64.gar --seconds 50

A2JH3_WORK=/tmp/a2jh3-work python3 research/audio_lab_a2jh3/tools/a2jh3_storage.py
# or resume helper after partial run:
python3 research/audio_lab_a2jh3/tools/a2jh3_storage_resume.py
```
