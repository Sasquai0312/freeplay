# Recommended GNI-2B strategy

GNI-2B is not authorized by this report. The next implementation phase should wait for owner review.

## Keep

- The GNI-1 Euclidean Fill behavior.
- The current `fill_to` ceiling of 143360 bytes.
- The cave bounds, hook targets, and extension header check.
- `-Oz`, the drawing inline limit, section garbage collection, and string merging.
- Stock undo behavior.

## Do not do

- Do not raise `fill_to` because bytes past `0x601b3b00` are absent from the image.
- Do not treat the published image's 4328-byte margin as local headroom.
- Do not adopt `-Os`, LTO, or removal of the drawing inline limit.
- Do not place persistent Turing or Markov state in `cfw_ram` or in `mod_save` without a separate state authorization.
- Do not change stock undo to repair the all-off case without separate authorization.

## Capacity path

The local candidate has 64 bytes left under `fill_to` and 2987 bytes left in the cave. The only measured optimization that still builds and verifies, `-fno-jump-tables`, adds 112 bytes. That is not enough for the remaining generators.

The font pools are already freed executable flash. Pools 3 and 4 are unused, 92232 and 16612 bytes. Pools 0 through 2 have unused tails. The total unused tail is 174690 bytes. That is the capacity path that does not depend on an unqualified extension expansion.

GNI-2B, if authorized, should first qualify a layout that links new generator objects into those pool tails:

1. Keep hook entries in the cave.
2. Keep the extension header check in front of any call that depends on the appended block.
3. Place each new object in one pool region. The largest unused region is 92232 bytes.
4. Rebuild and run the firmware verifier, upstream FILL and RANDOMIZE tests, the Euclidean contract, Genesis equivalence, the Play+ virtual-device suite, link-map boundary checks, and stack comparison.
5. Keep at least 8 KiB free after the placement.

`-fno-jump-tables` can be reconsidered during that layout qualification. It is optional. It is not a capacity plan by itself.

## Runtime plan

Use caller-owned stack or the existing pool arena for temporary event lists. Measure the arena before reserving any of it. Keep Turing and Markov state out of persistent storage until a project-state design is authorized. Treat the all-off undo result as native Fill behavior.
