# EVIDENCE_INDEX — A2J-H1G3A

## Decision

`A2JH1G3A_STARTUP_FUNCTIONAL_REGRESSION_PARTIAL`

## Key evidence

| File | Role |
|---|---|
| `evidence/paired_snap_matrix.json` | Snap/image boot matrix |
| `evidence/paired_generate.json` | Base vs corr Generate parity |
| `evidence/fixture_fixups.json` | s16 apply + wiped GAR |
| `evidence/startup_preservation.json` | Startup correction still holds |
| `evidence/emu_slice.log` | 43/43 |
| `evidence/ppf_hashes.txt` | Image hashes |
| `FUNCTIONAL_REGRESSION_RESULTS.tsv` | G3A01–G3A19 |

## Repro

```bash
# Matched snap (example)
python3 research/audio_lab_a2jh1g3a/tools/make_matched_snap.py \
  --work /tmp/a2jh1g3a-ui-corr \
  --ppf /tmp/a2jh1g3-corr/PlayPlus_FreePlay_01.ppf \
  --map /tmp/a2jh1g3-corr/link.map \
  --gar s64.gar

A2JH1G3A_WORK=/tmp/a2jh1g3a-ui-corr \
  python3 research/audio_lab_a2jh1g3a/tools/a2jh1g3a_regression.py
```

## Limitations

- Snapshots are not physical hardware.
- Seven-lab sweep incomplete.
- No s32.gar; Mod suite blocked on missing functions.tsv.
