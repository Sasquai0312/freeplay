# GNI-0 engine portability matrix

Classifications use the authorization's six labels. A similarly named upstream feature is not treated as equivalent until the behaviour matches.

Genesis sources read for this matrix: portable `genesis/` on the preserved H5A tree, and the 0.2h lab parameter list on `origin/cursor/g6d-scale-and-seed-f3f4`. No engine was compiled into a 1.0.2 image.

| Engine | Proposed destination | Classification | Why |
|---|---|---|---|
| Melody | FILL | ADAPTER_REQUIRED | Upstream Melodic Walk writes a density-limited scale walk with one DENSITY value. Genesis Melody has algorithm, density, pitch range, velocity range, gate, interval, and seed. The walker can feed `cfw_sel_each` and native note writes. The lab parameters and the event buffer cannot be dropped in unchanged. |
| Euclidean | FILL | ADAPTER_REQUIRED | No upstream Fill writes a Euclidean rhythm. `gen_rhythm_euclidean` is portable and has no firmware dependency. An adapter must map pulses, rotation, and length onto native steps and choose pitches from the track scale. The generator itself can stay. |
| Offline Arpeggiator | FILL | ADAPTER_REQUIRED | Upstream MIDI FX arp plays held notes in real time. Genesis offline arp writes a step pattern from a chord preset. Those are different products. The offline writer needs a Fill adapter. It is not replaced by MIDI FX. |
| Random MIDI | FILL | REFACTOR_REQUIRED | Genesis Random is a parameter set inside Melody (uniform or weighted), not a separate 0.2h lab. Upstream Fill already has Random, Random+, and Melodic Walk. A native Random MIDI mode needs a defined behaviour first: which parameters, whether empty steps are filled, and how it differs from Melodic Walk. The portable random helpers are reusable; the product definition is not settled. |
| Chord Progression | FILL | ADAPTER_REQUIRED | Upstream Harmonize assigns a chord id to existing notes. Genesis Chord Progression writes a progression of native chord ids, with triad, seventh, fixed, and seeded qualities, hold, and span. G6B already targeted native chord ids. The progression engine still needs Fill selection, track scale, and the native apply path. Harmonize does not generate a progression. |
| Turing Machine | FILL | REFACTOR_REQUIRED | The register, lock, and evolution probability are caller-owned state. Fill has no persistent register and applies immediately on the second press. A Turing mode needs state that survives undo and regeneration, plus more than one parameter. The portable `gen_turing_*` API can remain the engine. |
| Markov Presets | FILL | ADAPTER_REQUIRED | Preset styles are stateless once the style, scale, and seed are chosen. They can generate a phrase into the Fill walker. They still need an adapter and a parameter surface wider than one Fill value. Upstream Melodic Walk is not a Markov preset. |
| Markov Learn | Investigate | INSUFFICIENT_EVIDENCE | `gen_markov_learn` needs a source phrase, a scratch model, and a committed model. No 1.0.2 screen stores that model. Project save layout `mod_save` is 2,376 bytes with a fixed test contract. Whether a learned model can be saved, previewed, and undone on this firmware was not demonstrated. |
| Mutation | RANDOMIZE | REFACTOR_REQUIRED | Randomize is the correct screen: it edits existing selected trigs, previews by amount, and undoes as Randomize. Genesis Mutation also changes rhythm by insert, remove, displace, reverse, and rotate, and it carries a protect-step mask. Randomize amount is one axis. The full Mutation request does not fit that axis without a reduced native mode or a parameter-page extension. |
| Real-time Arpeggiator | Native Arp extension | UPSTREAM_EQUIVALENT is not established. Classification: ADAPTER_REQUIRED | Upstream arp modes are Up, Down, Up-Down, and Random, with rate, octaves, and gate, on MIDI and Play+ synth tracks. Genesis offline arp modes include Order, Converge, and Diverge, and the lab writes steps. No separate real-time Genesis arp was found in the 0.2h lab list, which names one `Arp` lab. Extending MIDI FX is plausible only after a mode-by-mode comparison on 1.0.2. The existing offline lab must not be removed because an arp exists. |
| Audio Lab | Independent pending investigation | BLOCKED for this integration decision | Audio Lab is a sample-analysis path, not a Fill or Randomize generator. 1.0.2 changes pool capacity, streaming, USB recording, and the reader hook. Those changes are assessed in `08_audio_lab_cap2b.md`. They do not by themselves port Audio Lab. H5A remains a separate stopped research track. |

## What can be reused

The portable library is written without firmware calls, without `malloc` in generation, and with caller-owned buffers. That shape can sit behind a Fill or Randomize adapter.

The 0.2h lab shell should not be reused as the 0.3 interface. It duplicates track, scale, root, preview, and apply, which 1.0.2 already owns on the native screens.

## Behaviour that must be preserved until equivalence is shown

- Deterministic regeneration from an explicit seed.
- Euclidean pulse and rotation control.
- Chord progressions that write native chord ids, including qualities beyond Harmonize's triad/seventh pair.
- Turing lock and evolve, if Turing remains a product feature.
- Mutation of an existing phrase, including protection of chosen steps, if Mutation remains a product feature.
- Markov Learn, if the owner still wants it. It is not shown to fit Fill or Randomize.

## Port order implied by the matrix

Euclidean and a reduced Melody are the smallest Fill adapters. Chord Progression is the next Fill adapter because the native chord-id contract already exists. Mutation needs a Randomize design choice before code. Turing and Markov Learn should not enter the first implementation scope.
