# A2J-H5 failure triage

| Observation | Classification | Action |
|---|---|---|
| Initial A02–A08 FAIL (`open_audio=False`) | **Harness defect** | Fixed via `goto_lab` + Generate (`a2jh5_seven_labs.py`) |
| H2A07 hash `882377695` vs `0x349803df` | **Harness defect** | Same u32; comparison fixed in `a2jh2a_regression.py` |
| H5-C13 Fail-4 | **Unresolved / partial harness** | Exact restored-state assert incomplete |
| H5-D12 heap-preflight | **Missing harness dependency** | No 592B inject; not substituted with missing GAR |
| H5-E06..E12 | **Fixture incompatibility** | Gamma/Delta/Save SD not recovered |
| H5-A16 Mod | **Missing dependency** | `functions.tsv` absent |
| H5-B12 sens mismatch | **Harness defect / incomplete poke** | Record sens not changed |
| H5-C02 occupied confirm | **Unresolved cause / UI timing** | confirm flag not observed |

No demonstrated firmware regression established on the frozen H4 image.
