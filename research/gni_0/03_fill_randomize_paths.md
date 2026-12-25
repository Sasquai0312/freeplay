# GNI-0 Fill and Randomize execution paths

Sources: upstream `v1.0.2` `cfw/src/fill.c`, `rnd.c`, `hooks.c`, `chance.c`, `pages.c`, `scale.c`, `slice.h`, and Play+ `target.json`. Tests named by upstream but not executed in this audit: `cfw/tests/vdev_fill.py`, `vdev_rnd.py`. Those tests need a built image and `link.map`. The published patch package does not include a map, and this audit did not rebuild from source.

## Fill

### Registration and enumeration

`FILLX_N` is 4. The types, in order after stock Random+, are Scale Run, Harmonize, Bassline, and Melodic Walk.

Stock's Fill type field stays on Random+ (`FILL_RANDOM_PLUS` = 9). The visible extra type is `pg.fx_type` (1..4). Turning TYPE below Scale Run returns to stock Random+. Turning past Melodic Walk stays on Melodic Walk. `vdev_fill.py` states that contract.

`cfw_fillx_text()` returns the type name, the second-row label, and the second-row value. Each type has one extra parameter:

| Type | Label | Values |
|---|---|---|
| Scale Run | MODE | 6: Up, Down, Up-Down, and the same three at every second step |
| Harmonize | CHORDS | Triads or Sevenths |
| Bassline | PATTERN | 1..8 |
| Melodic Walk | DENSITY | 10%..100% |

The second row is stock's Fill second row (`PSCR_ACTIVE`). `fill_turn()` edits `fx_val` only while an extra type is selected. The value is clamped later by `cfw_fillx_text()`.

### Apply path

Play+ hook `0x600cf6aa` retargets the second Fill press from stock `0x600f4280` to `cfw_fill_apply()`.

`cfw_fill_apply()` reads `cfw_pages_fillx()`. If the extra type is 0, it calls stock `fw_fill_apply()`. Otherwise it calls `cfw_fillx_run()`. Return 2 shows the toast `Harmonize: synth / MIDI tracks`. The hook comment states that stock undo, dirty flags, and pad refresh stay around the call, as they do for stock types.

There is no separate Fill preview step in this path. The second Fill press writes the pattern. Cancellation of an applied fill is stock undo.

### Selection and traversal

`cfw_fillx_run()` walks steps with `cfw_sel_each()` in `chance.c`:

1. Held or copied step pairs, if any.
2. Otherwise every step of the selected tracks.
3. Otherwise every step of the knob-page track, because stock clears the selection when steps are tapped.

Track length comes from the track's length call. Steps past the length are skipped. `fill_step()` resets walk state when the track changes.

### Step creation and modification

For Scale Run, Bassline, and Melodic Walk, each visited step is turned on or off. A newly enabled step receives stock Fill defaults (`fw_fill_default`). The note is written with the step parameter setter.

Harmonize leaves notes alone. It runs only on steps that are already on, and only on tracks at or above `MOD_TRACKS` (synth and MIDI). It writes stock chord parameter `SP_CHORD`.

Melodic Walk seeds from `fw_millis`. The same fill run is not a stored seed. Upstream does not expose a Fill seed.

### Scale, root, and chords

Each step calls `cfw_scale_of(track)`. A track override in `mod_save` wins; otherwise the project scale and root are used. The base note is octave 4 of that root (`60 + root % 12`).

Harmonize builds a triad or seventh from scale degrees and maps the intervals onto stock chord ids: Major 3, Minor 4, Dim 2 in the fallback table positions used by `chord()`, and the seventh ids 11, 12, 13, 14. If the track scale has no triad at that note, the root's Major scale decides the quality. That fallback is specific to Harmonize.

### Pattern length and track type

Length is the live track length. Fill does not change length. Harmonize refuses sample tracks by skipping them. The other three fills write notes on whatever tracks the selection walker returns. Whether a sample track's note parameter is musically meaningful is a stock question this audit did not re-measure.

### What an additional generator can use

The Fill screen can accept more types after Melodic Walk by raising `FILLX_N` and extending `fill_turn()`, the name tables, and `cfw_fillx_run()`. Stock Fill types stay reachable. The second press, undo, dirty state, pad refresh, and selection walker can stay shared.

