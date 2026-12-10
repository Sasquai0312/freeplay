# A0 host-only audio → MIDI proof

Isolated from production firmware. Does not link into the CFW image.

## Reproduce

```bash
cd /agent/repos/freeplay
python3 research/audio_lab_a0/host/run_host_tests.py
```

That script:

1. Writes synthetic WAV fixtures under `fixtures/` (regenerated each run).
2. Compiles `a0_audio_midi.c` with `gcc -O2 -lm`.
3. Runs every fixture and writes `results/summary.json` and `results/summary.txt`.

Manual single file:

```bash
gcc -O2 -std=c11 -o research/audio_lab_a0/host/a0_audio_midi \
  research/audio_lab_a0/host/a0_audio_midi.c -lm
./research/audio_lab_a0/host/a0_audio_midi \
  research/audio_lab_a0/host/fixtures/sine_a4_44100.wav 120 16
```

## What it proves

- Bounded 16-bit PCM WAV read (mono or stereo downmix).
- Energy / absolute-threshold onset detection.
- YIN-style monophonic pitch with confidence.
- Note segmentation and energy→velocity.
- Mapping into Genesis-like events (`tick` multiples of 480, `note`, `velocity`, `duration`) at a chosen BPM and 16/32/64-step length.

## What it does not prove

- On-device runtime, stack, heap, or watchdog behavior.
- Accuracy on commercial sample libraries or noisy field recordings.
- Polyphonic or chord transcription.
- Native Apply / preview integration.
