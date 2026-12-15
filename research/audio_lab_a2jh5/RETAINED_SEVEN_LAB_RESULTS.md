# A2J-H5 retained seven-lab results

| ID | Lab | Result | Evidence |
|---|---|---|---|
| H5-A01 | Cold-start Genesis | **PASS** | matched snap + UI |
| H5-A02 | Melody | **PASS** | `goto_lab(0)` + Generate `nev=40` |
| H5-A03 | Euclidean | **PASS** | `nev=5` |
| H5-A04 | Arpeggiator | **PASS** | `nev=64` |
| H5-A05 | Turing | **PASS** | `nev=32` |
| H5-A06 | Markov | **PASS** | `nev=29` |
| H5-A07 | Mutation | **PASS** | requires source notes; melody Apply then Mutate `nev=40` |
| H5-A08 | Chord Progression | **PASS** | native major inherit; preview `nev=4` Maj progression |
| H5-A09 | Lab+ eight labs | **PASS** | seen `[0..7]` |
| H5-A10 | Active-lab retention | **PASS** | |
| H5-A11..A13 | Scale/seed/accel | **PASS** | `g6d_scale_seed.py` on H4 snap |
| H5-A14 | 16/32/64 | **PASS** | matched `s16`/`s32`/`s64` |
| H5-A15 | Native note edit | **PASS** | `write_step` |
| H5-A16 | Mod compatibility | **BLOCKED** | `functions.tsv` missing |

Artifact: `evidence/seven_labs.json`, `evidence/g6d_scale_seed.log`.
