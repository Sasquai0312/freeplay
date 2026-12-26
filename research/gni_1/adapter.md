# Reusable generator adapter

GNI-1 adds one stateless fill. Later Genesis engines should enter through the same Fill hook, not through a separate menu.

## Adapter shape

1. Register one name in the Fill type list after the existing FreePlay fills.
2. Keep stock and existing FreePlay type order.
3. Read the native selection with the same rules as `cfw_sel_each`.
4. Derive the step count from the selected steps or the track length.
5. Write only the step fields the generator owns.
6. Leave undo, dirty flags, and pad refresh to the stock Fill caller.
7. Keep no state between invocations unless a later phase authorizes storage.

Euclidean is the first adapter: one parameter, rotation fixed, no preview.

## What later engines still need

| Need | Why the current Fill screen is not enough |
|---|---|
| Multi-parameter generators | The Fill screen has one FreePlay value, `fx_val`, stored as a signed byte. Rotation and step length need another native row or an authorized parameter layer. |
| Accelerated seed scrolling | The encoder path delivers one detent at a time. A held turn needs a bounded repeat that still commits through Fill. |
| Deterministic regeneration | Euclidean is already deterministic at rotation 0. Engines that use a seed need the seed shown and stored, which is a new persistent field. |
| Preview and cancellation | Fill commits on the second press. Preview needs a temporary pattern, a cancel that restores the undo snapshot, and no dirty commit until confirm. |
| Native scale and chord ownership | Scale Run and Harmonize already write notes and chords. A Genesis engine must declare whether it owns pitch, chord, or only triggers. |
| Turing state | Turing needs retained register state across invocations. That is a persistent field and is outside the current `cfw_ram` budget. |
| Markov Learn persistence | Learn needs a stored model. `mod_save` is already 2376 bytes and is not a free slot for a new model. |
| Mutation through RANDOMIZE | RANDOMIZE has its own type list, amount preview, and undo. A generator mutation should reuse that path rather than Fill. |

None of those mechanisms are implemented in GNI-1.
