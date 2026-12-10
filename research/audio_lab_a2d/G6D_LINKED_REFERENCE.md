# G6D linked reference (L0)

## Method

Isolated worktree at `5fbdddf` (`/tmp/freeplay-g6d`).  
`tools/dry_link_measure.py` compiles cave+ext sources with production flags and links via `cfw/tools/link.py` (GC on, production `gc_keep`). No PPF written.

## Measured

| Region | Size | Capacity | Free |
|---|---:|---:|---:|
| Cave | **15910** | 16384 | 474 |
| Extension | **61276** | 65536 | 4260 |
| Reserve policy | 2048 | — | kept |
| Feature budget | **2212** | — | 4260−2048 |

Writable `.data`/`.bss` in patch objects: **rejected** by linker (unchanged policy).

## Reconciliation

Matches G6D executive summary exactly (ext 61 276 / free 4 260 / budget 2 212 / cave 15 910). No discrepancy to explain before L1–L4 deltas.

Artifacts: `results/L0/L0_report.json`, `L0_link.map`, `L0_ext.bin`.
