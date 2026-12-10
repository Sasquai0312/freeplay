# Evidence index

| ID | Claim | Evidence |
|---|---|---|
| E1 | Latest Genesis tip used for A0 | Git `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c` on `cursor/g6d-scale-and-seed-f3f4` |
| E2 | Hardware-validated production baseline | `1.3.0-FreePlay0.2g` on `cursor/g6b1-transaction-and-size-hardening` (`1feae32`), decision `READY_FOR_CONTROLLED_ALPHA2_HARDWARE_TEST_RESTRICTED` (`research/g6b1/00_executive_summary.md`) |
| E3 | Post-remediation tip (not yet owner-closed as unrestricted) | `1.3.0-FreePlay0.2h` G6D (`research/g6d/00_executive_summary.md`), decision `READY_FOR_TARGETED_OWNER_RETEST` |
| E4 | Cortex-M7 hard-float Thumb target | `cfw/targets/playplus-1.3.0/target.json` `cpu`: `thumbv7em-none-eabihf`, `-mcpu=cortex-m7`, `-mfloat-abi=hard` |
| E5 | Extension capacity 64 KiB at `0x60190B00` | `target.h` `CFW_EXT_BASE` / `CFW_EXT_MAX`; `target.json` `ext` |
| E6 | 0.2h production free extension 4,260; reserve 2,048; feature budget 2,212 | `research/g6d/00_executive_summary.md` |
| E7 | Cave 15,910 / 16,384 free 474 | same |
| E8 | Static CFW RAM 256 / 256 | `slice.h` `_Static_assert(sizeof(struct cfw_state) <= 256)` |
| E9 | Pool sample is planar int16 with rate and frames | `slice.h` `struct sample`; `sliceview.c` `cfw_pool_sample` |
| E10 | Pool entry layout | `target.h` `POOL_*`, `ENT_CH_BEGIN`, `ENT_FRAMES`, `ENT_RATE`, `ENT_NAME` |
| E11 | Waveform UI and Slice→To Folder already read pool PCM read-only | `sliceview.c` `cfw_draw_wave`; `export.c` `write_wav` |
| E12 | Voice reader exposes live PCM pointer during playback | `target.h` `RD_DATA`; `mod.c` compares `PTR(rd, RD_DATA)` to `smp->ch[0]` |
| E13 | SD file APIs used by CFW | `fw_file_open` / `fw_file_read` / `fw_file_write` / `fw_file_close` in `export.c`, `mod.c`, `screen.c` |
| E14 | Project tempo float at `project+0x1f0` | `target.h` `PROJ_TEMPO`; `tap.c`, `mod.c` |
| E15 | Genesis event model | `genesis/include/genesis.h` `gen_event` |
| E16 | Apply policies and tick mapping | `cfw/src/genesis_adapt.h` |
| E17 | Scale filter / Native Src interaction | `research/g6d/09_native_scale_interaction.md`; `cfw/src/genesis_ui.c` |
| E18 | Host DSP 13/13 fixtures | `host/results/summary.txt` after `python3 host/run_host_tests.py` |
| E19 | Audio IRQ edit lock | `slice.c` `cfw_edit_lock` / `fw_edit_lock_depth` |
| E20 | Audio out block size 2×128 int16 stereo | `target.h` `AUDIO_OUT_FRAMES` |
| E21 | No CFW `f_lseek` symbol on Play+ 1.3.0 | `symbols.ld` file API set; sample-map follow-up |
| E22 | Apply rejects off-grid ticks; channel not stored | `genesis_adapt.c` validate; `research/g1b` microtiming off |
| E23 | External MIDI-only Apply gate | `genesis_midi_validate_track` type==1 && inst==0 |
| E24 | No watchdog docs/symbols in tree | repo-wide search empty; `alive_ms` is reboot detect only |
| E25 | Audio IRQ path must stay short | `docs/DEVELOPING.md`; `cfw_reader_gain` / edit lock |

Host fixture binaries are regenerated and gitignored. Source under `host/` is the reproducible evidence for E18.
