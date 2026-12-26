# Remaining risks and recommended GNI-2 scope

## Risks

- The candidate has 64 bytes left under the verified `fill_to` ceiling. Another generator, or restoring the rotate pass, needs a fresh size check. The 256 KiB theoretical span is not verified usable space.
- The source rebuild does not match the published 1.0.2 patch hash. Comparisons in this phase use the source-built baseline and candidate.
- After every step of a track is off, undoing the next Fill restored the empty start rather than the all-off pattern. This was measured for Euclidean zero pulses and for manual pad clears, including a following stock Bassline. Single applies and fills that leave steps on did undo.
- Multi-track and noncontiguous cases wrote the native selection object the Fill path reads. The single-track, fallback, length, and later pad-edit cases used the pads and keys.
- Newly enabled steps take stock Fill defaults. A note kept while a step was off is replaced when Euclidean turns that step on again.
- Play 1.6.0 target source lists include `euclid.c` so those images still link. This phase qualified Play+ 1.3.0 only.
- The baseline `stream` suite failed on this host during project save. `menutree` walked the menus and then failed because the stock menu fixture is not in the 1.0.2 tree. Those results stay separate from candidate regressions.
- No hardware timing, audio, or flash test was run.

## Recommended GNI-2 scope

Only after owner authorization:

1. Decide whether the all-off undo result is accepted as native Fill behavior or needs a separate undo investigation.
2. Re-measure `fill_to` before adding rotation or a second parameter.
3. If rotation is required, expose it without a new persistent field, and keep the Genesis rotate-right convention.
4. Keep further generators off the branch until the Fill adapter and the resource margin are accepted.
5. Do not add Turing state, Markov persistence, preview, or RANDOMIZE mutation in the same step as a second Euclidean parameter.

GNI-2 is not started.
