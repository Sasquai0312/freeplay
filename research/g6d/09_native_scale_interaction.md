# Native scale interaction

## Owner observation

On the hardware-validated Alpha 2 Hardened firmware `1.3.0-FreePlay0.2g`, the owner reported:

- Native Chord mode off, with the native scale and the Genesis scale in conflict: no error.
- Native Chord mode on, with the scales matching: no error.
- Native Chord mode on, with the scales in conflict: a generation error.
- The error appears when Generate or Regenerate is pressed.

That is an owner-observed conditional relationship. It is not, by itself, a verified description of an internal firmware branch.

## What 0.2g does

The production `0.2g` image was booted in the emulator. Project scale, root, and the scale-filter byte were set directly. Genesis root, scale, and chord mode were set on the live Chord lab. Generate and one Regenerate were pressed.

Every combination previewed. Filter off and filter on, matching and conflicting scale types, matching and conflicting roots, triad and fixed qualities, and the Melody lab as a control all reached preview state. The toast was `Preview`. No Genesis error toast appeared. The three project fields were the same before and after each press.

`0.2g` Generate does not read the project scale, the project root, or the scale filter. A scale mismatch does not make `gen_native_progression` fail. `No quality` is a separate Genesis failure, used when a preset degree or a seventh quality has no mapping. It does not depend on the project.

The owner's hardware error was not reproduced as a Genesis return code. The internal mechanism of the message they saw on the device is not claimed to be identified.

## Native contract that was verified

There is no firmware string `Chord mode`. The project fields the stock UI already uses are:

| Field | Offset | Meaning |
|---|---|---|
| Scale | `project + 0x1e4` | Native scale index, 0 through 38 |
| Root | `project + 0x1e8` | Pitch class 0 through 11 |
| Scale filter | `project + 0x1f8` | The stock page turns this on for every scale other than Chromatic |

`fw_chord_in_scale` is the stock Thumb function at `0x6010d07c` (symbol `0x6010d07d`). Its arguments are a pair `{native scale id, root pitch class}`, the MIDI note that is the chord's sounding root, and the native chord id. It returns 1 when every interval bit of that chord id lands in the scale, and 0 otherwise. The scale's tonic is the project root. The chord's own root may be a different degree. The check covers the voices, not only the chord root.

Emulator calls on `0.2g` and again on `0.2h`:

| Case | Return |
|---|---|
| C major chord, id 3, in C major | 1 |
| C major chord in C minor | 0 |
| C minor chord, id 4, in C major | 0 |
| C minor chord in C minor | 1 |
| C major chord in Chromatic | 1 |
| C major chord measured from D | 0 |
| D major chord measured from D | 1 |

The stock chord formatter calls this function when the scale filter is on. A chord that does not fit is marked ` [-]` on the stock chord row. That mark is a display suffix. It is not a Genesis toast. With the filter off, the formatter does not add the suffix.

## Correction

The Chord lab has a `Src` parameter.

- `Native` is the default. Genesis copies the Play+ root and scale when the native scale has the same pitch-class mask as a Genesis scale. The root keeps the current Genesis octave. The project is not written.
- `Custom` keeps the Genesis root and scale. Turning Root or Scale while `Src` is Native switches to Custom, so the edit remains the user's selection.
- When the scale filter is on, each generated chord is passed to `fw_chord_in_scale`. A 0 discards the buffer, skips preview, and shows `Scale mismatch`. Apply repeats the check and will not write if the project filter would now reject the preview.
- When the filter is off, a Custom scale may differ from the project scale. That preserves the `0.2g` behavior the owner saw with the mode off.
- A native scale with no equal Genesis mask cannot be inherited. Native then shows `Scale mismatch`. Custom remains available. The filter, when on, is still enforced with the native id, including scales Genesis cannot name.
- Fixed, triad, seventh, and seeded qualities all use the same gate. No quality is replaced with a different id.

The mask map is 39 bytes. Chromatic, Minor, Major, Dorian, Lydian Major, Locrian, Phrygian, Mixolydian, Melodic Minor, Harmonic Minor, Blues Minor, Pentatonic Minor, Pentatonic Major, and Whole Tone map to the Genesis scale with the same mask. Todi shares Phrygian's mask, so it maps to Phrygian. The other native scales, including Lydian Minor, Phrygian Dominant, the bebop scales, Blues Major, and the Japanese and maqam scales, have no Genesis equivalent.

## What this does not do

The correction does not change the Play+ root, scale, filter, or any other native harmonic setting. It does not disable the stock scale filter. It does not rewrite `chordprog.c`. It does not add a portable `gen_status` value. `Scale mismatch` is a Chord-lab toast, distinct from `Bad chord setup`.

## Linked size

New sections on the production image:

| Section | Bytes |
|---|---|
| `adopt_native` | 100 |
| `project_harmonic` | 72 |
| `chords_fit` | 66 |
| `native_to_gen` | 39 |
| `do_generate` growth, including the inlined chord setup and the toast | 188 |
| `do_apply` growth | 84 |
| `bind_lab` growth | 34 |

Attributed scale cost: 583 bytes. The shared extension grew 872 bytes. The seed correction and the new strings account for the rest. Detail is in `10_seed_navigation.md`.

## Emulator results on 0.2h

Production image and diagnostic image, `research/g6d/diagnostics/g6d_scale_seed.py`: 44/44 on each. The diagnostic chord transaction suite was 45/45. Cases covered:

1. Filter off, Custom, Genesis natural minor against native Major: preview, project unchanged.
2. Filter on, Src Native, native Major: the lab shows Major at C4 and previews.
3. Filter on, Custom, natural minor against native Major: `Scale mismatch`, no events, project unchanged.
4. Filter on, both Major, Genesis tonic C against native D: `Scale mismatch`. Genesis tonic D against native D: preview.
5. Inheritance on selecting Native, and again on entering the Chord lab while Src is already Native.
6. Filter off, native Hirajoshi, Custom Major: preview. The same project with Src Native: `Scale mismatch`.
7. The toast text is `Scale mismatch`.
8. Turning Root while Src is Native selects Custom and leaves the project bytes unchanged.
9. Fixed Major against C minor is refused. Fixed Minor against C minor previews.
10. Melody with the filter on still previews. The gate is the Chord lab only.
11. A matching inherited preview Applied as C major id 3 at the preview steps. The written notes and chord ids matched the preview. The project bytes were unchanged.

## Owner retest

Use `1.3.0-FreePlay0.2h`. Leave the Play+ scale, root, and scale filter where you set them. Genesis must not change those three.

1. Scale filter off. Chord lab Src Custom. Pick a Genesis scale that differs from the Play+ scale. Generate and Regenerate. Expect a preview and no `Scale mismatch`.
2. Scale filter on. Src Native. Play+ on Major, natural minor, Dorian, or another scale from the mapped list above. Generate. The preview root's pitch class and the scale name should follow the Play+.
3. Scale filter on. Src Custom. Choose a different scale, or a root in a different pitch class. Generate. Expect `Scale mismatch` and no new notes on the track.
4. Scale filter on. Matching scale and matching tonic. Generate, then Apply. The track should match the preview.
5. Play+ on Hirajoshi or another unmapped scale. Src Native. Expect `Scale mismatch`. Src Custom with the filter off should still generate.
6. With Src Native, turn Root or Scale. Src should become Custom. The Play+ root, scale, and filter should stay where you left them.
