# Owner Diagnostic Procedure (Offline Research Only)

**Not for packaging, flashing, or production merge.**

## What this image is

Independent G6D Genesis + heap probe + panel line. No Audio Lab engine.

## Activation (intended device/emulator workflow)

1. Open Genesis on a MIDI track context.
2. Ensure CFG state.
3. Hold Shift, press Top.
4. Read the accent line near the bottom hints:
   - OK: `n<count> f<free_total> L<largest><Y|N>`
   - Fail-closed: `heap bad`
5. Record: validity, free total, largest, chunk count, Y/N for ≥1264 contiguous, any `heap bad`.
6. Press Back until Genesis exits; confirm normal UI.

## Interpretation

- **Y** means a free chunk ≥1264 was observed — **not** that Audio Lab allocation is safe.
- Diagnostic heap ≠ C2-A Audio Lab heap.
- Abort if `heap bad`, unstable behavior, or UI fails to restore after Back.

## Recovery / abort

1. Back out of Genesis.
2. Power-cycle / reload stock image if research build was ever staged (this phase does not authorize flash).
3. Do not package or distribute the research PPF.
4. Retain only hashes + logs from `research/audio_lab_p1asr/results/`.

## Reproduce offline build

```bash
P1ASR_KEEP_PPF=1 bash research/audio_lab_p1asr/tools/p1asr_build.sh present /tmp/p1asr-wt-pres /tmp/p1asr-out-pres
python3 research/audio_lab_p1asr/tools/p1asr_activation_vdev.py \
  /tmp/p1asr-out-pres/PlayPlus_FreePlay_01.ppf \
  --out research/audio_lab_p1asr/results/activation
```

Shred PPFs after digest unless explicitly retained for local emulator work.
