# A2D Evidence Index

| ID | Claim | Location |
|---|---|---|
| A2D-E1 | Baselines verified | `results/a2d_env.txt` |
| A2D-E2 | A2C freeze/repro PASS | `results/a2c_frozen.txt`, `a2c_repro.txt` |
| A2D-E3 | `ld.lld` 18.1.3 installed; hash | `TOOLCHAIN_RESOLUTION.md`, `a2d_env.txt` |
| A2D-E4 | L0 ext 61276 / budget 2212 | `results/L0/L0_report.json` |
| A2D-E5 | L1–L4 linked deltas | `results/L*/**_report.json`, `INCREMENTAL_LINKED_FOOTPRINT.md` |
| A2D-E6 | Rhythm symbols GC-retained | L1–L4 reports `retained_experimental_symbols` |
| A2D-E7 | Session sizeof 104 | `offline_rhythm_e2e.txt` |
| A2D-E8 | `alr_process` stack 128 | `results/stack_usage.txt` |
| A2D-E9 | Host E2E F1 match | `results/offline_rhythm_e2e.txt` |
| A2D-E10 | Stock PPF missing | `a2d_env.txt`; A2A probe notes |
| A2D-E11 | `fw_operator_new` pattern | `NATIVE_ALLOCATOR_EVIDENCE.md`; G5C.3 |
| A2D-E12 | G6D worktree dry-link tool | `tools/dry_link_measure.py` |
