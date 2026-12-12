# C2-R acceptance gate matrix

| Gate | Question | Result | Evidence |
|---|---|---|---|
| G1 Reproduce F1int failure | Exact `tbb could not be sized` at `cfw_lfo_input`? | **PASS** | `C2_FAILURE_ANALYSIS.md`; `results/` / `/tmp/c2r-build/evidence/F1int_tbb_sweep_repro.txt` |
| G2 Jump-table safety | Structurally well-formed + bounds-checked? | **PASS (site)** | `JUMP_TABLE_VALIDATION.md` — verdict **VERIFIER_LIMITATION**, not unsafe codegen |
| G3 Production verify unchanged | `cfw/tools/verify.py` hash stable? | **PASS** | `30019d8d…` on all builds |
| G4 Production-compatible opts | Alternatives without touching verify.py? | **PASS** | `-fno-jump-tables` on CFLAGS clears all tbb; sizes in `LINKED_RESOURCE_MEASUREMENTS.md` |
| G5 Capacity vs frozen C1 A2I | Measure F6i C2 vs 63 468 / limit 63 488? | **PASS** | C2 **62 648** (−820, margin +840); nojump **62 984** (margin +504) |
| G6 Preferred margin ≥512 | Goal, not a license to weaken safety | **PASS (irint)** / **NEAR (nojumps)** | +840 / +504 |
| G7 No C2 adoption | C2 not merged to production build path? | **PASS** | C1-only patch remains production; research under `audio_lab_c2r/` only |
| G8 No packaging / flashing | `.ppf` shredded? | **PASS** | Provenance `no_ppf_retained=0`; FORBIDDEN paths shredded |
| G9 Full emu verify F6+C2 | Unicorn 43/43 in this environment? | **PARTIAL** | Historical F1int Slice/menu 43/43 with tbb FAIL; standalone unicorn often hangs here (A2I note). Static tbb sweep PASS for F6+C2 |
| G10 Experimental verifier | Separate tool + fixtures only? | **PASS** | `tools/experimental_verify_tbb.py`; no production edit |

## Decision

**`C2_COMPATIBILITY_PARTIAL`**

Rationale: the original F1int rejection is a verified **verifier limitation** on a safe table; A2I F6+C2 clears production tbb sizing and frees ~820 B; but C2 is **not** authorized for production adoption, F1-class irint still fails unchanged `verify.py`, and full emu closure for F6+C2 was not completed in this environment.
