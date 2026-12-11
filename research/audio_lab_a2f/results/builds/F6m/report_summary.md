# PlayPlus_FreePlay_01.ppf: byte-level diff summary

| | |
|---|---|
| Device | Polyend Play+ |
| Input | `PlayPlus_v1.3.0.ppf` SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| Output | `PlayPlus_FreePlay_01.ppf` SHA-256 `aa432e802516c5a1b0f88f4169395a9fd31c92a21b516e1b0f8c0e285ef20d95` |
| File size | 4098017 -> 4275883 bytes |
| Changed | 14797 data bytes in 1016 existing HEX records (data and checksum only) |
| Inserted | 3952 new data records at `0x60190b00..0x601a01fc`, file lines 93000..96952; all other lines identical |
| Bytes outside cave+hooks | 0 |

## Image rt1062

- Code cave `0x6018ca40..0x60190866` (15910 bytes of 16384 available); stock content was all `0x00`
- Link: 2622 relocations, skipped (CFW_SKIP_LLD; link.py 15910 bytes)
- Scratch RAM `0x20002700..0x20002800` (unreferenced DTCM gap)

### Hooks (one 32-bit literal each; `bl` hooks: one retargeted call)

| Address | What | Stock | CFW |
|---|---|---|---|
| `0x600c9820` | root Menu builder pointer (FUN_600c97c4 literal pool) | `0x600e9e59` | `0x6018cafd` = `cfw_menu_build_root` |
| `0x600e9f30` | Samples submenu builder pointer (root builder literal pool) | `0x600e7995` | `0x6018cdb1` = `cfw_menu_build_samples` |
| `0x600c83f0` | firmware version string pointer (FUN_600c83ec literal pool) | `0x60078208` | `0x60190370` = `cfw_version` |
| `0x600860dc` | menu screen vtable +0x08 hide (FUN_60104e30), vtable 0x600860d4 | `0x60104e31` | `0x6018e989` = `cfw_menu_screen_hide` |
| `0x600860e0` | menu screen vtable +0x0c update (FUN_601057c0) | `0x601057c1` | `0x6018e781` = `cfw_menu_screen_update` |
| `0x600e825c` | per-synth submenu builder pointer (FUN_600e810c literal pool, item+0x4c) | `0x600ea4c9` | `0x6018f4e9` = `cfw_menu_build_synth` |
| `0x60078228` | app vtable slot 1 (per-loop update) | `0x600c84f5` | `0x6018f9c1` = `cfw_app_update` |
| `0x600e9f50` | Settings submenu builder pointer (root builder literal pool) | `0x600eac41` | `0x6018fe49` = `cfw_menu_build_settings` |
| `0x6007b27c` | input listener vtable [0] pad | `0x600d9cd5` | `0x6018fad1` = `cfw_in_pad` |
| `0x6007b280` | input listener vtable [1] button | `0x600d9d95` | `0x6018fb39` = `cfw_in_button` |
| `0x6007b284` | input listener vtable [2] knob | `0x600d9d3d` | `0x6018fb95` = `cfw_in_knob` |
| `0x6007b288` | input listener vtable [3] track | `0x600d9d6d` | `0x6018fbe1` = `cfw_in_track` |
| `0x6007b28c` | input listener vtable [4] encoder | `0x600d9e5d` | `0x6018fd31` = `cfw_in_encoder` |
| `0x600e9f28` | File submenu builder pointer (root builder literal pool) | `0x600e9fd9` | `0x60190259` = `cfw_menu_build_file` |
| `0x6007b460` | Sample Start / End parameter descriptors vtable [0] value text | `0x600da3dd` | `0x6018e651` = `cfw_fmt_startend` |
| `0x60076ebc` | pad LED set: LED object vtable +4 | `0x600ac581` | `0x6018fda1` = `cfw_led_set` |
| `0x60112e3e` | sample reader block: gain (fade in / out) call | `0x60112b74` | `0x6018f951` = `cfw_reader_gain` |
| `0x60113126` | sample reader block: gain (fade in / out) call | `0x60112b74` | `0x6018f951` = `cfw_reader_gain` |

