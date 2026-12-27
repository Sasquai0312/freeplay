# Remaining risks and recommended GNI-2B order

GNI-2B is not authorized by this report.

## Remaining risks

- This qualification is offline. It is not hardware qualification.
- The published 1.0.2 patch was not reproduced. Comparisons use the local clang 18 baseline.
- The combined seven-lab link left 3000 bytes free in pool 0, below the 8 KiB margin recommended by GNI-2A2. The placer filled pool 0 and left pools 3 and 4 empty.
- `gen_buf_sort` needs `__aeabi_memcpy`. The firmware map does not provide it. Mutate placement used a throwaway copy routine.
- `transform_gate.c` needs `__aeabi_uldivmod`. The seven labs do not call it.
- Turing, learned Markov, and Mutate still have no qualified persistent home.
- `cfw_state_new` falls back to the stock heap when the arena cannot satisfy a request. A Genesis allocator must not use that fallback.
- The all-off undo anomaly remains stock behavior.
- The inherited `stream` save failure and missing menu-tree fixture remain.
- Play 1.6.0 and K66 still use `cfw_euclid_hit`. This phase qualified Play+ only.

## Recommended GNI-2B order

If the owner authorizes GNI-2B:

1. Keep the Play+ Euclidean Fill call to `gen_rhythm_euclidean` where this phase placed it.
2. Add a qualified pool copy routine before any placement that keeps `gen_buf_sort`.
3. Place Melody, then Arp, then Chords, one lab at a time. Each needs its own Fill or preview contract. Do not change the Euclidean Fill result to match the lab melody path.
4. After each placement, rebuild, verify, reconstruct the fonts, and rerun Fill, Euclidean, fallback, and the Play+ suite.
5. Do not place all seven labs in one link while pool 0 would fall below 8 KiB free.
6. Place Turing, Markov, and Mutate only after a separate authorization for persistent state.
7. Keep hooks in the cave, and keep `cfw_ext_ok()` in front of any call that needs the appended block.
8. Do not raise `fill_to` or consume the streaming reservation.
