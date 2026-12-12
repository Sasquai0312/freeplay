# Experimental TBB fixtures (research only)

Positive case (historical F1int `cfw_lfo_input`): reconstruct from A2F `PlayPlus_FreePlay_01.patch.json` (sha `9f0dd602…`).
- Production sweep: FAIL `tbb could not be sized` at `0x601959e6` (`cmp.w` ignored).
- Experimental `cmp.w`-aware sweep: sizes table at `0x601959ea` (5 entries).

Negative intent: experimental tool must not clear unrelated errors; must not whitelist `cfw_lfo_input` by name.
Production `cfw/tools/verify.py` is never modified.
