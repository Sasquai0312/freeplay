# A2B evidence index

| ID | Claim | Evidence |
|---|---|---|
| A2B-E1 | A0/A1/A2A full SHAs | `results/a2b_env.txt` |
| A2B-E2 | G6D tip SHA / 0.2h budget | `5fbdddf…`; `research/g6d/00_executive_summary.md` |
| A2B-E3 | Frozen A1 acceptance | `results/a1_frozen_eval_report.json` |
| A2B-E4 | Play+ ABI | `cfw/targets/playplus-1.3.0/target.json` |
| A2B-E5 | Ext/cave/ram bounds | `target.json`, `target.h` `CFW_EXT_*` |
| A2B-E6 | Thumb core text 5686 | `results/thumb_link_sizes.txt` |
| A2B-E7 | Linked ELF blocked | `results/thumb_link_status.txt` |
| A2B-E8 | Feature budget 2212 | G6D executive summary |
| A2B-E9 | cfw_ram 256 full | `symbols.ld` / G6D |
| A2B-E10 | Scratch 41280 | A1 `al_scratch_bytes`; harness print |
| A2B-E11 | Profile host timings | `results/profiles/profile_report.txt` |
| A2B-E12 | Cost host timings | `results/cost_report.txt` |
| A2B-E13 | Harness mock e2e | `make test` |
| A2B-E14 | `>> 15` unit check | `tests/test_a2b_harness.c` |
| A2B-E15 | No PPF/unicorn | `results/a2b_env.txt` |
| A2B-E16 | Forbidden audio out | `fw_audio_out` `0x2000281c` |
