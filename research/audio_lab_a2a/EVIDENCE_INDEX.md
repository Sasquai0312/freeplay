# A2A evidence index

| ID | Claim | Evidence |
|---|---|---|
| A2A-E1 | A0 baseline commit | `e46de7a442afc7cb4e66a64c8a73ca2c29e9328f` |
| A2A-E2 | A1 baseline commit | `76eeccabbd41d41d4f08aec8c37acb3d0e93b744` |
| A2A-E3 | Frozen A1 acceptance | `results/a1_frozen_eval_report.json` |
| A2A-E4 | Pool entry offsets | `cfw/targets/playplus-1.3.0/target.h` |
| A2A-E5 | `cfw_pool_sample` fills planar sample | `cfw/src/sliceview.c:75-90` |
| A2A-E6 | Export writes pool PCM to WAV | `cfw/src/export.c` `write_wav` |
| A2A-E7 | Emulator pool walk pattern | `cfw/tests/vdev_export.py` `entry`/`pcm` |
| A2A-E8 | File open/read/close symbols | `symbols.ld` `0x600aa8d1` / `921` / `895` |
| A2A-E9 | No seek symbol | Play+ `symbols.ld` search empty for lseek |
| A2A-E10 | Play+ Thumb ABI | `target.json` cpu flags |
| A2A-E11 | Thumb object sizes | `results/thumb_sizes.txt` (~5686 B `-Oz` text sum) |
| A2A-E12 | Thumb undef / ELF | `results/thumb_undef_*.txt`, `thumb_elf_header.txt` |
| A2A-E13 | vdev probe blocked | `results/vdev_probe_status.txt` |
| A2A-E14 | Adapter tests | `make test` → `test_a2a_acquisition: ok` |
| A2A-E15 | Forbidden mix buffer | A0 map; `fw_audio_out` `0x2000281c` |
| A2A-E16 | Env | `results/a2a_env.txt` |
| A2A-E17 | Start/End → frame via `pos * frames >> 15` | `export.c`, `slicer.c`, `startend.c` |
| A2A-E18 | Voice `RD_DATA` shares pool `ch[0]` | `mod.c`; `target.h` `RD_*` |
| A2A-E19 | `vdev_export` pool byte-compare harness | `cfw/tests/vdev_export.py` |
| A2A-E20 | File modes / 0x70 handle; no Play+ CFW_USB | CFW sources; Play+ `target.h` |
| A2A-E21 | Dir APIs `fw_f_opendir`/`readdir`/`mkdir` | Play+ `symbols.ld` |