[... relocation and hook tables omitted; full report regenerates with the build command in EVIDENCE_INDEX.md ...]

| `0x60190776` | 3 | `000000` | `4f6666` |
| `0x6019077a` | 4 | `00000000` | `33302073` |
| `0x6019077f` | 5 | `0000000000` | `32206d696e` |
| `0x60190785` | 6 | `000000000000` | `3130206d696e` |
| `0x6019078c` | 6 | `000000000000` | `4e6f726d616c` |
| `0x60190793` | 9 | `000000000000000000` | `5475726e204f6e6c79` |
| `0x601907a0` | 64 | `00000000000000000000000000000000` | `4d071960510719605507196059071960` |
| `0x601907e4` | 2 | `0000` | `3075` |
| `0x601907e8` | 3 | `000000` | `c0d401` |
| `0x601907ec` | 3 | `000000` | `c02709` |
| `0x601907f0` | 21 | `00000000000000000000000000000000` | `0907040154617020616761696e20696e` |
| `0x60190806` | 6 | `000000000000` | `54656d706f20` |
| `0x6019080d` | 4 | `00000000` | `2042504d` |
| `0x60190812` | 5 | `0000000000` | `54656d706f` |
| `0x60190818` | 9 | `000000000000000000` | `2f50726f6a65637473` |
| `0x60190822` | 14 | `0000000000000000000000000000` | `44656c6574652050726f6a656374` |
| `0x60190831` | 16 | `00000000000000000000000000000000` | `416761696e20746f2064656c65746520` |
| `0x60190842` | 10 | `00000000000000000000` | `2f50726f6a656374732f` |
| `0x6019084d` | 15 | `000000000000000000000000000000` | `44656c657465206661696c65643a20` |
| `0x6019085d` | 8 | `0000000000000000` | `44656c6574656420` |

## Recovery

- Keep the stock `PlayPlus_v1.3.0.ppf` in the SD card's `/Firmware` folder next to the CFW file.
- To go back: System Settings > Firmware > Update Firmware and pick the stock file.
- If the device does not boot to the UI: power off, press the hidden reset button on the back; the
  bootloader re-flashes from `/Firmware` (keep only the stock `.ppf` there for this).
- The bootloader lives below `0x60030000` and is not in the `.ppf`; this patch only changes application bytes, so it cannot touch the bootloader.

## Verification (offline)

