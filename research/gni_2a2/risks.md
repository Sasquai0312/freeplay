# Remaining risks and recommended GNI-2B scope

GNI-2B is not authorized by this report.

## Remaining risks

- The published 1.0.2 patch was not reproduced. Comparisons use the local clang 18 baseline.
- This qualification is offline. It is not hardware qualification.
- Runtime ownership is unresolved. The boot arena had 54856 bytes free, but no Genesis workspace was reserved. Persistent Turing or Markov state still has no qualified home.
- `cfw_ram` still has 88 bytes unused. This phase did not assign them.
- The pool placer is largest-first. A later section larger than the current pool constants can move those constants. Each later placement needs a rebuild, font reconstruction check, and fallback check.
- Verified allocatable capacity is a link result for the section sizes tested. It is not a linked Genesis image.
- The all-off undo anomaly remains stock behavior.
- The inherited `stream` save failure and missing menu-tree fixture remain.

## Recommended GNI-2B scope

If the owner authorizes GNI-2B:

1. Keep Euclidean Fill where this phase placed it.
2. Add further generator code through `fonts.sources`, without raising `fill_to` or `CFW_EXT_MAX`.
3. Keep hook entries in the cave, and keep `cfw_ext_ok()` in front of any call that needs the appended block.
4. After each placement, rebuild, run `verify.py`, reconstruct the fonts and logo, and rerun Fill, Euclidean, fallback, and the Play+ suite.
5. Keep at least 8 KiB of pool tail free after the placement.
6. Do not add project persistence or new runtime state without a separate authorization.
7. Do not adopt `-fno-jump-tables` unless a later phase measures it again.

The 48 KiB Genesis budget fits the measured pool capacity. That capacity result does not authorize the generators themselves.
