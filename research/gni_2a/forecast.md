# Genesis resource forecast

Sizes below are Thumb `-Oz` object sizes for Cortex-M7, compiled from the Genesis engine sources used by the GNI-1 host tests. They are not linked FreePlay images. Data and bss are zero in those objects. Adapters, names, and native parameter rows are extra.

| Engine or helper | Text | Largest stack frame |
|---|---|---|
| Melody | 854 | 584, `emit_from_pitches` |
| Random MIDI | 154 | 24 |
| Offline arpeggiator | 848 | 248 |
| Chord progression | 1122 | 80 |
| Turing machine | 1384 | 184 |
| Markov | 1855 | 64 |
| Mutation | 2108 | 120 |
| Rhythm, including Euclidean | 678 | 152 |
| Scales | 599 | 40 |
| Event buffer helpers | 572 | 64 |
| Transform | 794 | 552 |
| Transform gate | 152 | 48 |
| Portable chords | 1429 | 88 |

The portable chord builder is not required for native chord-id progressions. Evolution code, 1550 bytes, is outside the required list.

## Shared components

Scales, the event helpers, rhythm, and the random helper can be linked once. Mutation also needs the transform helpers. Adding the required engine and helper text, without the portable chord builder and without evolution, is 11120 bytes before adapters.

That sum is not a linked size. Section alignment, lookup tables, and unused-function removal will change it. It is a lower bound on engine text, not a budget.

## Incremental requirements

| Item | Executable | Constant data | RAM | Stack | Persistence |
|---|---|---|---|---|---|
| Melody | engine plus adapter | scale tables already partly in FreePlay | melody config 48, rhythm 132, event list | 584 measured | seed if regeneration must repeat |
| Random MIDI | small engine plus adapter | none required | seed and config | 24 | seed |
| Offline arpeggiator | engine plus adapter | none | arp config 24, note list | 248 | optional seed |
| Chord progression | engine plus adapter | native progression tables | config 32, id list | 80 | optional seed |
| Turing machine | engine plus adapter | none | state 100, config 28 | 184 | register must survive the next invocation |
| Markov presets | engine plus adapter | preset weights can stay in flash | model 292, config 32 | 64 | model if the preset choice must survive |
| Markov learn | learn path in the same object | none | model 292 plus a scratch model | 64 | learned model is project state |
| Mutation | engine plus transforms | none | request 56, two event lists | 552 in transform | request can be transient |
| Multi-parameter native UI | Fill and page text, extra rows | names and labels | page state is already 836 bytes in the pool arena | page frames already exist | current Fill value is one signed byte |
| Seed management | small | none | one word per generator, or one shared seed | small | required for deterministic repeat |
| Preview and cancellation | adapter around the existing undo snapshot | none | a temporary pattern, or reuse of the stock undo snapshot | fill path today is 96 | preview must not commit dirty state |
| Persistent generator state | save and load code | none | not in the 256-byte scratch window | save path | Turing 100 and a Markov model 292 do not fit the 88 bytes left in `cfw_ram` |

GNI-1 Euclidean cost 584 linked extension bytes for an 84-byte hit function plus Fill integration. Later adapters will cost more than the engine objects alone, especially once a generator owns pitch, chords, or more than one parameter.

## Headroom

Current qualified remainder on the local candidate:

- extension margin under `fill_to`: 64 bytes
- cave remainder: 2987 bytes
- experimental `-fno-jump-tables` margin: 176 bytes

Minimum required headroom for the remaining generators, shared helpers, adapters, and native parameter text is 48 KiB. That figure is a conservative ceiling over the 11120-byte engine lower bound, not a linked measurement.

Recommended safety margin after that placement is 8 KiB. The local clang 18 rebuild of unmodified 1.0.2 is already 3680 bytes larger in the extension than the published image, so a later compiler can consume several kilobytes.

The current cave and extension ceilings do not provide that headroom. The unused font-pool tails total 174690 bytes and are already FreePlay-owned flash inside the stock image. That space is large enough for the forecast, and it is not yet a qualified Genesis placement.
