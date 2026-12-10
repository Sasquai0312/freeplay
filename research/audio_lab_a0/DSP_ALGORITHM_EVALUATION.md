# DSP algorithm evaluation

Machine learning is not required for the initial path. All candidates below are classical, dependency-light, and suitable for freestanding C.

## Rhythm / onset

| Method | Complexity | Memory | Fixed-point | License | Suitability |
|---|---|---|---|---|---|
| Amplitude / energy envelope | O(N) | hop window | easy | public domain | **Recommended A1** |
| Energy flux onset | O(N) | prior hop energy | easy | PD | **Recommended A1** (host proof) |
| Spectral flux | O(N log N) per hop | FFT buffer | medium | PD | Later if energy fails on soft attacks |
| Adaptive thresholds | O(N) | running stats | easy | PD | Recommended with energy |
| Tempo / subdivision from IOIs | O(K²) small K | onset list | easy | PD | A1 optional |

Host proof implements energy + absolute threshold with 50 ms minimum separation (`host/a0_audio_midi.c`). Percussion bursts: multiple onsets. Silence: zero pitched notes.

## Monophonic pitch

| Method | Complexity | Memory | Notes |
|---|---|---|---|
| Autocorrelation | O(W²) per probe | window | Simple; octave errors common |
| **YIN** | O(W²) per probe | ~W floats | **Host proof**; good accuracy on sines/bass |
| MPM (McLeod) | O(W²) + peak parabolic | window | Strong alternative; more code |
| FFT peak | O(W log W) | FFT | Needs harmonic preference logic |
| Confidence / octave correction | O(1)–O(W) | tiny | Required before MIDI emit |
| Note smoothing / silence | O(K) | prior note | Required for phrase stability |

Host YIN (diff-normalized, ~45 ms window, 55–1200 Hz search) on synthetic fixtures:

| Fixture | Result |
|---|---|
| A4 440 Hz | midi 69, herr ~0.2% |
| C4 261.6 Hz @ 48 kHz | midi 60 |
| E2 bass 82.4 Hz | midi 40 |
| Harmonic A3 stack | midi 57 (fundamental) |
| Vibrato A4 | midi 69, herr ~2.3% |
| Short G4 50 ms | midi 67 |

Missed/false: noise fixture limited to ≤2 pitched notes by design; silence 0 notes.

**Firmware footprint estimate (UNKNOWN until compiled Thumb `-Oz`):** a chunked YIN + energy pair can be a few hundred to low thousands of bytes. Must be measured in A1 before claiming fit in the 2,212-byte budget.

## Groove

| Property | Method | Genesis mapping |
|---|---|---|
| Relative onset timing | onset frame deltas | ticks (sub-step possible before quantize) |
| Velocity | onset energy / peak | `gen_event.velocity` 1..127 |
| Swing | early/late vs grid | encode as tick offset or quantize option |
| Accent | local energy peaks | velocity |
| Microtiming | frame→tick | portable ticks; Apply requires multiples of `ticks_per_step` today |

Groove extraction is **algorithmically supported** on host logic; **on-device unverified**. Unquantized microtiming cannot be Applied through the current native adapter (`GEN_MIDI_ERR_TIMING` / `GEN_MIDI_CAP_MICROTIMING` off — see `NATIVE_MIDI_COMPATIBILITY.md`); A1 should quantize onsets and keep groove offsets as preview-only metadata.

## Future chord / polyphony

| Method | A0 status |
|---|---|
| Chroma / HPCP + template match | NOT prototyped; feasible later as offline/host |
| Lightweight multi-F0 | UNSUPPORTED for initial firmware |
| Native chord id emission | Separate from audio pitch; Chord Lab already writes ids |

Do not gate A1 monophonic lab on chord recognition.

## Licensing

Host and proposed firmware DSP use original compact implementations (energy + YIN-style). No GPL/copyleft DSP libraries are introduced. If MPM or third-party code is imported later, record license before link into CFW.

## Recommendation

1. **A1 core:** chunked energy onset + YIN (or MPM if YIN octave errors appear on real samples) + confidence gate + optional quantize.
2. **Defer:** spectral flux, full chroma chords, ML, whole-sample float buffers.
3. **Always measure** Thumb `-Oz` size and a worst-case 60 s mono 48 kHz analysis time on hardware before calling pitch VERIFIED on device.
