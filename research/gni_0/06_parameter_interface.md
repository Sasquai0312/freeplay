# GNI-0 parameter-interface feasibility

Priority: stay consistent with the FreePlay 1.0.2 controls. The Genesis lab page is not the target interface.

## What the native screens already expose

Fill shows two rows. Row 1 is TYPE. Row 2 is the type's single extra value. The encoder edits the active row. Extra Fill types reuse that second row. There is no third Fill row and no Fill seed.

Randomize shows the stock Randomize page: type and amount. FreePlay adds types past the stock list. Amount is the preview control. There is no Randomize seed field. Shift+encoder on the Randomize knob uses the page multiplier 4 (`shift_mult`).

Elsewhere, 1.0.2 uses a Shift layer: hold Shift, latch one of the two left keys, then turn the encoder. Note ROOT/SCALE, Filter TYPE/SLOPE, MIDI FX arp editors, and the Slicer PLACE layer all use that rule. The encoder click edits a row in those editors. Back leaves the layer.

The display shows two page values at a time on the normal knob pages. Labels are short. `cfw_fillx_text` writes density into an 8-byte buffer (`fx_txt`). Long Genesis labels such as `MinMaj7` already had to be shortened in the 0.2h lab.

## Feasibility

| Idea | Feasibility | Notes |
|---|---|---|
| More Fill types, each with one extra value | Supported by the current Fill path | Raise `FILLX_N`, extend names and the generator switch. Keeps stock types. |
| Shift-layer parameters on Fill or Randomize | Feasible, not implemented | Same control rule as Note and MIDI FX. Two latched extras fit the two left keys. More than two needs a second layer or an editor list. |
| Context-sensitive parameter pages | Feasible as a Fill or Randomize sub-editor | MIDI FX already opens an editor of rows from a Shift key. A generator editor could do the same. It must yield the encoder back to the stock page on Back. |
| Encoder navigation | Supported | Encoder already changes Fill type and value, and Randomize type and amount. Click-to-edit is established on MIDI FX rows. |
| Parameter persistence | Partial | Fill `fx_type` and `fx_val` live in the page object for the session. They are not in `mod_save`. Randomize type beyond stock lives in `cfw_ram.rnd_x` and is cleared by the layout check across boots. Seeds are not saved. Project-persistent generator settings would be a new save field. |
| Accelerated seed scrolling | Feasible, and already a FreePlay habit | Shift+encoder already takes larger steps. G6D acceleration was required because the Genesis page consumed Shift+encoder for parameter changes. On a native page, Shift+encoder can accelerate the seed if a seed row exists. |
| Deterministic seed selection | Not present on Fill or Randomize | Both use an internal seed. Fill Melodic Walk seeds from `fw_millis`. Randomize uses stock's seed and rerolls on type change and apply. A visible seed is a new control. It is required if Genesis regeneration behaviour is to be kept. |
| Preview and regeneration | Randomize yes, Fill no | Randomize previews while amount is up and commits on apply. Fill writes on the second Fill press. A Fill generator that must be heard before it is written needs a new preview rule. Regeneration can be a second Fill press only if the seed and parameters are unchanged and the seed is not taken from the clock. |
| Display constraints | Tight | Two rows, short labels, 8-byte Fill value text. A seed of 0..65535 fits. A long parameter list does not fit on the stock two-row Fill screen without an editor. |
| Input constraints | Encoder, two left keys, Shift, Back, Fill key, Randomize amount | Pad selection already defines which steps Fill and Randomize touch. Genesis step-protect pads should not steal the grid unless a dedicated protect mode is opened. |

## Recommended interface rule for GNI-1, if authorized

Keep each new Fill type on the native Fill screen.

- TYPE chooses the generator, after the existing four scale fills.
- The second row holds the generator's primary value.
- If the generator needs more than that one value, Shift+left key opens a short editor of rows, using the MIDI FX editor pattern, and Back returns to Fill.
- Scale and root are not generator parameters. They come from the track.
- A seed, if kept, is one row in that editor, with Shift+encoder acceleration.
- Apply remains the second Fill press, and undo remains stock undo, unless a later owner decision asks for Randomize-style preview on Fill.

Mutation on Randomize should start as one type whose amount is the mutation intensity, previewed and applied like the other Randomize types. Extra mutation switches belong on the Shift layer, not on a revived Mutate lab.

## What not to do

Do not restore the seven-lab Genesis page as the 0.3 interface. Do not put scale, root, and seed on every generator as duplicate project controls. Do not use Shift+encoder both to change the selected parameter and to accelerate the value.

## Evidence limit

No interface prototype was built. Control behaviour above is from source and upstream documentation. Hardware feel of encoder acceleration was not retested. G6D seed timing was measured in the emulator on the 0.2h image, not on 1.0.2.
