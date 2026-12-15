# Long-uptime resource assessment

## Measured per-rollover (hybrid, corrected image)

From H2-14 four controlled cycles after full session presence:

| Cycle | Abandoned chunk B | Free heap before → after | Largest free before → after |
|---|---|---|---|
| 0 | 6 560 | 56 984 → 53 736 (−3 248*) | 54 108 → 52 152 |
| 1 | 6 472 | 50 452 → 47 208 | 48 928 → 46 044 |
| 2 | 6 468 | 43 920 → 40 676 | 42 620 → 39 736 |
| 3 | 6 468 | 37 388 → 34 144 | 36 112 → 33 228 |

\* Free-heap delta is smaller than raw abandoned bytes because replacement pages/mod/colors allocate during the same window; net free drop ≈ 3.2 KB/cycle in this sequence while abandoned objects remain in-use off-list.

Mean abandoned chunk bytes ≈ **6 492 B/cycle** when a full pages→UI→session chain exists. UI-only (no session) ≈ **6 468 B**. Pre-Genesis ≈ **3 244 B**.

Audio Lab session contribution today: **92 B chunk** (84 B payload) vs A2H **1 264 B**.

## Estimates (labeled)

Assuming one wrap per 49.7 days of uninterrupted uptime and ~6.5 KB abandoned per wrap with full chain present:

- ~7 wraps ≈ **~45 KB** abandoned (order-of-magnitude) against ~57 KB free after first analysis in this emulator snapshot.
- Emulator free after cycle 3 still ~34 KB; stop criterion `<8 KB` not reached.

**These are estimates.** Do not predict an exact hardware failure date. Fragmentation is not assumed linear. Device free-heap differs from emulator. Power cycle resets the native heap.

## Control

Non-rollover idle (H2-01) does not abandon the CFW-owned set.
