# Known limitations (A1)

1. **Host-only.** No native acquisition, no CFW link, no device timing/watchdog proof.
2. **Monophonic pitch.** Polyphonic audio is unsupported as multi-F0; single estimate may be arbitrary.
3. **Vibrato / bends.** Pitch modulation causes over-segmentation (dev `vibrato_a4` F1 low).
4. **Low bass splits.** Occasional duplicate notes on long low sines (pitch still correct).
5. **Stereo downmix phase cancellation** can erase content; warning flag only.
6. **Velocity** is energy-derived, not original MIDI velocity.
7. **Rhythm mode** does not classify kick/snare/hat.
8. **Spectral flux** not implemented (energy onset only).
9. **Native microtiming Apply** unsupported — source timing preserved in `al_note` but quantized for Genesis-compatible Apply.
10. **MIDI channel** not native-persisted.
11. **Internal synth destinations** out of scope.
12. **Route C SD seek** still unverified — host WAV header seek ≠ device FS.
13. **Firmware size** of DSP on Thumb unknown; A0 free budget may be insufficient without recovery.
14. **clang ASan** unavailable in this environment; gcc ASan used instead.
15. **Holdout melody** F1 below development phrase — do not claim broad musical robustness yet.
16. **No ML** (intentional); hard cases may need later classical improvements, not claimed solved.