- `.ppf` parses, all 96955 record checksums valid; 1016 stock records changed (data+checksum only), 3952 data records inserted, every other stock line byte-identical and in order
External references from CFW code: `cfw_ram` 0x20002700, `fw_eve_wp` 0x20002816, `fw_audio_out` 0x2000281c, `fw_millis` 0x200064c8, `fw_edit_lock_depth` 0x2001daf4, `fw_malloc_free_list` 0x20039b54, `fw_heap_lo` 0x2003b264, `fw_heap_hi` 0x2005ca64, `fw_topt_none` 0x60078204, `fw_delay_presets` 0x6007868c, `fw_reverb_presets` 0x6007872c, `fw_limiter_presets` 0x60078784, `fw_led_trig_color` 0x60078dac, `fw_scale_names` 0x6007a828, `fw_sat_names` 0x6007ac70, `fw_step_mode_vt` 0x60080eb8, `fw_inst_vt_sample` 0x600892e4, `fw_eve_begin` 0x600a95f9, `fw_eve_end` 0x600a9619, `fw_eve_idle` 0x600a9639, `fw_eve_text` 0x600a9a1d, `fw_eve_dlstart` 0x600a9bc5, `fw_eve_word` 0x600a9c91, `fw_rmtree` 0x600aa6cd, `fw_file_close` 0x600aa895, `fw_file_open` 0x600aa8d1, `fw_file_read` 0x600aa921, `fw_file_write` 0x600aa95d, `fw_operator_new` 0x600aab65, `fw_led_set` 0x600ac581, `fw_audio_irq_on` 0x600b1115, `fw_audio_irq_off` 0x600b1121, `fw_f_opendir` 0x600bf1f9, `fw_f_closedir` 0x600bf2ad, `fw_f_readdir` 0x600bf319, `fw_f_mkdir` 0x600bf491, `fw_app_update` 0x600c84f5, `fw_pool_add_folder` 0x600ca259, `fw_pool_find_folder` 0x600ca3b5, `fw_import_files` 0x600ccea1, `fw_toast_show` 0x600d99c1, `fw_in_pad` 0x600d9cd5, `fw_in_knob` 0x600d9d3d, `fw_in_track` 0x600d9d6d, `fw_in_button` 0x600d9d95, `fw_in_encoder` 0x600d9e5d, `fw_fmt_startend` 0x600da3dd, `fw_step_toggle` 0x600de6f1, `fw_fn_manager_word` 0x600e44cd, `fw_menu_close` 0x600e6a1d, `fw_menu_action_init` 0x600e7861, `fw_menu_build_samples` 0x600e7995, `fw_menu_build_cc` 0x600e7cf9, `fw_menu_option_init` 0x600e84a1, `fw_menu_submenu_init` 0x600e9d75, `fw_menu_build_root` 0x600e9e59, `fw_menu_build_file` 0x600e9fd9, `fw_menu_build_synth` 0x600ea4c9, `fw_menu_build_settings` 0x600eac41, `fw_fx_preset` 0x600ec9a9, `fw_fx_saturation` 0x600ecaad, `fw_undo_push` 0x600ecfb9, `fw_menu_screen_hide` 0x60104e31, `fw_menu_back` 0x60105085, `fw_menu_screen_update` 0x601057c1, `fw_chord_in_scale` 0x6010d07d, `fw_tgt_set` 0x6010dd81, `fw_tgt_get` 0x6010ddd9, `fw_reader_gain` 0x60112b75, `cfw_put_str` 0x6018ca75, `cfw_add_action` 0x6018cc95, `cfw_menu_build_slice` 0x6018cd05, `inv_x4` 0x6018cd81, `inv_x8` 0x6018cd89, `inv_x16` 0x6018cd91, `inv_x32` 0x6018cd99, `inv_x64` 0x6018cda1, `inv_sel` 0x6018cda9, `dl` 0x6018ea61, `text` 0x6018eb0f, `cfw_menu_build_rand` 0x6018f349, `inv_subtle` 0x6018f3a9, `inv_medium` 0x6018f3b1, `inv_wild` 0x6018f3b9, `inv_undo` 0x6018f3c1, `cfw_add_option` 0x6018fe01, `changed` 0x6018fed9, `cfw_menu_build_delproj` 0x6019010d, `row_pressed` 0x60190281, `cfw_wave_vt` 0x60190414, `f12w` 0x6019043c, `draw_strip.lab` 0x60190620, `bri_item` 0x601907a0, `dim_item` 0x601907c8, `kt_item` 0x601907d8, `dim_ms` 0x601907e0, `cfg_load.conv` 0x601907f0, `cfw_ext_header` 0x60190b00, `hash_str` 0x60192535, `cfw_menu_build_lfo` 0x601957c3, `cfw_menu_build_matrix` 0x601957c5, `build_load` 0x60196bc9, `build_save` 0x60196c39, `inv_save` 0x60196d05, `inv_load` 0x60196e11, `choose_uniform` 0x60198ab1, `choose_walk` 0x60198c07, `gen_evo_hash` 0x60199ccd, `cfw_menu_build_genesis` 0x6019b707, `put_u` 0x6019e565, `cfw_pages_tick.mt` 0x6019f8ef, `db10.l2` 0x6019f904, `pk_from_title.pre` 0x6019f924, `pk_from_title.kind` 0x6019f934, `chord_span` 0x6019f938, `value_str.bits` 0x6019f93c, `draw_master.marks` 0x6019f940, `draw_master.lab` 0x6019f94c, `draw_note.white` 0x6019f964, `draw_note.black_after` 0x6019f96b, `draw_volume.marks` 0x6019f972, `draw_volume.lab` 0x6019f980, `draw_filter.gxs` 0x6019f998, `draw_filter.fl` 0x6019f9a0, `led_rgb` 0x6019f9e8, `scr_rgb` 0x6019fa08, `col_name` 0x6019fa30, `tgt` 0x6019fa58, `frac8` 0x6019fa84, `div_beats` 0x6019faa4, `matrix_cell` 0x6019fad4, `led_blue` 0x6019fae3, `tgt_name` 0x6019fae8, `knob_target.map` 0x6019fb20, `edit_cell.off` 0x6019fb3e, `edit_cell.top` 0x6019fb43, `matrix_name` 0x6019fb48, `div_name` 0x6019fb84, `cell_name` 0x6019fbb4, `shape_name` 0x6019fbc8, `cc_factory` 0x6019fbe4, `counts` 0x6019fde8, `led_lit` 0x6019fdf3, `led_off` 0x6019fdf6, `layout_name` 0x6019fdfc, `SCALES` 0x6019fe08, `PROGS` 0x6019feaf, `SEEDED_IDS` 0x6019fed2, `lab_name` 0x6019fee0, `led_on` 0x6019ff00, `led_off.297` 0x6019ff03, `scale_name` 0x6019ff08, `chord_prog_name` 0x6019ff40, `chord_mode_name` 0x6019ff60, `chord_short_name` 0x6019ff70, `native_to_gen` 0x6019ffc4, `vis_always` 0x6019ffeb, `vis_lab` 0x6019fff1, `style_name` 0x601a0024, `note_name` 0x601a0038, `param_label.names` 0x601a0068, `arp_mode_name` 0x601a0128, `preset_name` 0x601a0148, `chord_full_name` 0x601a0158
- Image rt1062: 444 functions decoded, every branch / address resolved
- Hook `0x600c9820` = `0x6018cafd` (cfw_menu_build_root) loaded by `0x600c97da: ldr r3, [pc, #0x44]`
- Hook `0x600e9f30` = `0x6018cdb1` (cfw_menu_build_samples) loaded by `0x600e9e94: ldr r3, [pc, #0x98]`
- Hook `0x600c83f0` = `0x60190370` (cfw_version) loaded by `0x600c83ec: ldr r0, [pc, #0]`
- Hook `0x600860dc` = `0x6018e989` (cfw_menu_screen_hide): slot +0x8 of vtable `0x600860d4`, which is stored by `0x600e308c: ldr r3, [pc, #0x298]`
- Hook `0x600860e0` = `0x6018e781` (cfw_menu_screen_update): slot +0xc of vtable `0x600860d4`, which is stored by `0x600e308c: ldr r3, [pc, #0x298]`
- Hook `0x600e825c` = `0x6018f4e9` (cfw_menu_build_synth) loaded by `0x600e8170: ldr r3, [pc, #0xe8]`
- Hook `0x60078228` = `0x6018f9c1` (cfw_app_update): slot +0x4 of vtable `0x60078224`, which is stored by `0x600c82b4: ldr r3, [pc, #0x120]`
- Hook `0x60078228` = `0x6018f9c1` (cfw_app_update): slot +0x4 of vtable `0x60078224`, which is stored by `0x600c948e: ldr r2, [pc, #0xc4]`
- Hook `0x600e9f50` = `0x6018fe49` (cfw_menu_build_settings) loaded by `0x600e9eec: ldr r3, [pc, #0x60]`
- Hook `0x6007b27c` = `0x6018fad1` (cfw_in_pad): slot +0x0 of vtable `0x6007b27c`, which is stored by `0x600c9490: ldr r3, [pc, #0xc4]`
- Hook `0x6007b280` = `0x6018fb39` (cfw_in_button): slot +0x4 of vtable `0x6007b27c`, which is stored by `0x600c9490: ldr r3, [pc, #0xc4]`
- Hook `0x6007b284` = `0x6018fb95` (cfw_in_knob): slot +0x8 of vtable `0x6007b27c`, which is stored by `0x600c9490: ldr r3, [pc, #0xc4]`
- Hook `0x6007b288` = `0x6018fbe1` (cfw_in_track): slot +0xc of vtable `0x6007b27c`, which is stored by `0x600c9490: ldr r3, [pc, #0xc4]`
- Hook `0x6007b28c` = `0x6018fd31` (cfw_in_encoder): slot +0x10 of vtable `0x6007b27c`, which is stored by `0x600c9490: ldr r3, [pc, #0xc4]`
- Hook `0x600e9f28` = `0x60190259` (cfw_menu_build_file) loaded by `0x600e9e7e: ldr r3, [pc, #0xa8]`
- Hook `0x6007b460` = `0x6018e651` (cfw_fmt_startend): slot +0x0 of vtable `0x6007b460`, which is stored by `0x600d6b7a: ldr r1, [pc, #0xc0]`
- Hook `0x6007b460` = `0x6018e651` (cfw_fmt_startend): slot +0x0 of vtable `0x6007b460`, which is stored by `0x600d6bc6: ldr r1, [pc, #0x74]`
- Hook `0x60076ebc` = `0x6018fda1` (cfw_led_set): slot +0x4 of vtable `0x60076eb8`, which is stored by `0x600ad440: ldr r2, [pc, #0x40]`
- Hook `0x60076ebc` = `0x6018fda1` (cfw_led_set): slot +0x4 of vtable `0x60076eb8`, which is stored by `0x600ad506: ldr r3, [pc, #0x124]`
- Hook `0x60112e3e`: `bl` retargeted from `0x60112b74` to `0x6018f950` (cfw_reader_gain): `bl #0x6018f950`
- Hook `0x60113126`: `bl` retargeted from `0x60112b74` to `0x6018f950` (cfw_reader_gain): `bl #0x6018f950`
- Hook `0x60110270`: `bl` retargeted from `0x6010ddd8` to `0x6018f99c` (cfw_tgt_note): `bl #0x6018f99c`
- Hook `0x601102b2`: `bl` retargeted from `0x6010ddd8` to `0x6018f99c` (cfw_tgt_note): `bl #0x6018f99c`
- Hook `0x60110348`: `bl` retargeted from `0x6010ddd8` to `0x6018f99c` (cfw_tgt_note): `bl #0x6018f99c`
- Hook `0x60110370`: `bl` retargeted from `0x6010ddd8` to `0x6018f99c` (cfw_tgt_note): `bl #0x6018f99c`
- Hook `0x600e76e4` = `0x6018cc57` (cfw_menu_build_cc) loaded by `0x600e75f2: ldr.w sb, [pc, #0xf0]`
- Emulated end-to-end tests, image rt1062 (Unicorn, real stock + CFW code): 43/43 passed
- Result: **PASS**

