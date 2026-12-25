# GNI-0 scale and chord ownership

## What 1.0.2 owns

`cfw_scale_of(track)` returns `{scale type, root}`:

- Project scale and root from the project object, when the pointer is valid.
- Track override when `mod_save.tsc[track]` is 1..39 and `mod_save.trt[track]` is 1..12. Zero means follow the project.
- A track index at or above the track count returns the project pair.

Stock has 39 scale types (`SCALES` in `layout.h`). Genesis 0.2 exposed 14 scales. Those sets are not the same. A port that keeps only the Genesis list would hide native scales the track can already select.

When Scale Filter is on, note entry and playback snap to the track's scale. Hooks replace the stock scale helpers so the current track's scale is used instead of only the project scale. Chords and repeats are built by stock after that snapped note.

The Chord page check is the stock helper at the `cfw_sc_chk_e` hooks. G6D identified the same stock function as `fw_chord_in_scale`: it returns whether every voice of a native chord id lies in the given scale. With the filter on, a chord that does not fit is marked on the stock chord row. That mark is display. It is not a generator error by itself.

Fill Harmonize already calls `cfw_scale_of` and writes a stock chord id. If the track scale has no usable triad, it falls back to the root's Major quality. That fallback can write a chord the scale check will mark when the filter is on.

## The earlier conflict

On Genesis 0.2g the owner reported a generation error when native Chord mode was on and the Genesis scale disagreed with the project scale. G6D did not reproduce that error as a Genesis return code on 0.2g. Generate did not read the project scale. 0.2h then refused a chord whose voices did not fit the project scale when the filter was on, and it added a scale-source choice.

The 0.2h repair still left Genesis holding its own root and scale. 1.0.2 makes a second scale unnecessary for playback: the track already has one.

## Proposed ownership contract

| Concern | Owner | Generator duty |
|---|---|---|
| Project scale | Stock project field, edited on the stock Scales menu | Read only |
| Track scale | `mod_save.tsc`, Project when zero | Read through `cfw_scale_of`. Do not write it. |
| Root note | Project root, or `mod_save.trt` when the track overrides | Read through `cfw_scale_of`. Do not write it. |
| Scale Filter | Project filter byte | Do not toggle it. If it is on, emit notes and chord ids that the track scale accepts. |
| Native chord mode | Stock chord parameter on the step | Write native chord ids. Do not invent a parallel chord mode. |
| Generated chord voicing | Stock playback of the chord id on the step's note | Choose the id from the track scale. Do not write extra note tracks for voices the chord id already sounds. |
| Out-of-scale notes | Scale Filter, at entry and playback | Generators should not rely on the filter to repair their output. If the filter is off, out-of-scale notes may be written only when the owner has chosen a chromatic or unfiltered result. |
| Generator override | None by default | A generator may narrow the pitch range. It may not substitute a different scale or root. Harmonize's Major fallback should be treated as a defect relative to this contract, not copied. |

## Can one resolver remove the old conflict?

Yes, for new generators, if they take scale and root only from `cfw_scale_of` and they write chord ids that pass the stock chord-in-scale check for that same pair.

The conflict returns if a generator keeps a private scale, or if it writes a chord id whose voices sit outside the track scale while the filter is on. The 0.2h `Scale mismatch` refusal is the right policy. The check should use the track pair, not only the project pair, because a track may override the project.

This proposal is a contract. It has not been implemented or hardware-checked on 1.0.2.

## Chord Progression specifics

G6B mapped Genesis progressions onto native chord ids 0..20. That mapping should remain the output format. Qualities outside Harmonize's triad and seventh set, including the fixed and seeded modes, are Genesis behaviour and are not provided by Harmonize.

When the filter is on, a progression step whose chord id fails the stock check should be refused or rewritten before apply. Silent substitution of Major is not acceptable under this contract.

## Open points

- Whether sample-track Fill should write notes at all. Scale Run currently does not limit itself to synth and MIDI tracks.
- The exact native scale index for each of the 39 stock scales, and which of them Genesis's 14 names correspond to. The correspondence was not tabulated in this audit.
- Playback of every native chord quality on 1.0.2. G6D left qualities other than the 0.2e Major observation as an owner check, on the older image.
