# C2-A updated development baseline (offline)

| Field | Value |
|---|---|
| Status | **Adopted offline** — `C2A_BASELINE_ADOPTED_OFFLINE` |
| Configuration | `irint` + global `-fno-jump-tables` + Audio Lab `gc_keep` (**c2noj_keep**) |
| Linked size | **63 056 B** (margin **+432**) |
| tbb/tbh | **0** |
| ppf sha256 | `4485aa14846ca020181290f01e0e5e18a3cb4b4ade790a75e64f78da09fb70e0` |
| C1 reference | Preserved at 63 468 B / `6caa65a6…` (not discarded) |
| Verifier | Production unchanged |
| Build | `C2A_KEEP_PPF=1 bash research/audio_lab_c2a/tools/c2a_build.sh c2noj_keep <wt> <out>` |

## What “adoption” means here

- Default **research/development** firmware configuration for subsequent Audio Lab offline work on this branch lineage.
- Does **not** authorize packaging, flashing, main merge, production release, A2J, or P2.

## c2noj note

Smaller `c2noj` (62 984 B) remains a documented capacity ceiling probe but **failed** full Apply (261/263) under current harness constraints; not the adopted baseline.