<details><summary>Emulation test log (rt1062)</summary>

```
PASS  root ctor stores CFW root builder
PASS  root builder adj == 0 (non-virtual)
PASS  version getter returns CFW string
PASS  root menu items
PASS  snapshot taken on open
PASS  Samples builder is CFW
PASS  Samples items: stock + Slice
PASS  Slice is a submenu
PASS  Slice builder is CFW
PASS  Slice parent is Samples
PASS  stock Samples items untouched (actions)
PASS  back-to-root keeps snapshot
PASS  Slice items
PASS  action items: type 2, capture=ctx, stock manager, CFW invoker, flag 0
PASS  x16: Start/End per step
PASS  x16: untouched steps have no lock
PASS  x16: order close, undo, irq..., toast
PASS  x16: undo label
PASS  x16: toast text
PASS  x16: dirty flags
PASS  x16: irq lock balanced
PASS  x16: pad refresh 8x16 + 8x4
PASS  x16: menu closed with ctx
PASS  x4: wraps every 4 steps
PASS  x4: toast
PASS  x64: first 16 of 64
PASS  = Steps: N = 16
PASS  = Steps toast
PASS  last slice ends at 32767
PASS  skip: 3 trigged sample steps sliced in step order
PASS  skip: empty step untouched
PASS  skip: synth step untouched (no lock)
PASS  skip: toast
PASS  multi-track: per-track = Steps
PASS  multi-track toast
PASS  empty snapshot on open
PASS  clipboard: sliced
PASS  clipboard: toast
PASS  nothing: no undo, no lock
PASS  nothing: toast
PASS  nothing: menu closed
PASS  synth only: toast
PASS  corrupt pair count ignored
43/43 passed
```
</details>
