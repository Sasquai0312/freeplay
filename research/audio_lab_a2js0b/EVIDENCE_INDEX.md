# Evidence index

| Item | Value |
|---|---|
| Decision | `A2JS0B_ACQUISITION_CONSISTENCY_PARTIAL` |
| Next action | Targeted project lifecycle research |
| Parent | `85e506f16dd8e4cabd0bf17734c70565bafe1e3b` |
| Stock PPF | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| Session image | `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` absent, not rebuilt |
| Report | `results/report.json` `f1a1cb120627f0c2021352874968f7c1adc59d34e2812a378eb69892ee50ea88` |
| Follow-up | `results/follow.json` `3a9b9907cd76eedace1bf96a05159c0f37a146c6d8436aeba08a32a013bb3ce0` |
| Fill | `results/fill.json` `b726f8530348a630a2ea9954eeef5ff506c104ec239e20564f9e925523e4e514` |
| Boot log | `results/bootlog.json` `49545d3329c8bd0bbe9ec2cc7e60a68c5d467d3e44c03a74bda3a178d21491b0` |
| Span | `0x804d900c`, 4096 bytes, SHA-256 `23ab465ea251756cf54279da7002ad0f35e84cb8ff1531bb4211b48e20061445` |
| Large boot alloc | size `0x1b25e74`, caller return site `0x600c9ecd`, at emulated 1901 ms |
| Reset | `0x600ab63c` from `0x600ad756`, emulated 32 ms, thread |

## Commands

From the repo root, stock image at `/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf`:

```
python3 research/audio_lab_a2js0b/tools/a2js0b_validate.py --out /tmp/a2js0b-run
python3 research/audio_lab_a2js0b/tools/a2js0b_follow.py
python3 research/audio_lab_a2js0b/tools/a2js0b_fill.py
python3 research/audio_lab_a2js0b/tools/a2js0b_bootlog.py
```

`a2js0b_validate.py` writes the boot snapshot used by the follow-up and the fill watch. The boot log uses its own card directory and does not depend on that snapshot.

## Limitations

Research scripts only. No production change, no link, no PPF, no packaging, no hardware, no flash, no allocator patch, no interrupt mask change, no edit-lock acquisition, no read of a pointer the pool had dropped.

AV8, AV10, and AV12–AV15 are unsupported. AV11 reached the project browser and did not load. AV9 did not resolve two voices. Playback coexistence is an emulator result for one span.

Pull request #1 remains the A2J-S0A research pull request. This branch has its own review record.
