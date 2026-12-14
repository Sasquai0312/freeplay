# RESET_SIGNAL_FALLBACK — A2J-H1G2

Conducted only because Candidate B is credible; fallback is therefore **not** selected as the primary path. Limited assessment retained for completeness (brief §12).

## Scan

On the loaded PlayPlus image region used for this audit, literal counts for common SRC/RCM bases (`0x4007F000`, `0x400F0000`, `0x400FE000`) and for `AIRCR` (`0xE000ED0C`) were **zero** in the sampled flash window. No stock code reference was established that already consumes a sticky reset-status register as a lifetime signal.

## Why not primary

| Concern | Assessment |
|---|---|
| Sticky / W1C semantics | A retained “POR” or “PIN” flag after acknowledgement cannot distinguish a *new* reset from an earlier uncleared indication without a write or a paired cleared software latch |
| Native acknowledgement | Not established without broader peripheral RE (forbidden here) |
| Repeated same-type resets | Sticky bits often do not edge-trigger per reset without clear |
| Availability before extension access | Even a valid read would still need a software consumer earlier than today’s check — circling back toward a startup boundary |
| Writable companion | Forbidden by H1G1 ownership blocker |

## Conclusion

No verified read-only peripheral reset-status signal meets the ownership and “new reset vs retained indication” bar under this limited assessment. **Do not** recommend SRC_SRSR (or similar) as the correction vehicle.

Primary decision remains startup-initialization feasibility (Candidate B), not reset-signal feasibility.
