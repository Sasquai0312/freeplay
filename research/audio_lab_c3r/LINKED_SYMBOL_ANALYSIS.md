# C3-R linked symbol analysis

Source map: `/tmp/c3r-out-base/link.map`, SHA-256 `667c5ba9555ddc44824f8d3ad8e7588e6d7bebaa8214d5a73279ea9162df2f39`. This is the reproduced A2J-A image. Addresses below are the section start. Thumb symbols in the map are the section start plus one.

## Largest extension sections

| Bytes | Address | Section |
|---:|---|---|
| 5,392 | `0x6019afb8` | `.text.do_generate` |
| 4,912 | `0x60192804` | `.text.cfw_pages_render` |
| 4,053 | `0x6019e9f2` | `.rodata.str1.1` |
| 3,984 | `0x6019596c` | `.text.cfw_lfo_input` |
| 3,700 | `0x6019d77c` | `.text.cfw_genesis_render` |
| 2,508 | `0x60196c14` | `.text.cfw_lfo_render` |
| 2,236 | `0x601919c8` | `.text.cfw_pages_tick` |
| 2,032 | `0x60195084` | `.text.cfw_mod_tick` |
| 1,932 | `0x60197fc0` | `.text.cfw_slicer_render` |
| 1,312 | `0x6019143c` | `.text.cfw_startend_render` |
| 1,288 | `0x6019a0f0` | `.text.genesis_midi_apply_ex` |
| 1,092 | `0x6019cbd4` | `.text.do_apply` |
| 996 | `0x60190c4c` | `.text.cfw_export_slices` |
| 932 | `0x6019d19c` | `.text.adjust` |
| 890 | `0x60198fe0` | `.text.gen_arp` |
| 808 | `0x6019aa08` | `.text.genesis_audio_step` |
| 728 | `0x60194ae0` | `.text.cfw_mod_block` |
| 624 | `0x60191088` | `.text.cfw_startend_tick` |
| 604 | `0x60199e14` | `.text.genesis_midi_restore` |
| 540 | `0x60194018` | `.text.cfw_colors_tick` |

These sections are live features. None was removed. `cfw_lfo_input` is large because global `-fno-jump-tables` replaced the tables the verifier cannot size. That growth is the condition that made the current image pass.

## Audio Lab symbols

| Section | Bytes | Symbol address |
|---|---:|---|
| `.text.genesis_audio_get` | 156 | `0x6019a759` |
| `.text.genesis_audio_source_matches` | 24 | `0x6019a7f5` |
| `.text.genesis_audio_begin` | 440 | `0x6019a851` |
| `.text.genesis_audio_step` | 808 | `0x6019aa09` |
| `.text.genesis_audio_cancel` | 16 | `0x6019ad31` |
| `.text.generate_audio` | 396 | `0x6019c531` |

`gc_keep` names all five `genesis_audio_*` symbols. The Apply pacers in `c2s_native_apply_vdev.py`, `c2a_native_apply_vdev.py`, `a2i_native_apply_vdev.py`, and `a2g_audio_lab_vdev.py` bind `genesis_audio_step` by that name. C2-A measured the cost of keeping all five versus keeping none as 72 bytes on the pre-A2J-A image, and rejected dropping all five because the pacer then misses the symbol and the full Apply run was 261/263.

## Duplicate bodies

Capstone 5.0.7 disassembled every `.text*` section of `/tmp/c3r-out-base/rt1062_ext_merged.o`. Bodies of at least eight instructions were hashed with the mnemonic and operand text. Result: 197 such functions, 0 duplicate groups.

`.rodata.str1.1` in the same object is 4,053 bytes. It contains 171 NUL-terminated strings of at least 8 bytes, all unique. The linker already merged that section. There is no second copy of a long string to delete.

## What was not a recovery candidate

`ld.lld` is invoked by `lld_crosscheck` at `-O0` to compare a blob with the `link.py` image. `a2ja_build.sh` sets `CFW_SKIP_LLD=1`. The comment in `build.py` records that Clang 18 extension layouts disagree with `ld.lld`. Turning the crosscheck back on would not shrink `link.py`'s image. An `-O2` LLD layout would be a different linker, and this phase did not build one.

`irint` already runs `internalize` and `globaldce` on every symbol outside the hooks, entry points, cave references, and `gc_keep`. Further internalization has one new lever that still leaves the pacer symbol in place: keep only `genesis_audio_step`. That measurement is `step_keep` in `CAPACITY_MEASUREMENTS.md`.

The 70 bytes between the section sum (63,214) and the span (63,284) are inter-section padding. They are not a contiguous free region.
