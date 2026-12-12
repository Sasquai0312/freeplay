# C2-S WP2: `-fno-jump-tables` scope matrix

Toolchain: Clang/LLVM 18.1.3. A2I F6 integration @ `2e400d5`. Cap **63 488 B** (2 048 reserve kept).

| Mode | Codegen | `-fno-jump-tables` scope | Ext B | Δ vs C1 (63468) | Margin | tbb/tbh count |
|---|---|---|---|---|---|---|
| **c1** (reference) | irmerge | off | **63 468** | 0 | **+20** | 19 |
| c2 | irint | off | 62 648 | −820 | +840 | 18 |
| **c2noj** (primary candidate) | irint | **global C→bc + codegen** (`CFW_EXT_CFLAGS`) | **62 984** | **−484** | **+504** | **0** |
| c2noj_keep | irint | global + `gc_keep` audio symbols | 63 056 | −412 | +432 | 0 |
| c2noj_lfo | irint | C→bc only `*lfo*` + codegen flag | 62 664 | −804 | +824 | ≈c2 (see notes) |
| c2noj_lfo_bc | irint | C→bc only `*lfo*` | 62 664 | −804 | +824 | identical to lfo |
| c1noj | irmerge | global C→bc + codegen | 63 824 | **+356** | **−336** | n/a (over budget) |

## Findings

1. **Meaningful capacity recovery with zero jump tables requires global `-fno-jump-tables` on CFLAGS for both C→bitcode and final codegen** under `irint` (matches C2-R).
2. **Final-codegen-only / selective C→bc on `lfoui.c` alone is effectively insufficient** for eliminating extension-wide tables: `c2noj_lfo` and `c2noj_lfo_bc` produced **byte-identical** images (sha `9dd7feb1…`), only +16 B vs raw C2 — confirming C2-R’s note that bitcode→object nojump is a no-op when IR was built without the flag.
3. **Narrowest verified configuration that achieves the capacity goal:** global `irint` + `-fno-jump-tables` (**c2noj**). TU-selective application does not replace it.
4. **C1 + nojump increases size** (63 824) and is **rejected** as a capacity strategy.
5. Keeping Audio Lab symbols named under irint (`gc_keep`) costs **+72 B** vs c2noj; used only so the Apply harness can bind hooks. Production adoption decision should treat **62 984** as the capacity headline unless named audio symbols are required for other reasons.

## Performance / control-flow implications (static)

- Jump tables become compare/branch chains → larger `cfw_lfo_input` and related switchy functions; overall still net smaller under irint internalization.
- No claim of cycle-accurate equivalence; behavioural evidence is via emu_slice + Native Apply (see closeout).
