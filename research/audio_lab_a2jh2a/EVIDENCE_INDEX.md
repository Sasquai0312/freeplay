# A2J-H2A evidence index

## Decision

`A2JH2A_ROLLOVER_OWNERSHIP_CORRECTION_OFFLINE_VALIDATED`

## Commands

```bash
C2A_KEEP_PPF=1 bash research/audio_lab_a2jh2a/tools/a2jh2a_build.sh /tmp/a2jh2a-corr-wt /tmp/a2jh2a-corr
python3 research/audio_lab_a2jh1g3a/tools/make_matched_snap.py \
  --work /tmp/a2jh2a-corr-work --ppf /tmp/a2jh2a-corr/PlayPlus_FreePlay_01.ppf \
  --map /tmp/a2jh2a-corr/link.map --gar s64.gar
A2JH2A_WORK=/tmp/a2jh2a-corr-work python3 research/audio_lab_a2jh2a/tools/a2jh2a_regression.py
cd /tmp/a2jh2a-corr-wt && python3 cfw/tools/verify.py \
  cfw/targets/playplus-1.3.0/target.json /tmp/a2jh2a-corr/PlayPlus_FreePlay_01.ppf
```

## Hashes

- Baseline PPF: `23637235314dbb9afc3a85c0ed563961c8a69c64fd64abe23f6f7076981f6766`
- Corrected PPF: `3fe9405180ccee66ad6c38350112c0c4d6f07780322e00bb7ec221f833c2fef3`
- Snap: `889cdcef20aad5c137b1bb8da30340fb6e924f52f85fd7453d0c5e2be096a7ef`

## Implementation

- `cfw/src/screen.c` — Play+-gated ownership check
- `cfw/targets/playplus-1.3.0/target.h` — `CFW_STARTUP_OWNERSHIP`

## Next

Authorize storage-completion / DMA destination-lifetime research. Stop here.
