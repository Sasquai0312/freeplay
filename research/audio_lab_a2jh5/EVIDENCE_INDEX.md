# A2J-H5 evidence index

| Path | Role |
|---|---|
| `BASELINE_PROVENANCE.md` | Tokens + commits |
| `EFFECTIVE_SOURCE_MANIFEST.tsv` | Build overlays/hashes |
| `REPRODUCIBLE_BUILD.md` | H4 recipe |
| `MATCHED_FIXTURE_MANIFEST.tsv` | Snap/GAR/SD hashes |
| `FIXTURE_RECOVERY.md` | Recovered vs missing |
| `INTEGRATED_ACCEPTANCE_MATRIX.tsv` | Full matrix |
| `evidence/acceptance_merged.json` | Machine-readable results |
| `evidence/seven_labs.json` | A02–A08 |
| `evidence/g6d_scale_seed.log` | A11–A13 |
| `evidence/H5-B1*_steps.json` | Apply note digests |
| `evidence/a2jh2a_regression.log` | Startup/rollover |
| `/tmp/a2jh5-frozen/` | Frozen PPF + map + md |
| `/tmp/a2jh5-{work,miss,s16,s32,...}/` | Matched snaps |
| `tools/a2jh5_acceptance.py` | Primary harness |
| `tools/a2jh5_seven_labs.py` | Seven-lab depth |

Commands are recorded in the matrix `command` column and in `REPRODUCIBLE_BUILD.md`.
