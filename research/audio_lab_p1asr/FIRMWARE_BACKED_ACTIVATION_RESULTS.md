# P1AS-R Firmware-Backed Activation Results

## Command

```bash
python3 research/audio_lab_p1asr/tools/p1asr_activation_vdev.py \
  /tmp/p1asr-out-pres/PlayPlus_FreePlay_01.ppf \
  --out research/audio_lab_p1asr/results/activation \
  --g6d /tmp/freeplay-g6d
```

Image sha256: `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100`  
Harness: Shift+Top UI path (not a direct `genesis_heap_probe_run` call).

## Result

**14/14 PASS** (`results/activation/activation.json`)

| Check | Result |
|---|---|
| Genesis UI object | PASS `0x2004d670` |
| wmode Genesis | PASS |
| ST_CFG before trigger | PASS |
| diag_valid clear → set | PASS |
| diag magic `GHP1` | PASS |
| status OK | PASS |
| fits_need vs largest≥1264 | PASS (largest 54108) |
| Panel text in EVE log | PASS `n17 f57048 L54108Y` |
| No extension-LR malloc in capture phase | PASS |
| Repeated activation | PASS |
| Top without shift cycles lab | PASS |
| Back dismissal / leave Genesis | PASS |

## Captured snapshot (observation only)

| Field | Value |
|---|---|
| status | OK |
| free chunks | 17 |
| aggregate free | 57048 |
| largest | 54108 |
| fits 1264 | Y |

**Not** an allocator concurrency-safety guarantee. A suitable free block does not establish Audio Lab allocation safety.

## Cases covered in this harness

Valid heap, repeated activation, input bounce (Top without shift), dismissal, normal UI restoration, allocation audit on capture phase.

Additional synthetic invalid-heap / empty-list / fragmentation cases remain host-model covered; firmware injection of malformed metadata was not performed (restriction: no destructive heap testing).
