# Genesis Audio Lab — Phase A2A

Native acquisition research + isolated Thumb compile spike. **No production CFW link, Apply, UI, or flash.**

Primary decision: **`NATIVE_AUDIO_ACQUISITION_SUPPORTED`** (see `A2A_IMPLEMENTATION_REPORT.md`).

## Reproduce

```bash
cd research/audio_lab_a2a
make a1-frozen   # frozen A1 + Genesis host tests
make test        # layout/host acquisition adapter tests
make thumb       # isolated Thumb objects for A1 core
python3 tools/vdev_pool_pcm_probe.py  # exits 2 without PPF/unicorn
```

## Key outputs

- Reports: `A2A_IMPLEMENTATION_REPORT.md` and siblings listed in that file §N
- `results/thumb_sizes.txt`, `results/a1_frozen_eval_report.json`, `results/vdev_probe_status.txt`
