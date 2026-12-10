# A2C Evidence Index

| ID | Claim | Location |
|---|---|---|
| A2C-E1 | Baselines A0/A1/A2A/A2B/G6D full SHAs | `results/a2c_env.txt` |
| A2C-E2 | A2B freeze + repro PASS | `results/a2b_frozen_console.txt`, `results/a2b_repro_console.txt` |
| A2C-E3 | A1 core Oz text 5686; +acq 6546 | `results/a2b_thumb_link_sizes.txt` |
| A2C-E4 | Feature budget 2212; cfw_ram 256 full | G6D `00_executive_summary.md`; A2B maps |
| A2C-E5 | Scratch 41280 | A2B harness / A1 |
| A2C-E6 | Linked ELF BLOCKED (no ARM ld.lld) | `results/a2b_thumb_link_status.txt`, `results/thumb_link_status.txt` |
| A2C-E7 | `fw_operator_new`; heap accept ranges | `cfw/src/pages.c` `pg_valid`; genesis_ui |
| A2C-E8 | No general free for operator_new objects | Play+ symbols / CFW sources |
| A2C-E9 | No module loader / overlay | CFW tree + docs search |
| A2C-E10 | `cfw_draw_wave` viz only; `cfw_env_gain` playback | `sliceview.c`, `mod.c` |
| A2C-E11 | Rhythm Oz text 924; state 80; clean F1=1.0 | `results/thumb_sizes.txt`, `state_sizes.txt`, `rhythm_eval.txt` |
| A2C-E12 | Pitch Oz text 1718; state 2144; bass F1=1.0; melody 0.55 | `results/pitch_eval.txt`, thumb sizes |
| A2C-E13 | G5E opt history; LTO rejected | `research/g5e/03_optimization_experiments.md` |
| A2C-E14 | Sample import ≠ MIDI import | `cfw/src/export.c`; no SMF importer found |

## Established blockers preserved

See phase brief §3 — all retained (Thumb HF M7; budgets; RAM; link; acq; timing UNKNOWN; coop; Apply unsupported; external MIDI initial dest; no per-event channel; CFW_USB unset; no `fw_audio_out` PCM).
