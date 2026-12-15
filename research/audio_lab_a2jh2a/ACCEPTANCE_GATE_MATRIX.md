# A2J-H2A acceptance gates

| Gate | Result | Evidence class |
|---|---|---|
| H2A-A01 Exact baseline | **PASS** | Frozen PPF hash |
| H2A-A02 Matched fixtures | **PASS** | Snap/GAR digests |
| H2A-A03 Original abandonment | **PASS** | `original_defect_repro.json` |
| H2A-A04 Original recovery unlock | **PASS** | same |
| H2A-A05 Target-specific contract | **PASS** | `TARGET_SCOPE_AUDIT.md` |
| H2A-A06 Minimal correction | **PASS** | `CORRECTION_DIFF.md` (−8 B) |
| H2A-A07 Owners survive rollover | **PASS** | H2A04–07,14 |
| H2A-A08 No abandonment | **PASS** | `abandoned_core=[]` |
| H2A-A09 No replacement allocs | **PASS** | H2A14 free stable |
| H2A-A10 Recovery survives | **PASS** | H2A09 |
| H2A-A11 Apply blocked when locked | **PASS** | H2A09 steps unchanged |
| H2A-A12 Snapshot/preview | **PASS** | H2A06/07 |
| H2A-A13 Repeated rollover | **PASS** | H2A14 |
| H2A-A14 Cold-start | **PASS** | H2A19 |
| H2A-A15 Synthetic retained startup | **PASS** | H2A17/18 |
| H2A-A16 Layout mismatch | **PASS** | H2A16 |
| H2A-A17 Mod predicate | **PASS** | characterized |
| H2A-A18 Musical functionality | **PARTIAL** | core PASS; H1G3A gaps remain |
| H2A-A19 Verifier | **PASS** | 43/43 |
| H2A-A20 Full reserve | **PASS** | 2048 untouched |
| H2A-A21 Reset-bypass residual | **PASS** | recorded deferred |
| H2A-A22 Independent blockers | **PASS** | preserved |

Matrix TSV: `ROLLOVER_REGRESSION_RESULTS.tsv` (H2A11 PARTIAL only for playback proof).
