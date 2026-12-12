# C2-R evidence index

## Decision

`C2_COMPATIBILITY_PARTIAL` — tbb verdict **VERIFIER_LIMITATION**. C2 **not adopted**.

## Primary documents

| Doc | Content |
|---|---|
| `C2_FAILURE_ANALYSIS.md` | F1int reproduction, toolchain, `cmp` vs `cmp.w` root cause |
| `JUMP_TABLE_VALIDATION.md` | Independent table validation (targets, bounds, Thumb) |
| `LINKED_RESOURCE_MEASUREMENTS.md` | C1 A2I vs C2 sizes and margins |
| `ACCEPTANCE_GATE_MATRIX.md` | Gates G1–G10 |
| `C2R_COMPATIBILITY_REPORT.md` | Sections A–G narrative |
| `A2J_IMPLEMENTATION_RECOMMENDATION.md` | Planning only for next capacity work |
| `results/measurements.json` | Machine-readable sizes |
| `fixtures/` | Experimental verifier fixture notes + negative blob generator |

## Tooling (research only)

| Path | Role |
|---|---|
| `tools/experimental_verify_tbb.py` | cmp.w-aware sweep; does not replace `verify.py` |
| `tools/c2r_a2i_build.sh` | F6 A2I irmerge/irint builds; shreds `.ppf` |
| `tools/c2r_build.sh` | Earlier F0/F6 helper; shreds `.ppf` |
| `tools/gen_neg_fixtures.py` | Synthetic negative tbb blob |

## External / transient artifacts (not committed)

| Path | Content |
|---|---|
| `/tmp/a2f-build/F1int/` | Historical A2F F1int objects + map (59 704 B) |
| `/tmp/c2r-out-F6c1/` | Rebuilt frozen C1 A2I (63 468 B) |
| `/tmp/c2r-out-F6int/` | A2I F6 + irint (62 648 B) |
| `/tmp/c2r-out-F6_noj_cflags/` | A2I F6 + irint + `-fno-jump-tables` (62 984 B) |
| `/tmp/c2r-out-F1_noj_cflags/` | F1 irint + nojumps (60 112 B) |
| `/tmp/c2r-build/evidence/` | Sweep repro logs, experimental verifier output |

## Hashes (selected)

| Artifact | SHA-256 (prefix) |
|---|---|
| Production `verify.py` | `30019d8d…` |
| F1int image (historical) | `9f0dd602…64c7` |
| F6i C1 | `6caa65a6…9fce` |
| F6i C2 irint | `f3316347…00a0` |
| Stock `PlayPlus_v1.3.0.ppf` | `535a903d…4876` |

## Reproduction (no flash)

```bash
# Focused production sweep on F1int cfw_lfo_input (from retained .o + map VMA)
# See /tmp/c2r-build/evidence/F1int_tbb_sweep_repro.txt

# Experimental cmp.w-aware check (requires a reconstructed ppf; shred after)
python3 research/audio_lab_c2r/tools/experimental_verify_tbb.py <ppf> 0x60195878 0x60197b18

# A2I F6 C2 research build (shreds ppf)
bash research/audio_lab_c2r/tools/c2r_a2i_build.sh irint /tmp/c2r-wt-X /tmp/c2r-out-X
```
