# GNI-0 recommended GNI-1 scope

GNI-1 is not authorized by this document. The following is the scope recommended if the owner later authorizes implementation.

## Goal

Add the first Genesis generators to FreePlay 1.0.2 Fill, using native selection, undo, pads, and track scale. Leave stock Fill and Randomize behaviour in place.

## In scope

1. Create a new branch from upstream `217be18dfb44949393e92af7273e9fbc5234ea43`. Do not rebase the 0.2h image in place. Do not modify Genesis tags or Audio Lab branches.
2. Produce a Play+ 1.3.0 link map with no Genesis feature, and record cave, extension, and `cfw_ram` occupancy.
3. Add one Fill type, Euclidean rhythm, with:
   - track scale and root from `cfw_scale_of`;
   - steps from `cfw_sel_each`;
   - stock Fill defaults, undo, dirty state, and pad refresh;
   - pulses and rotation reachable without the Genesis lab page.
4. If Euclidean needs more than the Fill second row, add only the Shift-layer editor described in `06_parameter_interface.md`.
5. Add host tests for the portable Euclidean generator and a virtual-Play test that the new type does not change stock Fill types.
6. Keep the MIT, OFL, Elements, and MIDI Guide notices.

## Out of scope for that first authorization

- Mutation, Turing, Markov Learn, and Chord Progression.
- Real-time arp changes.
- Audio Lab, USB recording, streaming, and the Slicer.
- CAP2B.
- Removing the 0.2h Genesis lab from preserved baselines.
- Original Play RT and K66 images, unless the owner widens the target.
- Hardware flashing.
- Packaging an installable firmware for distribution.
- Merging to `main`.

## Suggested later order, each needing its own authorization

1. Melody adapter on Fill, with an explicit seed.
2. Chord Progression writing native chord ids under the ownership contract.
3. A reduced Mutation type on Randomize, amount as intensity, preview equal to apply.
4. Turing, only with a persistence design.
5. Markov presets, then a separate Markov Learn investigation.
6. Audio Lab rebase onto 1.0.2 pool and reader ownership, as its own track.

## Exit criteria for a future GNI-1

- Stock Fill types still apply and undo.
- The new type uses the selected steps and the track scale.
- A repeated apply with the same seed and parameters is deterministic, if a seed is part of the accepted design.
- Link map stays inside the cave and extension rules, with `cfw_ram` still within 256 bytes.
- Offline tests pass. Hardware qualification remains an owner step.

## Stop

No GNI-1 work starts from this recommendation alone.
