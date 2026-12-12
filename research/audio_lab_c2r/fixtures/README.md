# C2-R experimental verifier fixtures

Positive/negative fixtures for `tools/experimental_verify_tbb.py`.
These are **research-only**. Production `cfw/tools/verify.py` is unchanged.

## Positive (should pass experimental cmp.w-aware sweep)

| ID | Source | Range | Notes |
|---|---|---|---|
| `pos_f1int_lfo_cmp_w` | A2F F1int `cfw_lfo_input` | `0x60195878..0x60197b18` | Production FAIL at `0x601959e6`; experimental PASS once `cmp.w sl,#4` is tracked |
| `pos_f6int_lfo` | A2I F6+irint `cfw_lfo_input` | map-local | Production and experimental both PASS (no unsized tbb) |

Rebuild ranges from retained `link.map` + `rt1062_ext_merged.o` under `/tmp/c2r-out-*` (transient). Do not commit `.ppf` files.

## Negative (must keep failing)

| ID | Construction | Expected |
|---|---|---|
| `neg_zero_entry_unsized` | Synthetic `tbb` with no preceding `cmp`/`cmp.w` and a `0x00` table byte that forces `end<=t0` | Both production and experimental FAIL |
| `neg_oob_index` | `tbb` without a bounding compare | Experimental must **not** invent a size; heuristic fail-closed remains |

Generate synthetic negatives with `tools/gen_neg_fixtures.py` when extending the helper; none are required to keep production verify frozen.