The constraint is the parameter surface: one extra value per type, edited on the Fill second row. A generator that needs seed, density, range, and length at once does not fit that surface without a further interface change. See `06_parameter_interface.md`.

## Randomize

### Registration and enumeration

Stock Randomize type tables cannot grow. `cfw_rnd_step()` lets the encoder run past the last stock type. While a FreePlay type is showing, the stock type index stays at the last stock type, and `cfw_ram.rnd_x` holds the FreePlay type.

Sample-bank types: Melodic Walk, Octave Jump, Mirror, Humanize, Accent, Ratchet, Chance Dice, Action Dice, Start Scatter.

Synth-bank types: the same list except Start Scatter.

`cfw_rnd_text()` temporarily substitutes the FreePlay name into the stock type record, lets stock draw the text, then restores the record.

Play+ hooks:

| Address | Symbol | Role |
|---|---|---|
| `0x600ce4c2` | `cfw_rnd_step` | Type encoder |
| `0x600ce45a` | `cfw_rnd_text` | Value text |
| `0x600d0dc0` | `cfw_rnd_text` | Text after apply |
| `0x600d0da8` | `cfw_rnd_apply` | Apply, inside stock undo |

### Amount, preview, and commit

Amount is stock's Randomize amount, 0..1, shown as a percent. Each FreePlay type changes selected trigs that are already on. It does not create trigs. Notes, volume, micro-move, repeats, chance, action, or sample start/end are written according to the type.

While the amount is above zero, playback previews the result. `cfw_rnd_own()` is true when the amount is up and a FreePlay type is selected. The audio-interrupt hooks `cfw_rnd_mod` and `cfw_rnd_aff` then return the preview value instead of stock's last type. Changelog 1.0.2 records that earlier 1.0 preview played the last stock type until apply.

Apply computes every changed value, writes them under the edit lock, sets the amount back to 0, and rerolls the seed. Stock's call site keeps the undo named Randomize and the pad refresh. `vdev_rnd.py` describes apply through page key 4 and undo with Shift+Back.

Leaving the amount at zero and changing type rerolls the seed without applying. Apply commits what the preview used, from the same seed and the same per-step draws.

### Determinism

Each selected step gets three draws from the Randomize seed mixed with track and step. Changing one step's neighbours is avoided for most types by keying draws to that step. Melodic Walk and Mirror read other selected trigs, so apply computes the whole selection before writing any of it.

The seed is stock's Randomize seed. It changes when the type changes, when apply finishes, and when the type is rerolled. It is not a user-facing seed field.

### Existing notes, cancellation, undo

Types transform trigs that are on and selected. Unselected trigs and empty steps stay as they are. Amount 0 writes nothing.

Before apply, the pattern is unchanged; lowering the amount ends the preview. After apply, undo is the stock Randomize undo. This audit did not re-run that undo on the virtual device.

### Stateful transformations

Mirror and Melodic Walk are stateful across the selection, but the state is recomputed from the current pattern and the current seed. They do not keep a register between applies.

A Turing register or a learned Markov model would need state that survives preview, cancel, and apply. Randomize has no such object today. `cfw_ram` has room only for the small `rnd_x`, `rnd_bank`, and `rnd_act` fields. A learned model would need project persistence in a new save field, which `mod_save` does not currently provide for Genesis.

### Mutation and Markov

Randomize is the right screen for Mutation only if Mutation is reduced to an amount-scaled edit of existing trigs, with preview equal to commit. The current Genesis Mutation request has many independent probabilities, a protect mask, reverse, rotate, and octave shift. That is not the native Randomize parameter model.

Markov generation creates a new phrase. That belongs with Fill, which writes steps. Markov Learn needs a model store and a learn action. Neither Fill nor Randomize provides that store. Variation that only nudges existing notes could later sit on Randomize; learning should stay an investigation.

## Shared conclusions

Both screens already extend stock behaviour without removing it. Both reuse stock selection, undo, and pad refresh. Neither offers Genesis-style multi-parameter editing, an explicit seed, or a preview buffer that can be discarded without stock undo.

Additional generators are supported by the execution paths. They are not supported yet by the parameter surface or by persistent generator state.
