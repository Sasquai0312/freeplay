# Mod compatibility (H5-A16) — BLOCKED

1. Regenerated `rebuild/export/functions.tsv` stub from frozen `link.map` (cosmetic `boot.fnnames` only; also copied to `fixtures/functions.tsv`).
2. `vdev_mod.py` stages successfully, then fails: `KeyError: 'cfw_lfo_out'`.
3. Frozen H4 `link.map` lists many `cfw_lfo_*` / `cfw_mod_*` symbols but **not** `cfw_lfo_out` (present in `cfw/src/mod.c` source, not exported in this link map).
4. Per authorization: do not fabricate symbol mappings; retain H5-A16 BLOCKED.
5. Required artifact: a verified link map (or Ghidra export) that includes the `cfw_lfo_out` address used by `vdev_mod.link_symbol`, without inventing mappings.
