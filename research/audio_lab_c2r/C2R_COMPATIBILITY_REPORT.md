# C2-R compatibility report

## A. Status and decision

| Item | Value |
|---|---|
| Decision | **`C2_COMPATIBILITY_PARTIAL`** |
| TBB at F1int `0x601959e6` | **VERIFIER_LIMITATION** (table structurally safe) |
| C2 production adoption | **No** — C1 `irmerge` remains the only approved codegen |
| Production `verify.py` | **Unchanged** (`30019d8d…`) |
| Reserve | **2 048 B kept** |
| Features | No removals |

## B. Provenance

| Ref | SHA |
|---|---|
| Research worktree tip (A2I frozen hardening) | `2e400d50024f0291aa9afc13631dd3b2134d3c8f` |
| G6D | `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c` |
| Branch | `cursor/audio-lab-c2r-verifier-compatibility` |
| Clang / LLVM | 18.1.3 |

## C. Failure reproduction (A2F C2 / F1int)

- Codegen: `CFW_EXT_CODEGEN=irint` via `f1_build_ir_codegen.patch`.
- Linked size: **59 704 B**.
- Production message: `ERROR: 0x601959e6: tbb table could not be sized` in `cfw_lfo_input`.
- Slice/menu historical record: **43/43** still passed under that FAIL (A2F build log).
- Root cause: Capstone mnemonic `cmp.w` is not tracked by `verify.sweep`; heuristic then consumes pad byte `0x00` → `end <= t0`.
- Details: `C2_FAILURE_ANALYSIS.md`, `JUMP_TABLE_VALIDATION.md`.

## D. Jump-table validation

Five-entry TBB after `cmp.w sl, #4` / `bhi`: all targets halfword-aligned Thumb inside the function; index domain `{0..4}`. **Not unsafe codegen** for this site. See `JUMP_TABLE_VALIDATION.md`.

## E. Production-compatible alternatives (verify.py frozen)

| Lever | Effect on F1 | Effect on F6i | Verifier |
|---|---|---|---|
| `-fno-jump-tables` only at bitcode→`.o` | No change (identical hash) | No change | — |
| `-fno-jump-tables` on **CFLAGS** (C→bc + codegen) | 60 112 B; **0** tbb; sweep PASS | 62 984 B; **0** tbb; sweep PASS | Unchanged |
| Leave irint as-is on F6i | — | **62 648 B**; 18 tbb sites; sweep PASS | Unchanged |

LFO-only attribute / selective opts: feasible in principle at C compile of `lfoui.c`, but irint internalization inflates `cfw_lfo_input` on F1; CFLAGS-wide nojumps is the measured whole-extension lever.

## F. Capacity vs frozen C1 A2I

| Build | Ext B | Margin vs 63 488 |
|---|---|---|
| Frozen C1 A2I | **63 468** | +20 |
| C2 irint | **62 648** | +840 |
| C2 + nojumps CFLAGS | **62 984** | +504 |

Preferred ≥512 extra margin: satisfied by plain F6i C2. **Not a license to adopt C2 or weaken safety.**

## G. Experimental verifier (research only)

`tools/experimental_verify_tbb.py` mirrors production `sweep` but also records `cmp.w` immediate bounds. On F1int `cfw_lfo_input`:

- production_cmp_only_errors: `[0x601959e6: tbb table could not be sized]`
- experimental_cmp_w_errors: `[]`

Negative fixtures: `tools/gen_neg_fixtures.py` / `fixtures/`. **Do not merge this into `cfw/tools/verify.py`.**

## H. Blockers / residuals (why PARTIAL, not OFFLINE_VALIDATED or SUPPORTED)

- F1-class irint still **FAIL**s unchanged production verify.
- F6-class irint clears static tbb sizing here, but full Unicorn end-to-end verify was not closed in this environment (known hang risk).
- Owner policy: no C2 adoption in this phase.
- Allocator / interrupt / warm-reset residuals from A2I remain open (see `A2J_IMPLEMENTATION_RECOMMENDATION.md`).

## I. Shredding

Every research `.ppf` produced under `/tmp/c2r-out-*` and `/tmp/c2r-build/FORBIDDEN_PPF/` was shredded (`shred -u` or zeroed). Measurements retained from `link.map`, reports, and ELF/objects only.
