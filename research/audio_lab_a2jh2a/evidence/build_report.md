# PlayPlus_FreePlay_01.ppf: byte-level diff summary

| | |
|---|---|
| Device | Polyend Play+ |
| Input | `PlayPlus_v1.3.0.ppf` SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| Output | `PlayPlus_FreePlay_01.ppf` SHA-256 `3fe9405180ccee66ad6c38350112c0c4d6f07780322e00bb7ec221f833c2fef3` |
| File size | 4098017 -> 4274840 bytes |
| Changed | 14815 data bytes in 1018 existing HEX records (data and checksum only) |
| Inserted | 3929 new data records at `0x60190b00..0x601a0088`, file lines 93000..96929; all other lines identical |
| Bytes outside cave+hooks | 0 |

## Image rt1062

- Code cave `0x6018ca40..0x6019087a` (15930 bytes of 16384 available); stock content was all `0x00`
- Link: 2576 relocations, skipped (CFW_SKIP_LLD; link.py 15930 bytes)
- Scratch RAM `0x20002700..0x20002800` (unreferenced DTCM gap)

### Hooks (one 32-bit literal each; `bl` hooks: one retargeted call)

| Address | What | Stock | CFW |
|---|---|---|---|
| `0x600c9820` | root Menu builder pointer (FUN_600c97c4 literal pool) | `0x600e9e59` | `0x6018cafd` = `cfw_menu_build_root` |
| `0x600e9f30` | Samples submenu builder pointer (root builder literal pool) | `0x600e7995` | `0x6018cdb1` = `cfw_menu_build_samples` |
| `0x600c83f0` | firmware version string pointer (FUN_600c83ec literal pool) | `0x60078208` | `0x60190384` = `cfw_version` |
| `0x600860dc` | menu screen vtable +0x08 hide (FUN_60104e30), vtable 0x600860d4 | `0x60104e31` | `0x6018e989` = `cfw_menu_screen_hide` |
| `0x600860e0` | menu screen vtable +0x0c update (FUN_601057c0) | `0x601057c1` | `0x6018e781` = `cfw_menu_screen_update` |
| `0x600e825c` | per-synth submenu builder pointer (FUN_600e810c literal pool, item+0x4c) | `0x600ea4c9` | `0x6018f4e9` = `cfw_menu_build_synth` |
| `0x60078228` | app vtable slot 1 (per-loop update) | `0x600c84f5` | `0x6018f9d5` = `cfw_app_update` |
| `0x600e9f50` | Settings submenu builder pointer (root builder literal pool) | `0x600eac41` | `0x6018fe5d` = `cfw_menu_build_settings` |
| `0x6007b27c` | input listener vtable [0] pad | `0x600d9cd5` | `0x6018fae5` = `cfw_in_pad` |
| `0x6007b280` | input listener vtable [1] button | `0x600d9d95` | `0x6018fb4d` = `cfw_in_button` |
| `0x6007b284` | input listener vtable [2] knob | `0x600d9d3d` | `0x6018fba9` = `cfw_in_knob` |
| `0x6007b288` | input listener vtable [3] track | `0x600d9d6d` | `0x6018fbf5` = `cfw_in_track` |
| `0x6007b28c` | input listener vtable [4] encoder | `0x600d9e5d` | `0x6018fd45` = `cfw_in_encoder` |
| `0x600e9f28` | File submenu builder pointer (root builder literal pool) | `0x600e9fd9` | `0x6019026d` = `cfw_menu_build_file` |
| `0x6007b460` | Sample Start / End parameter descriptors vtable [0] value text | `0x600da3dd` | `0x6018e651` = `cfw_fmt_startend` |
| `0x60076ebc` | pad LED set: LED object vtable +4 | `0x600ac581` | `0x6018fdb5` = `cfw_led_set` |
| `0x600303a0` | Reset_Handler: __libc_init_array after .bss clear (CFW scratch ownership init) | `0x6015091c` | `0x6018f949` = `cfw_reset_init` |
| `0x60112e3e` | sample reader block: gain (fade in / out) call | `0x60112b74` | `0x6018f965` = `cfw_reader_gain` |
| `0x60113126` | sample reader block: gain (fade in / out) call | `0x60112b74` | `0x6018f965` = `cfw_reader_gain` |
| `0x60110270` | sample instrument note on: reads Start | `0x6010ddd8` | `0x6018f9b1` = `cfw_tgt_note` |
| `0x601102b2` | sample instrument note on: reads End | `0x6010ddd8` | `0x6018f9b1` = `cfw_tgt_note` |
| `0x60110348` | sample instrument note on: reads Attack | `0x6010ddd8` | `0x6018f9b1` = `cfw_tgt_note` |
| `0x60110370` | sample instrument note on: reads Decay | `0x6010ddd8` | `0x6018f9b1` = `cfw_tgt_note` |
| `0x600e76e4` | CC Mapping: channel list builder pointer (CC Mapping builder literal pool) | `0x600e7cf9` | `0x6018cc57` = `cfw_menu_build_cc` |

### Symbols

| Address | Name |
|---|---|
| `0x6018ca41` | `cfw_edit_lock` |
| `0x6018ca5d` | `cfw_edit_unlock` |
| `0x6018ca75` | `cfw_put_str` |
| `0x6018ca83` | `cfw_put_uint` |
| `0x6018cacf` | `udiv` |
| `0x6018cafd` | `cfw_menu_build_root` |
| `0x6018cbfd` | `pairs_to_bits` |
| `0x6018cc57` | `cfw_menu_build_cc` |
| `0x6018cc87` | `cfw_item_slices` |
| `0x6018cc95` | `cfw_add_action` |
| `0x6018ccd9` | `cfw_add_actions` |
| `0x6018cd05` | `cfw_menu_build_slice` |
| `0x6018cd81` | `inv_x4` |
| `0x6018cd89` | `inv_x8` |
| `0x6018cd91` | `inv_x16` |
| `0x6018cd99` | `inv_x32` |
| `0x6018cda1` | `inv_x64` |
| `0x6018cda9` | `inv_sel` |
| `0x6018cdb1` | `cfw_menu_build_samples` |
| `0x6018cdd9` | `cfw_step_at` |
| `0x6018cde1` | `step_at` |
| `0x6018cdfb` | `cfw_collect` |
| `0x6018ce01` | `cfw_collect_trigs` |
| `0x6018cf1d` | `cfw_edit_begin` |
| `0x6018cf3d` | `cfw_refresh_pads` |
| `0x6018cf99` | `cfw_apply_slices` |
| `0x6018d181` | `slice_pos` |
| `0x6018d18f` | `do_slice` |
| `0x6018d195` | `OUTLINED_FUNCTION_0` |
| `0x6018d19d` | `cfw_wave_render` |
| `0x6018dbc9` | `cfw_sample_get` |
| `0x6018dbd3` | `cfw_pool_sample` |
| `0x6018dc29` | `cfw_steps_sample` |
| `0x6018dcc5` | `cfw_axis` |
| `0x6018dd35` | `cfw_key_tile` |
| `0x6018de91` | `rect` |
| `0x6018df01` | `cfw_draw_wave` |
| `0x6018dffd` | `cfw_pts` |
| `0x6018e041` | `cfw_pts_span` |
| `0x6018e04d` | `cfw_pts_keep_visible` |
| `0x6018e07f` | `cfw_pts_move` |
| `0x6018e08f` | `cfw_pts_zoom` |
| `0x6018e0d3` | `cfw_pts_toggle` |
| `0x6018e0d7` | `toggle` |
| `0x6018e13b` | `cfw_pts_delete_near` |
| `0x6018e15b` | `remove_at` |
| `0x6018e179` | `nearest` |
| `0x6018e1b9` | `cfw_points_input` |
| `0x6018e46d` | `cfw_view_alive` |
| `0x6018e4a1` | `redraw` |
| `0x6018e4c9` | `cfw_ptr_ok` |
| `0x6018e515` | `cfw_str_is` |
| `0x6018e52d` | `cfw_param_screen` |
| `0x6018e545` | `cfw_page_title` |
| `0x6018e5ad` | `cfw_ext_ok` |
| `0x6018e615` | `cfw_view_state` |
| `0x6018e651` | `cfw_fmt_startend` |
| `0x6018e6ad` | `cfw_lfo_close_if_left` |
| `0x6018e6e9` | `view_close` |
| `0x6018e781` | `cfw_menu_screen_update` |
| `0x6018e93d` | `in_slice_menu` |
| `0x6018e95d` | `list_show` |
| `0x6018e989` | `cfw_menu_screen_hide` |
| `0x6018e9a5` | `draw_message` |
| `0x6018ea15` | `slen` |
| `0x6018ea2f` | `OUTLINED_FUNCTION_1` |
| `0x6018ea3b` | `OUTLINED_FUNCTION_2` |
| `0x6018ea41` | `OUTLINED_FUNCTION_3` |
| `0x6018ea4b` | `OUTLINED_FUNCTION_4` |
| `0x6018ea51` | `OUTLINED_FUNCTION_5` |
| `0x6018ea61` | `dl` |
| `0x6018ea95` | `eve_sync` |
| `0x6018eab1` | `text_f` |
| `0x6018eb0f` | `text` |
| `0x6018eb25` | `vline` |
| `0x6018eb5d` | `gen_mutate_protect_step` |
| `0x6018eb8f` | `gen_mutate_step_protected` |
| `0x6018ebad` | `gen_mutate` |
| `0x6018f2bb` | `rhythm_blocked` |
| `0x6018f2cb` | `nonzero_delta` |
| `0x6018f2e3` | `gen_native_duration_ok` |
| `0x6018f30d` | `attr_blocked` |
| `0x6018f349` | `cfw_menu_build_rand` |
| `0x6018f3a9` | `inv_subtle` |
| `0x6018f3b1` | `inv_medium` |
| `0x6018f3b9` | `inv_wild` |
| `0x6018f3c1` | `inv_undo` |
| `0x6018f4e9` | `cfw_menu_build_synth` |
| `0x6018f511` | `do_randomize` |
| `0x6018f861` | `toast` |
| `0x6018f86b` | `param_count` |
| `0x6018f889` | `has` |
| `0x6018f8c1` | `rand01` |
| `0x6018f911` | `cfw_ram_check` |
| `0x6018f949` | `cfw_reset_init` |
| `0x6018f965` | `cfw_reader_gain` |
| `0x6018f981` | `mod_live` |
| `0x6018f9b1` | `cfw_tgt_note` |
| `0x6018f9d5` | `cfw_app_update` |
| `0x6018fae5` | `cfw_in_pad` |
| `0x6018fb31` | `activity` |
| `0x6018fb4d` | `cfw_in_button` |
| `0x6018fba9` | `cfw_in_knob` |
| `0x6018fbf5` | `cfw_in_track` |
| `0x6018fc71` | `screen` |
| `0x6018fd45` | `cfw_in_encoder` |
| `0x6018fdb5` | `cfw_led_set` |
| `0x6018fe15` | `cfw_add_option` |
| `0x6018fe5d` | `cfw_menu_build_settings` |
| `0x6018feed` | `changed` |
| `0x6018ff59` | `file_obj_init` |
| `0x6018ff9f` | `OUTLINED_FUNCTION_6` |
| `0x6018ffa5` | `cfw_tap` |
| `0x601900e5` | `cfw_tap_key` |
| `0x60190121` | `cfw_menu_build_delproj` |
| `0x60190225` | `state` |
| `0x6019026d` | `cfw_menu_build_file` |
| `0x60190295` | `row_pressed` |
| `0x60190384` | `cfw_version` |
| `0x60190428` | `cfw_wave_vt` |
| `0x60190450` | `f12w` |
| `0x60190634` | `draw_strip.lab` |
| `0x601907b4` | `bri_item` |
| `0x601907dc` | `dim_item` |
| `0x601907ec` | `kt_item` |
| `0x601907f4` | `dim_ms` |
| `0x60190804` | `cfg_load.conv` |
| `0x60190b00` | `cfw_ext_header` |
| `0x60190b0d` | `write_wav` |
| `0x60190c4d` | `cfw_export_slices` |
| `0x60191031` | `cfw_stock_widgets` |
| `0x60191089` | `cfw_startend_tick` |
| `0x601912f9` | `obj_ok` |
| `0x60191369` | `values` |
| `0x601913c5` | `cfw_startend_input` |
| `0x6019143d` | `cfw_startend_render` |
| `0x6019195d` | `put_ms` |
| `0x601919c9` | `cfw_pages_tick` |
| `0x60192285` | `pg` |
| `0x601922d9` | `str_eq` |
| `0x601922f3` | `pk_get` |
| `0x60192341` | `pk_count` |
| `0x6019236d` | `pk_name` |
| `0x601923cd` | `hash_str` |
| `0x601923e5` | `parse_db10` |
| `0x60192459` | `pg_valid` |
| `0x601924b5` | `cfw_pages_colors` |
| `0x601924cd` | `cfw_pages_slicer` |
| `0x601924e5` | `cfw_pages_genesis` |
| `0x601924fd` | `cfw_pages_mod` |
| `0x60192515` | `cfw_encoder_shift` |
| `0x601925bd` | `cfw_pages_input` |
| `0x60192769` | `pk_set` |
| `0x60192801` | `cfw_pages_render` |
| `0x60193b31` | `pk_title` |
| `0x60193b79` | `rows` |
| `0x60193c15` | `vu_bar` |
| `0x60193d4d` | `key_rect` |
| `0x60193d99` | `cfw_colors_pad` |
| `0x60193ead` | `col_peek` |
| `0x60193f11` | `pool_of` |
| `0x60193f2b` | `color_of` |
| `0x60193f65` | `load` |
| `0x60193ff5` | `name_eq` |
| `0x60194015` | `cfw_colors_tick` |
| `0x60194231` | `pool_list` |
| `0x601942fd` | `show_slots` |
| `0x60194349` | `cfw_colors_input` |
| `0x601944d5` | `set_color` |
| `0x60194545` | `cfw_colors_render` |
| `0x60194749` | `cfw_mod_save_data` |
| `0x60194759` | `peek` |
| `0x6019477d` | `cfw_mod_touch` |
| `0x6019479d` | `cfw_mod_ui` |
| `0x601947af` | `cfw_mod_track` |
| `0x601947c5` | `cfw_lfo_eval` |
| `0x60194899` | `rnd_of` |
| `0x601948bd` | `cfw_mod_live` |
| `0x60194911` | `target_of` |
| `0x60194961` | `mod_of` |
| `0x601949cf` | `cfw_mod_mapped` |
| `0x60194a09` | `cfw_env_gain` |
| `0x60194add` | `cfw_mod_block` |
| `0x60194db5` | `lfo_advance` |
| `0x60194e01` | `cfw_mod_note` |
| `0x60194eb5` | `cfw_voice_heads` |
| `0x60194f39` | `cfw_draw_heads` |
| `0x60194fe9` | `cfw_heads_key` |
| `0x6019504d` | `cfw_lfo_hz` |
| `0x60195081` | `cfw_mod_tick` |
| `0x60195869` | `defaults` |
| `0x601958ad` | `save` |
| `0x601958f5` | `file_path` |
| `0x6019592d` | `copy` |
| `0x6019593f` | `cfw_menu_build_lfo` |
| `0x60195941` | `cfw_menu_build_matrix` |
| `0x60195943` | `cfw_lfo_enter` |
| `0x60195961` | `cfw_lfo_input` |
| `0x601968f1` | `say` |
| `0x60196949` | `matrix_knob` |
| `0x60196981` | `set_amt` |
| `0x601969af` | `first_track` |
| `0x601969c5` | `add_amt` |
| `0x60196a09` | `edit_cell` |
| `0x60196a55` | `cfw_lfo_led` |
| `0x60196c09` | `cfw_lfo_render` |
| `0x601975d5` | `focus_name` |
| `0x6019763d` | `track_boxes` |
| `0x601976ed` | `card` |
| `0x60197751` | `put_hz` |
| `0x601977b9` | `cfw_cc_append` |
| `0x60197815` | `ui` |
| `0x60197861` | `build_load` |
| `0x601978d1` | `build_save` |
| `0x60197911` | `store_load` |
| `0x60197979` | `user_name` |
| `0x6019799d` | `inv_save` |
| `0x60197a65` | `add_row` |
| `0x60197aa9` | `inv_load` |
| `0x60197b61` | `peek.209` |
| `0x60197b85` | `say.211` |
| `0x60197b91` | `step_valid` |
| `0x60197bbd` | `track_len` |
| `0x60197be1` | `track_sample` |
| `0x60197c53` | `valid` |
| `0x60197c71` | `wanted` |
| `0x60197c89` | `plan` |
| `0x60197d21` | `place` |
| `0x60197e9d` | `cut_pos` |
| `0x60197ecd` | `cfw_slicer_enter` |
| `0x60197f85` | `refresh_row` |
| `0x60197fb5` | `cfw_slicer_render` |
| `0x60198741` | `box` |
| `0x601987c1` | `gen_buf_init` |
| `0x601987c7` | `gen_buf_push` |
| `0x6019881b` | `gen_buf_sort` |
| `0x60198905` | `gen_buf_validate` |
| `0x601989cf` | `gen_rng_seed` |
| `0x601989db` | `gen_rng_bound` |
| `0x60198a13` | `gen_rng_range` |
| `0x60198a31` | `gen_scale_degree_count` |
| `0x60198a51` | `gen_scale_contains` |
| `0x60198ab9` | `gen_scale_degree_to_midi` |
| `0x60198b25` | `gen_scale_quantize` |
| `0x60198b9d` | `degree_midi` |
| `0x60198bd1` | `triad_id` |
| `0x60198c37` | `interval_from` |
| `0x60198c9d` | `gen_rhythm_probability` |
| `0x60198ceb` | `gen_rhythm_euclidean` |
| `0x60198da1` | `gen_melody_uniform` |
| `0x60198db5` | `choose_uniform` |
| `0x60198dbb` | `emit_from_pitches` |
| `0x60198eb5` | `check_melody_cfg` |
| `0x60198f0b` | `choose_walk` |
| `0x60198f91` | `gen_melody_walk` |
| `0x60198fd5` | `gen_arp` |
| `0x6019934f` | `gen_xform_reverse` |
| `0x601993b3` | `gen_xform_rotate` |
| `0x60199457` | `gen_xform_velocity` |
| `0x601994af` | `gen_turing_init` |
| `0x6019952d` | `check_cfg` |
| `0x601995f1` | `copy_pod` |
| `0x601995ff` | `draw_cell` |
| `0x60199677` | `span_count` |
| `0x601996a5` | `zero_model` |
| `0x601996d3` | `degree_of` |
| `0x60199741` | `place.245` |
| `0x601997f5` | `pitch_of` |
| `0x60199895` | `gen_evo_hash` |
| `0x601998b5` | `turing_sig` |
| `0x601998f1` | `publish` |
| `0x601999eb` | `genesis_midi_validate_track` |
| `0x60199a3f` | `genesis_midi_pattern_length` |
| `0x60199a7d` | `genesis_midi_read_step` |
| `0x60199b65` | `genesis_midi_ticks_to_step` |
| `0x60199b9b` | `udiv32` |
| `0x60199bc5` | `genesis_midi_ticks_to_dur` |
| `0x60199c09` | `genesis_midi_validate_events` |
| `0x60199d19` | `map_event` |
| `0x60199d79` | `genesis_midi_begin` |
| `0x60199d91` | `genesis_midi_remove` |
| `0x60199dff` | `genesis_midi_commit` |
| `0x60199e09` | `genesis_midi_restore` |
| `0x6019a065` | `param_unlock` |
| `0x6019a08f` | `chord_store` |
| `0x6019a0e5` | `genesis_midi_apply_ex` |
| `0x6019a5ed` | `event_step` |
| `0x6019a657` | `genesis_midi_preview_build` |
| `0x6019a737` | `__aeabi_memcpy` |
| `0x6019a74d` | `genesis_heap_fits` |
| `0x6019a7b5` | `genesis_audio_get` |
| `0x6019a801` | `genesis_audio_retire` |
| `0x6019a82d` | `genesis_audio_source_matches` |
| `0x6019a84d` | `genesis_audio_tempo_ok` |
| `0x6019a8a9` | `genesis_audio_load` |
| `0x6019aa8d` | `genesis_audio_begin` |
| `0x6019ab11` | `genesis_audio_step` |
| `0x6019ab25` | `genesis_audio_cancel` |
| `0x6019ab33` | `genesis_audio_event_word` |
| `0x6019aba3` | `cfw_genesis_recovery_active` |
| `0x6019abbd` | `peek.251` |
| `0x6019abe1` | `cfw_genesis_set_recovery` |
| `0x6019acc5` | `invalidate` |
| `0x6019acfb` | `cfw_menu_build_genesis` |
| `0x6019acfd` | `cfw_genesis_enter` |
| `0x6019ad99` | `refresh_track` |
| `0x6019adfd` | `do_generate` |
| `0x6019c30d` | `say.257` |
| `0x6019c375` | `generate_audio` |
| `0x6019c4d1` | `project_harmonic` |
| `0x6019c519` | `adopt_native` |
| `0x6019c57d` | `chords_fit` |
| `0x6019c5bf` | `bind_lab` |
| `0x6019c60d` | `evo_bind` |
| `0x6019c761` | `fill_turing` |
| `0x6019c7e9` | `read_source` |
| `0x6019c8b7` | `evo_gate` |
| `0x6019c8e1` | `clamp_rot` |
| `0x6019c915` | `pattern_now` |
| `0x6019c935` | `hash_dest` |
| `0x6019c9b5` | `project_bpm` |
| `0x6019c9e9` | `do_apply` |
| `0x6019ce51` | `next_param` |
| `0x6019cf55` | `seed_step` |
| `0x6019cfd5` | `adjust` |
| `0x6019d371` | `param_ptr` |
| `0x6019d533` | `vis_bit` |
| `0x6019d545` | `toast_apply_err` |
| `0x6019d5ad` | `cfw_genesis_render` |
| `0x6019e421` | `learn_line` |
| `0x6019e475` | `put_u` |
| `0x6019e4c5` | `fmt_note` |
| `0x6019e541` | `OUTLINED_FUNCTION_7` |
| `0x6019e553` | `OUTLINED_FUNCTION_8` |
| `0x6019e559` | `OUTLINED_FUNCTION_9` |
| `0x6019e55f` | `OUTLINED_FUNCTION_10` |
| `0x6019e56d` | `OUTLINED_FUNCTION_11` |
| `0x6019e575` | `OUTLINED_FUNCTION_12` |
| `0x6019e57f` | `OUTLINED_FUNCTION_13` |
| `0x6019e589` | `OUTLINED_FUNCTION_14` |
| `0x6019e593` | `OUTLINED_FUNCTION_15` |
| `0x6019e599` | `OUTLINED_FUNCTION_16` |
| `0x6019e5a5` | `OUTLINED_FUNCTION_17` |
| `0x6019e5bd` | `OUTLINED_FUNCTION_18` |
| `0x6019e5c5` | `OUTLINED_FUNCTION_19` |
| `0x6019e5cd` | `OUTLINED_FUNCTION_20` |
| `0x6019e5d9` | `OUTLINED_FUNCTION_21` |
| `0x6019e5e1` | `OUTLINED_FUNCTION_22` |
| `0x6019e5e9` | `OUTLINED_FUNCTION_23` |
| `0x6019e5ef` | `OUTLINED_FUNCTION_24` |
| `0x6019e5f5` | `OUTLINED_FUNCTION_25` |
| `0x6019e603` | `OUTLINED_FUNCTION_26` |
| `0x6019e60b` | `OUTLINED_FUNCTION_27` |
| `0x6019e615` | `OUTLINED_FUNCTION_28` |
| `0x6019e61d` | `OUTLINED_FUNCTION_29` |
| `0x6019e62d` | `OUTLINED_FUNCTION_30` |
| `0x6019e637` | `OUTLINED_FUNCTION_31` |
| `0x6019e641` | `OUTLINED_FUNCTION_32` |
| `0x6019e647` | `OUTLINED_FUNCTION_33` |
| `0x6019e657` | `OUTLINED_FUNCTION_34` |
| `0x6019e65d` | `OUTLINED_FUNCTION_35` |
| `0x6019e667` | `OUTLINED_FUNCTION_36` |
| `0x6019e671` | `OUTLINED_FUNCTION_37` |
| `0x6019e67b` | `OUTLINED_FUNCTION_38` |
| `0x6019e681` | `OUTLINED_FUNCTION_39` |
| `0x6019e68d` | `OUTLINED_FUNCTION_40` |
| `0x6019e693` | `OUTLINED_FUNCTION_41` |
| `0x6019e6a5` | `OUTLINED_FUNCTION_42` |
| `0x6019e6ab` | `OUTLINED_FUNCTION_43` |
| `0x6019e6bd` | `OUTLINED_FUNCTION_44` |
| `0x6019e6c3` | `OUTLINED_FUNCTION_45` |
| `0x6019e6d3` | `OUTLINED_FUNCTION_46` |
| `0x6019e6d9` | `OUTLINED_FUNCTION_47` |
| `0x6019e6e5` | `OUTLINED_FUNCTION_48` |
| `0x6019e6eb` | `OUTLINED_FUNCTION_49` |
| `0x6019e6f1` | `OUTLINED_FUNCTION_50` |
| `0x6019e6f7` | `OUTLINED_FUNCTION_51` |
| `0x6019e6ff` | `OUTLINED_FUNCTION_52` |
| `0x6019e70f` | `OUTLINED_FUNCTION_53` |
| `0x6019e71b` | `OUTLINED_FUNCTION_54` |
| `0x6019e721` | `OUTLINED_FUNCTION_55` |
| `0x6019e729` | `OUTLINED_FUNCTION_56` |
| `0x6019e72f` | `OUTLINED_FUNCTION_57` |
| `0x6019e739` | `OUTLINED_FUNCTION_58` |
| `0x6019e743` | `OUTLINED_FUNCTION_59` |
| `0x6019e749` | `OUTLINED_FUNCTION_60` |
| `0x6019e753` | `OUTLINED_FUNCTION_61` |
| `0x6019e75b` | `OUTLINED_FUNCTION_62` |
| `0x6019e765` | `OUTLINED_FUNCTION_63` |
| `0x6019e76b` | `OUTLINED_FUNCTION_64` |
| `0x6019e779` | `OUTLINED_FUNCTION_65` |
| `0x6019e77f` | `OUTLINED_FUNCTION_66` |
| `0x6019e789` | `OUTLINED_FUNCTION_67` |
| `0x6019e78f` | `OUTLINED_FUNCTION_68` |
| `0x6019e799` | `OUTLINED_FUNCTION_69` |
| `0x6019e7a7` | `OUTLINED_FUNCTION_70` |
| `0x6019e7af` | `OUTLINED_FUNCTION_71` |
| `0x6019e7b5` | `OUTLINED_FUNCTION_72` |
| `0x6019e7c3` | `OUTLINED_FUNCTION_73` |
| `0x6019e7cb` | `OUTLINED_FUNCTION_74` |
| `0x6019e7d1` | `OUTLINED_FUNCTION_75` |
| `0x6019e7d7` | `OUTLINED_FUNCTION_76` |
| `0x6019e7e5` | `OUTLINED_FUNCTION_77` |
| `0x6019e7f3` | `OUTLINED_FUNCTION_78` |
| `0x6019e7f9` | `OUTLINED_FUNCTION_79` |
| `0x6019e807` | `OUTLINED_FUNCTION_80` |
| `0x6019e80d` | `OUTLINED_FUNCTION_81` |
| `0x6019e815` | `OUTLINED_FUNCTION_82` |
| `0x6019f81c` | `cfw_pages_tick.mt` |
| `0x6019f82e` | `db10.l2` |
| `0x6019f840` | `pk_from_title.pre` |
| `0x6019f850` | `pk_from_title.kind` |
| `0x6019f854` | `chord_span` |
| `0x6019f858` | `value_str.bits` |
| `0x6019f85c` | `draw_master.marks` |
| `0x6019f868` | `draw_master.lab` |
| `0x6019f880` | `draw_note.white` |
| `0x6019f887` | `draw_note.black_after` |
| `0x6019f88e` | `draw_volume.marks` |
| `0x6019f89c` | `draw_volume.lab` |
| `0x6019f8b4` | `draw_filter.gxs` |
| `0x6019f8bc` | `draw_filter.fl` |
| `0x6019f8c8` | `led_rgb` |
| `0x6019f8e8` | `scr_rgb` |
| `0x6019f910` | `col_name` |
| `0x6019f938` | `tgt` |
| `0x6019f964` | `frac8` |
| `0x6019f984` | `div_beats` |
| `0x6019f9b4` | `matrix_cell` |
| `0x6019f9c3` | `led_blue` |
| `0x6019f9c8` | `tgt_name` |
| `0x6019fa00` | `knob_target.map` |
| `0x6019fa1e` | `edit_cell.off` |
| `0x6019fa23` | `edit_cell.top` |
| `0x6019fa28` | `matrix_name` |
| `0x6019fa64` | `div_name` |
| `0x6019fa94` | `cell_name` |
| `0x6019faa8` | `shape_name` |
| `0x6019fac4` | `cc_factory` |
| `0x6019fcc8` | `counts` |
| `0x6019fcd3` | `led_lit` |
| `0x6019fcd6` | `led_off` |
| `0x6019fcdc` | `layout_name` |
| `0x6019fce8` | `SCALES` |
| `0x6019fd20` | `SC_CHROMATIC` |
| `0x6019fd2d` | `SC_MAJOR` |
| `0x6019fd35` | `SC_NAT_MIN` |
| `0x6019fd3d` | `SC_HAR_MIN` |
| `0x6019fd45` | `SC_MEL_MIN` |
| `0x6019fd4d` | `SC_DORIAN` |
| `0x6019fd55` | `SC_PHRYG` |
| `0x6019fd5d` | `SC_LYDIAN` |
| `0x6019fd65` | `SC_MIXO` |
| `0x6019fd6d` | `SC_LOCR` |
| `0x6019fd75` | `SC_MAJ_PENT` |
| `0x6019fd7b` | `SC_MIN_PENT` |
| `0x6019fd81` | `SC_BLUES` |
| `0x6019fd88` | `SC_WHOLE` |
| `0x6019fd8f` | `PROGS` |
| `0x6019fdb2` | `SEEDED_IDS` |
| `0x6019fdbc` | `lab_name` |
| `0x6019fddc` | `led_on` |
| `0x6019fddf` | `led_off.297` |
| `0x6019fde4` | `scale_name` |
| `0x6019fe1c` | `chord_prog_name` |
| `0x6019fe3c` | `chord_mode_name` |
| `0x6019fe4c` | `chord_short_name` |
| `0x6019fea0` | `native_to_gen` |
| `0x6019fec7` | `vis_always` |
| `0x6019fecd` | `vis_lab` |
| `0x6019ff00` | `style_name` |
| `0x6019ff14` | `note_name` |
| `0x6019ff44` | `param_label.names` |
| `0x601a0004` | `arp_mode_name` |
| `0x601a0024` | `preset_name` |
| `0x601a0034` | `chord_full_name` |

### Relocations

| Place | Type | Symbol | Value |
|---|---|---|---|
| `0x6018ca4a` | THM_CALL | `fw_audio_irq_off` = `0x600b1121` | `-0xdb92e` |
| `0x6018ca58` | ABS32 | `fw_edit_lock_depth` = `0x2001daf4` | `0x2001daf4` |
| `0x6018ca6a` | THM_JUMP24 | `fw_audio_irq_on` = `0x600b1115` | `-0xdb95a` |
| `0x6018ca70` | ABS32 | `fw_edit_lock_depth` = `0x2001daf4` | `0x2001daf4` |
| `0x6018ca9c` | THM_CALL | `udiv` = `0x6018cacf` | `0x2e` |
| `0x6018cb36` | THM_CALL | `pairs_to_bits` = `0x6018cbfd` | `0xc2` |
| `0x6018cb4c` | THM_CALL | `fw_menu_build_root` = `0x600e9e59` | `-0xa2cf8` |
| `0x6018cb50` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `0x1a58` |
| `0x6018cbd4` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018cbdc` | ABS32 | `fw_operator_new` = `0x600aab65` | `0x600aab65` |
| `0x6018cbe0` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x60190397` |
| `0x6018cbe4` | ABS32 | `cfw_menu_build_lfo` = `0x6019593f` | `0x6019593f` |
| `0x6018cbe8` | ABS32 | `fw_menu_submenu_init` = `0x600e9d75` | `0x600e9d75` |
| `0x6018cbec` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x6019039b` |
| `0x6018cbf0` | ABS32 | `cfw_menu_build_matrix` = `0x60195941` | `0x60195941` |
| `0x6018cbf4` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x601903a2` |
| `0x6018cbf8` | ABS32 | `cfw_menu_build_genesis` = `0x6019acfb` | `0x6019acfb` |
| `0x6018cc64` | THM_CALL | `fw_menu_build_cc` = `0x600e7cf9` | `-0xa4f70` |
| `0x6018cc68` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `0x1940` |
| `0x6018cc7c` | THM_JUMP24 | `cfw_cc_append` = `0x601977b9` | `0xab38` |
| `0x6018ccb0` | THM_CALL | `fw_operator_new` = `0x600aab65` | `-0xe2150` |
| `0x6018ccbe` | THM_CALL | `fw_menu_action_init` = `0x600e7861` | `-0xa5462` |
| `0x6018ccd4` | ABS32 | `fw_fn_manager_word` = `0x600e44cd` | `0x600e44cd` |
| `0x6018ccf4` | THM_CALL | `cfw_add_action` = `0x6018cc95` | `-0x64` |
| `0x6018cd1c` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6018d195` | `0x474` |
| `0x6018cd24` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6018d195` | `0x46c` |
| `0x6018cd2c` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6018d195` | `0x464` |
| `0x6018cd34` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6018d195` | `0x45c` |
| `0x6018cd4c` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x601903aa` |
| `0x6018cd50` | ABS32 | `inv_x4` = `0x6018cd81` | `0x6018cd81` |
| `0x6018cd54` | ABS32 | `cfw_add_action` = `0x6018cc95` | `0x6018cc95` |
| `0x6018cd58` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x601903ad` |
| `0x6018cd5c` | ABS32 | `inv_x8` = `0x6018cd89` | `0x6018cd89` |
| `0x6018cd60` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x601903b0` |
| `0x6018cd64` | ABS32 | `inv_x16` = `0x6018cd91` | `0x6018cd91` |
| `0x6018cd68` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x601903b4` |
| `0x6018cd6c` | ABS32 | `inv_x32` = `0x6018cd99` | `0x6018cd99` |
| `0x6018cd70` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x601903b8` |
| `0x6018cd74` | ABS32 | `inv_x64` = `0x6018cda1` | `0x6018cda1` |
| `0x6018cd78` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x601903bc` |
| `0x6018cd7c` | ABS32 | `inv_sel` = `0x6018cda9` | `0x6018cda9` |
| `0x6018cd84` | THM_JUMP24 | `do_slice` = `0x6018d18f` | `0x406` |
| `0x6018cd8c` | THM_JUMP24 | `do_slice` = `0x6018d18f` | `0x3fe` |
| `0x6018cd94` | THM_JUMP24 | `do_slice` = `0x6018d18f` | `0x3f6` |
| `0x6018cd9c` | THM_JUMP24 | `do_slice` = `0x6018d18f` | `0x3ee` |
| `0x6018cda4` | THM_JUMP24 | `do_slice` = `0x6018d18f` | `0x3e6` |
| `0x6018cdac` | THM_JUMP24 | `do_slice` = `0x6018d18f` | `0x3de` |
| `0x6018cdb6` | THM_CALL | `fw_menu_build_samples` = `0x600e7995` | `-0xa5426` |
| `0x6018cdbc` | THM_CALL | `fw_operator_new` = `0x600aab65` | `-0xe225c` |
| `0x6018cdca` | THM_CALL | `fw_menu_submenu_init` = `0x600e9d75` | `-0xa305a` |
| `0x6018cdd0` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x601903c4` |
| `0x6018cdd4` | ABS32 | `cfw_menu_build_slice` = `0x6018cd05` | `0x6018cd05` |
| `0x6018cddc` | THM_JUMP24 | `step_at` = `0x6018cde1` | `0x0` |
| `0x6018cdfc` | THM_JUMP24 | `cfw_collect_trigs` = `0x6018ce01` | `0x0` |
| `0x6018ce66` | THM_CALL | `pairs_to_bits` = `0x6018cbfd` | `-0x26e` |
| `0x6018cea8` | THM_CALL | `step_at` = `0x6018cde1` | `-0xcc` |
| `0x6018cf14` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018cf28` | THM_CALL | `fw_undo_push` = `0x600ecfb9` | `-0x9ff74` |
| `0x6018cfae` | THM_CALL | `cfw_collect` = `0x6018cdfb` | `-0x1b8` |
| `0x6018cfbe` | THM_CALL | `fw_menu_close` = `0x600e6a1d` | `-0xa65a6` |
| `0x6018cfde` | THM_CALL | `cfw_edit_begin` = `0x6018cf1d` | `-0xc6` |
| `0x6018d02a` | THM_CALL | `udiv` = `0x6018cacf` | `-0x560` |
| `0x6018d038` | THM_CALL | `slice_pos` = `0x6018d181` | `0x144` |
| `0x6018d046` | THM_CALL | `slice_pos` = `0x6018d181` | `0x136` |
| `0x6018d07e` | THM_CALL | `cfw_step_at` = `0x6018cdd9` | `-0x2aa` |
| `0x6018d084` | THM_CALL | `cfw_edit_lock` = `0x6018ca41` | `-0x648` |
| `0x6018d0a0` | THM_CALL | `cfw_edit_unlock` = `0x6018ca5d` | `-0x648` |
| `0x6018d0b8` | THM_CALL | `cfw_refresh_pads` = `0x6018cf3d` | `-0x180` |
| `0x6018d0c0` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x650` |
| `0x6018d0c8` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x658` |
| `0x6018d0e4` | THM_JUMP24 | `fw_toast_show` = `0x600d99c1` | `-0xb3728` |
| `0x6018d0f0` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x680` |
| `0x6018d0f6` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0x678` |
| `0x6018d0fc` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x68c` |
| `0x6018d102` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0x684` |
| `0x6018d10c` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x69c` |
| `0x6018d12c` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x6bc` |
| `0x6018d132` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0x6b4` |
| `0x6018d138` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x6c8` |
| `0x6018d146` | THM_CALL | `fw_toast_show` = `0x600d99c1` | `-0xb378a` |
| `0x6018d154` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x601903c4` |
| `0x6018d158` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x60190400` |
| `0x6018d15c` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x60190405` |
| `0x6018d160` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x60190408` |
| `0x6018d164` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x6019040b` |
| `0x6018d168` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x6019041d` |
| `0x6018d16c` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x6019041a` |
| `0x6018d170` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x60190422` |
| `0x6018d174` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x60190413` |
| `0x6018d178` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x601903e7` |
| `0x6018d17c` | ABS32 | `[.rodata.str1.1]` = `0x60190397` | `0x601903ca` |
| `0x6018d18a` | THM_JUMP24 | `udiv` = `0x6018cacf` | `-0x6c0` |
| `0x6018d190` | THM_JUMP24 | `cfw_apply_slices` = `0x6018cf99` | `-0x1fc` |
| `0x6018d1c8` | THM_JUMP24 | `cfw_startend_render` = `0x6019143d` | `0x4270` |
| `0x6018d1d6` | THM_JUMP24 | `cfw_slicer_render` = `0x60197fb5` | `0xadda` |
| `0x6018d1e4` | THM_JUMP24 | `cfw_colors_render` = `0x60194545` | `0x735c` |
| `0x6018d1f2` | THM_JUMP24 | `cfw_lfo_render` = `0x60196c09` | `0x9a12` |
| `0x6018d200` | THM_JUMP24 | `cfw_pages_render` = `0x60192801` | `0x55fc` |
| `0x6018d20e` | THM_JUMP24 | `cfw_genesis_render` = `0x6019d5ad` | `0x1039a` |
| `0x6018d226` | THM_CALL | `cfw_steps_sample` = `0x6018dc29` | `0x9fe` |
| `0x6018d264` | THM_CALL | `cfw_item_slices` = `0x6018cc87` | `-0x5e2` |
| `0x6018d26a` | THM_CALL | `fw_eve_begin` = `0x600a95f9` | `-0xe3c76` |
| `0x6018d26e` | THM_CALL | `fw_eve_dlstart` = `0x600a9bc5` | `-0xe36ae` |
| `0x6018d27a` | THM_CALL | `OUTLINED_FUNCTION_2` = `0x6018ea3b` | `0x17bc` |
| `0x6018d280` | THM_CALL | `OUTLINED_FUNCTION_2` = `0x6018ea3b` | `0x17b6` |
| `0x6018d29e` | THM_CALL | `rect` = `0x6018de91` | `0xbee` |
| `0x6018d2bc` | THM_CALL | `cfw_pts` = `0x6018dffd` | `0xd3c` |
| `0x6018d2ec` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `0x12bc` |
| `0x6018d328` | THM_CALL | `cfw_key_tile` = `0x6018dd35` | `0xa08` |
| `0x6018d342` | THM_CALL | `cfw_key_tile` = `0x6018dd35` | `0x9ee` |
| `0x6018d350` | THM_CALL | `cfw_key_tile` = `0x6018dd35` | `0x9e0` |
| `0x6018d372` | THM_CALL | `slen` = `0x6018ea15` | `0x169e` |
| `0x6018d3bc` | THM_CALL | `rect` = `0x6018de91` | `0xad0` |
| `0x6018d3de` | THM_CALL | `text` = `0x6018eb0f` | `0x172c` |
| `0x6018d40a` | THM_CALL | `cfw_key_tile` = `0x6018dd35` | `0x926` |
| `0x6018d41a` | THM_CALL | `cfw_key_tile` = `0x6018dd35` | `0x916` |
| `0x6018d432` | THM_CALL | `cfw_key_tile` = `0x6018dd35` | `0x8fe` |
| `0x6018d444` | THM_CALL | `cfw_key_tile` = `0x6018dd35` | `0x8ec` |
| `0x6018d46a` | THM_CALL | `OUTLINED_FUNCTION_5` = `0x6018ea51` | `0x15e2` |
| `0x6018d4b2` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xa42` |
| `0x6018d4b8` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xa3a` |
| `0x6018d4d0` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xa52` |
| `0x6018d4d8` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xa68` |
| `0x6018d4e2` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xa64` |
| `0x6018d522` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xab2` |
| `0x6018d53c` | THM_CALL | `text` = `0x6018eb0f` | `0x15ce` |
| `0x6018d542` | THM_CALL | `slen` = `0x6018ea15` | `0x14ce` |
| `0x6018d5ae` | THM_CALL | `text` = `0x6018eb0f` | `0x155c` |
| `0x6018d5b6` | THM_CALL | `cfw_pts` = `0x6018dffd` | `0xa42` |
| `0x6018d5ca` | THM_CALL | `OUTLINED_FUNCTION_3` = `0x6018ea41` | `0x1472` |
| `0x6018d5de` | THM_CALL | `cfw_axis` = `0x6018dcc5` | `0x6e2` |
| `0x6018d61e` | THM_CALL | `cfw_draw_wave` = `0x6018df01` | `0x8de` |
| `0x6018d622` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `0xf86` |
| `0x6018d63e` | THM_CALL | `cfw_draw_heads` = `0x60194f39` | `0x78f6` |
| `0x6018d646` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6018ea4b` | `0x1400` |
| `0x6018d64c` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6018ea4b` | `0x13fa` |
| `0x6018d68a` | THM_CALL | `vline` = `0x6018eb25` | `0x1496` |
| `0x6018d6de` | THM_CALL | `OUTLINED_FUNCTION_2` = `0x6018ea3b` | `0x1358` |
| `0x6018d6f2` | THM_CALL | `OUTLINED_FUNCTION_2` = `0x6018ea3b` | `0x1344` |
| `0x6018d704` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6018ea4b` | `0x1342` |
| `0x6018d70a` | THM_CALL | `OUTLINED_FUNCTION_3` = `0x6018ea41` | `0x1332` |
| `0x6018d710` | THM_CALL | `cfw_axis` = `0x6018dcc5` | `0x5b0` |
| `0x6018d73a` | THM_CALL | `cfw_draw_wave` = `0x6018df01` | `0x7c2` |
| `0x6018d73e` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `0xe6a` |
| `0x6018d75e` | THM_CALL | `cfw_draw_heads` = `0x60194f39` | `0x77d6` |
| `0x6018d76a` | THM_CALL | `dl` = `0x6018ea61` | `0x12f2` |
| `0x6018d772` | THM_CALL | `dl` = `0x6018ea61` | `0x12ea` |
| `0x6018d794` | THM_CALL | `dl` = `0x6018ea61` | `0x12c8` |
| `0x6018d7b4` | THM_CALL | `vline` = `0x6018eb25` | `0x136c` |
| `0x6018d7c2` | THM_CALL | `dl` = `0x6018ea61` | `0x129a` |
| `0x6018d7ce` | THM_CALL | `vline` = `0x6018eb25` | `0x1352` |
| `0x6018d7da` | THM_CALL | `vline` = `0x6018eb25` | `0x1346` |
| `0x6018d7ec` | THM_CALL | `dl` = `0x6018ea61` | `0x1270` |
| `0x6018d7f6` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xd78` |
| `0x6018d810` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xda0` |
| `0x6018d81c` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xdac` |
| `0x6018d834` | THM_CALL | `text` = `0x6018eb0f` | `0x12d6` |
| `0x6018d842` | THM_CALL | `draw_message` = `0x6018e9a5` | `0x115e` |
| `0x6018d876` | THM_CALL | `rect` = `0x6018de91` | `0x616` |
| `0x6018d880` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xe10` |
| `0x6018d886` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xe08` |
| `0x6018d896` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xe26` |
| `0x6018d8b2` | THM_CALL | `text_f` = `0x6018eab1` | `0x11fa` |
| `0x6018d8bc` | THM_CALL | `dl` = `0x6018ea61` | `0x11a0` |
| `0x6018d8c0` | THM_CALL | `fw_eve_end` = `0x600a9619` | `-0xe42ac` |
| `0x6018d8d6` | THM_CALL | `dl` = `0x6018ea61` | `0x1186` |
| `0x6018d8e0` | THM_CALL | `dl` = `0x6018ea61` | `0x117c` |
| `0x6018d922` | THM_CALL | `dl` = `0x6018ea61` | `0x113a` |
| `0x6018d942` | THM_CALL | `dl` = `0x6018ea61` | `0x111a` |
| `0x6018d98a` | THM_CALL | `vline` = `0x6018eb25` | `0x1196` |
| `0x6018d9bc` | THM_CALL | `OUTLINED_FUNCTION_5` = `0x6018ea51` | `0x1090` |
| `0x6018d9f8` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xf7a` |
| `0x6018da42` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xfd2` |
| `0x6018da4e` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xfde` |
| `0x6018da5c` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xfde` |
| `0x6018da7e` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0x1000` |
| `0x6018da90` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x1020` |
| `0x6018dad4` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0x1056` |
| `0x6018dae6` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x1076` |
| `0x6018db14` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018db1c` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601904d3` |
| `0x6018db20` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601904cd` |
| `0x6018db24` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601904c6` |
| `0x6018db28` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601904c0` |
| `0x6018db2c` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601904af` |
| `0x6018db30` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601904b6` |
| `0x6018db34` | ABS32 | `[.rodata.draw_strip.lab]` = `0x60190634` | `0x60190634` |
| `0x6018db38` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x6019058c` |
| `0x6018db3c` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x6019058e` |
| `0x6018db40` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x60190591` |
| `0x6018db44` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x60190596` |
| `0x6018db48` | ABS32 | `dl` = `0x6018ea61` | `0x6018ea61` |
| `0x6018db5c` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601905a0` |
| `0x6018db60` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601905a6` |
| `0x6018db64` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x60190598` |
| `0x6018db68` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601905ad` |
| `0x6018db70` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601905e3` |
| `0x6018db74` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601905e6` |
| `0x6018db78` | ABS32 | `text` = `0x6018eb0f` | `0x6018eb0f` |
| `0x6018db7c` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601905ef` |
| `0x6018db80` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601905f6` |
| `0x6018db84` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x60190612` |
| `0x6018db88` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601905fe` |
| `0x6018db8c` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x6019062d` |
| `0x6018db90` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x60190625` |
| `0x6018db98` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x60190555` |
| `0x6018db9c` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x60190567` |
| `0x6018dba0` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x6019057c` |
| `0x6018dba4` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601904da` |
| `0x6018dba8` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601904f0` |
| `0x6018dbac` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x60190509` |
| `0x6018dbb0` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x6019051a` |
| `0x6018dbb4` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x6019052a` |
| `0x6018dbb8` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x60190541` |
| `0x6018dbbc` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601905b4` |
| `0x6018dbc0` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601905bb` |
| `0x6018dbc4` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601905c5` |
| `0x6018dbce` | THM_JUMP24 | `cfw_pool_sample` = `0x6018dbd3` | `0x0` |
| `0x6018dc3c` | THM_CALL | `cfw_collect` = `0x6018cdfb` | `-0xe46` |
| `0x6018dc84` | THM_CALL | `cfw_step_at` = `0x6018cdd9` | `-0xeb0` |
| `0x6018dcae` | THM_CALL | `cfw_sample_get` = `0x6018dbc9` | `-0xea` |
| `0x6018dd24` | ABS32 | `dl` = `0x6018ea61` | `0x6018ea61` |
| `0x6018dd9a` | THM_CALL | `rect` = `0x6018de91` | `0xf2` |
| `0x6018de26` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6018ea4b` | `0xc20` |
| `0x6018de32` | THM_CALL | `dl` = `0x6018ea61` | `0xc2a` |
| `0x6018de68` | ABS32 | `[.rodata.f12w]` = `0x60190450` | `0x60190450` |
| `0x6018de6c` | ABS32 | `dl` = `0x6018ea61` | `0x6018ea61` |
| `0x6018dece` | THM_CALL | `OUTLINED_FUNCTION_1` = `0x6018ea2f` | `0xb5c` |
| `0x6018dede` | THM_CALL | `OUTLINED_FUNCTION_1` = `0x6018ea2f` | `0xb4c` |
| `0x6018def4` | ABS32 | `dl` = `0x6018ea61` | `0x6018ea61` |
| `0x6018dfb6` | THM_CALL | `dl` = `0x6018ea61` | `0xaa6` |
| `0x6018dfe6` | THM_CALL | `vline` = `0x6018eb25` | `0xb3a` |
| `0x6018e012` | THM_CALL | `fw_operator_new` = `0x600aab65` | `-0xe34b2` |
| `0x6018e038` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018e08a` | THM_JUMP24 | `cfw_pts_keep_visible` = `0x6018e04d` | `-0x42` |
| `0x6018e0ce` | THM_JUMP24 | `cfw_pts_keep_visible` = `0x6018e04d` | `-0x86` |
| `0x6018e0d2` | THM_JUMP24 | `toggle` = `0x6018e0d7` | `0x0` |
| `0x6018e0de` | THM_CALL | `nearest` = `0x6018e179` | `0x96` |
| `0x6018e136` | THM_JUMP24 | `remove_at` = `0x6018e15b` | `0x20` |
| `0x6018e148` | THM_CALL | `nearest` = `0x6018e179` | `0x2c` |
| `0x6018e154` | THM_JUMP24 | `remove_at` = `0x6018e15b` | `0x2` |
| `0x6018e1da` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `0x28e` |
| `0x6018e1fa` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6018ea23` | `0x824` |
| `0x6018e210` | THM_JUMP24 | `cfw_startend_input` = `0x601913c5` | `0x31b0` |
| `0x6018e214` | THM_CALL | `cfw_pts` = `0x6018dffd` | `-0x21c` |
| `0x6018e266` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6018ea23` | `0x7b8` |
| `0x6018e274` | THM_CALL | `redraw` = `0x6018e4a1` | `0x228` |
| `0x6018e284` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6018ea23` | `0x79a` |
| `0x6018e2e0` | THM_CALL | `cfw_steps_sample` = `0x6018dc29` | `-0x6bc` |
| `0x6018e34e` | THM_CALL | `cfw_pts_zoom` = `0x6018e08f` | `-0x2c4` |
| `0x6018e3ae` | THM_CALL | `cfw_pts_move` = `0x6018e07f` | `-0x334` |
| `0x6018e3b2` | THM_CALL | `redraw` = `0x6018e4a1` | `0xea` |
| `0x6018e3fc` | THM_CALL | `redraw` = `0x6018e4a1` | `0xa0` |
| `0x6018e40a` | THM_CALL | `cfw_apply_slices` = `0x6018cf99` | `-0x1476` |
| `0x6018e410` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `0x198` |
| `0x6018e422` | THM_CALL | `cfw_export_slices` = `0x60190c4d` | `0x2826` |
| `0x6018e43a` | THM_CALL | `toggle` = `0x6018e0d7` | `-0x368` |
| `0x6018e454` | THM_CALL | `nearest` = `0x6018e179` | `-0x2e0` |
| `0x6018e45c` | THM_CALL | `remove_at` = `0x6018e15b` | `-0x306` |
| `0x6018e464` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018e49c` | ABS32 | `cfw_wave_vt` = `0x60190428` | `0x60190428` |
| `0x6018e4aa` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `-0x42` |
| `0x6018e4c4` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018e54c` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0x88` |
| `0x6018e556` | THM_CALL | `cfw_param_screen` = `0x6018e52d` | `-0x2e` |
| `0x6018e55e` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0x9a` |
| `0x6018e566` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0xa2` |
| `0x6018e57e` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0xba` |
| `0x6018e592` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0xce` |
| `0x6018e5a0` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0xdc` |
| `0x6018e5b0` | THM_CALL | `cfw_view_state` = `0x6018e615` | `0x60` |
| `0x6018e604` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018e648` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018e660` | THM_CALL | `cfw_view_state` = `0x6018e615` | `-0x50` |
| `0x6018e6a4` | THM_JUMP24 | `fw_fmt_startend` = `0x600da3dd` | `-0xb42cc` |
| `0x6018e6a8` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018e6d0` | THM_JUMP24 | `view_close` = `0x6018e6e9` | `0x14` |
| `0x6018e6d8` | ABS32 | `cfw_menu_build_lfo` = `0x6019593f` | `0x6019593f` |
| `0x6018e6dc` | ABS32 | `cfw_menu_build_matrix` = `0x60195941` | `0x60195941` |
| `0x6018e6e0` | ABS32 | `cfw_menu_build_slice` = `0x6018cd05` | `0x6018cd05` |
| `0x6018e6e4` | ABS32 | `cfw_menu_build_genesis` = `0x6019acfb` | `0x6019acfb` |
| `0x6018e6f8` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `-0x290` |
| `0x6018e74a` | THM_CALL | `list_show` = `0x6018e95d` | `0x20e` |
| `0x6018e77c` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018e78c` | THM_CALL | `fw_menu_screen_update` = `0x601057c1` | `-0x88fd0` |
| `0x6018e790` | THM_CALL | `cfw_view_state` = `0x6018e615` | `-0x180` |
| `0x6018e7be` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `-0x216` |
| `0x6018e7e8` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `-0x240` |
| `0x6018e7fe` | THM_CALL | `in_slice_menu` = `0x6018e93d` | `0x13a` |
| `0x6018e804` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `-0x25c` |
| `0x6018e81a` | THM_CALL | `in_slice_menu` = `0x6018e93d` | `0x11e` |
| `0x6018e83c` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `-0x3d4` |
| `0x6018e84e` | THM_CALL | `view_close` = `0x6018e6e9` | `-0x16a` |
| `0x6018e8b2` | THM_CALL | `cfw_lfo_enter` = `0x60195943` | `0x708c` |
| `0x6018e8c8` | THM_CALL | `list_show` = `0x6018e95d` | `0x90` |
| `0x6018e8d2` | THM_CALL | `cfw_mod_ui` = `0x6019479d` | `0x5ec6` |
| `0x6018e8e0` | THM_CALL | `cfw_slicer_enter` = `0x60197ecd` | `0x95e8` |
| `0x6018e8ee` | THM_CALL | `cfw_genesis_enter` = `0x6019acfd` | `0xc40a` |
| `0x6018e900` | THM_JUMP24 | `view_close` = `0x6018e6e9` | `-0x21c` |
| `0x6018e928` | ABS32 | `cfw_menu_build_genesis` = `0x6019acfb` | `0x6019acfb` |
| `0x6018e92c` | ABS32 | `cfw_menu_build_matrix` = `0x60195941` | `0x60195941` |
| `0x6018e930` | ABS32 | `cfw_menu_build_lfo` = `0x6019593f` | `0x6019593f` |
| `0x6018e934` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018e938` | ABS32 | `cfw_wave_vt` = `0x60190428` | `0x60190428` |
| `0x6018e958` | ABS32 | `cfw_menu_build_slice` = `0x6018cd05` | `0x6018cd05` |
| `0x6018e98e` | THM_CALL | `cfw_view_state` = `0x6018e615` | `-0x37e` |
| `0x6018e994` | THM_CALL | `view_close` = `0x6018e6e9` | `-0x2b0` |
| `0x6018e99e` | THM_JUMP24 | `fw_menu_screen_hide` = `0x60104e31` | `-0x89b72` |
| `0x6018e9b2` | THM_CALL | `OUTLINED_FUNCTION_3` = `0x6018ea41` | `0x8a` |
| `0x6018e9b8` | THM_CALL | `cfw_axis` = `0x6018dcc5` | `-0xcf8` |
| `0x6018e9c2` | THM_CALL | `dl` = `0x6018ea61` | `0x9a` |
| `0x6018e9d8` | THM_CALL | `text` = `0x6018eb0f` | `0x132` |
| `0x6018e9ec` | THM_CALL | `text` = `0x6018eb0f` | `0x11e` |
| `0x6018ea06` | THM_CALL | `text` = `0x6018eb0f` | `0x104` |
| `0x6018ea3c` | THM_JUMP24 | `dl` = `0x6018ea61` | `0x20` |
| `0x6018ea4c` | THM_JUMP24 | `dl` = `0x6018ea61` | `0x10` |
| `0x60190428` | ABS32 | `cfw_wave_render` = `0x6018d19d` | `0x6018d19d` |
| `0x6019042c` | ABS32 | `fw_w9_append` = `0x600b1655` | `0x600b1655` |
| `0x60190430` | ABS32 | `fw_w9_cache` = `0x600b1629` | `0x600b1629` |
| `0x60190434` | ABS32 | `fw_w9_nop` = `0x600b15d5` | `0x600b15d5` |
| `0x60190438` | ABS32 | `fw_w9_nop` = `0x600b15d5` | `0x600b15d5` |
| `0x6019043c` | ABS32 | `fw_w9_nop` = `0x600b15d5` | `0x600b15d5` |
| `0x60190440` | ABS32 | `fw_w9_set_colors` = `0x600b15dd` | `0x600b15dd` |
| `0x60190444` | ABS32 | `fw_w9_nop` = `0x600b15d5` | `0x600b15d5` |
| `0x60190448` | ABS32 | `fw_w9_nop` = `0x600b15d5` | `0x600b15d5` |
| `0x6019044c` | ABS32 | `fw_w9_delete` = `0x600b15e1` | `0x600b15e1` |
| `0x60190634` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601905d0` |
| `0x60190638` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601905d2` |
| `0x6019063c` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601905d4` |
| `0x60190640` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601905d7` |
| `0x60190644` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601905da` |
| `0x60190648` | ABS32 | `[.rodata.str1.1]` = `0x601904af` | `0x601905dd` |
| `0x6018ea72` | THM_CALL | `eve_sync` = `0x6018ea95` | `0x1e` |
| `0x6018ea78` | THM_CALL | `fw_eve_word` = `0x600a9c91` | `-0xe4dec` |
| `0x6018ea90` | ABS32 | `fw_eve_wp` = `0x20002816` | `0x20002816` |
| `0x6018ea9a` | THM_CALL | `fw_eve_end` = `0x600a9619` | `-0xe5486` |
| `0x6018ea9e` | THM_CALL | `fw_eve_idle` = `0x600a9639` | `-0xe546a` |
| `0x6018eaa6` | THM_CALL | `fw_eve_begin` = `0x600a95f9` | `-0xe54b2` |
| `0x6018eaca` | THM_CALL | `dl` = `0x6018ea61` | `-0x6e` |
| `0x6018eadc` | THM_CALL | `eve_sync` = `0x6018ea95` | `-0x4c` |
| `0x6018eaf0` | THM_CALL | `fw_eve_text` = `0x600a9a1d` | `-0xe50d8` |
| `0x6018eb1e` | THM_CALL | `text_f` = `0x6018eab1` | `-0x72` |
| `0x6018eb44` | THM_CALL | `dl` = `0x6018ea61` | `-0xe8` |
| `0x6018eb58` | THM_JUMP24 | `dl` = `0x6018ea61` | `-0xfc` |
| `0x6018ece8` | THM_CALL | `gen_native_duration_ok` = `0x6018f2e3` | `0x5f6` |
| `0x6018ecf6` | THM_CALL | `gen_native_duration_ok` = `0x6018f2e3` | `0x5e8` |
| `0x6018ed7e` | THM_CALL | `gen_native_duration_ok` = `0x6018f2e3` | `0x560` |
| `0x6018ede0` | THM_CALL | `gen_scale_quantize` = `0x60198b25` | `0x9d40` |
| `0x6018eef2` | THM_CALL | `gen_rng_seed` = `0x601989cf` | `0x9ad8` |
| `0x6018ef32` | THM_CALL | `rhythm_blocked` = `0x6018f2bb` | `0x384` |
| `0x6018ef3c` | THM_CALL | `OUTLINED_FUNCTION_1` = `0x6018f335` | `0x3f4` |
| `0x6018ef50` | THM_CALL | `nonzero_delta` = `0x6018f2cb` | `0x376` |
| `0x6018efbe` | THM_CALL | `rhythm_blocked` = `0x6018f2bb` | `0x2f8` |
| `0x6018efc6` | THM_CALL | `OUTLINED_FUNCTION_1` = `0x6018f335` | `0x36a` |
| `0x6018eff6` | THM_CALL | `rhythm_blocked` = `0x6018f2bb` | `0x2c0` |
| `0x6018effe` | THM_CALL | `OUTLINED_FUNCTION_1` = `0x6018f335` | `0x332` |
| `0x6018f07e` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6018f32b` | `0x2a8` |
| `0x6018f084` | THM_CALL | `OUTLINED_FUNCTION_2` = `0x6018f33b` | `0x2b2` |
| `0x6018f090` | THM_CALL | `gen_scale_quantize` = `0x60198b25` | `0x9a90` |
| `0x6018f0a0` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6018f32b` | `0x286` |
| `0x6018f0be` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6018f32b` | `0x268` |
| `0x6018f0c6` | THM_CALL | `OUTLINED_FUNCTION_1` = `0x6018f335` | `0x26a` |
| `0x6018f0d8` | THM_CALL | `nonzero_delta` = `0x6018f2cb` | `0x1ee` |
| `0x6018f0f6` | THM_CALL | `gen_scale_quantize` = `0x60198b25` | `0x9a2a` |
| `0x6018f116` | THM_CALL | `attr_blocked` = `0x6018f30d` | `0x1f2` |
| `0x6018f120` | THM_CALL | `OUTLINED_FUNCTION_1` = `0x6018f335` | `0x210` |
| `0x6018f158` | THM_CALL | `gen_buf_init` = `0x601987c1` | `0x9664` |
| `0x6018f16a` | THM_CALL | `gen_xform_velocity` = `0x60199457` | `0xa2e8` |
| `0x6018f196` | THM_CALL | `attr_blocked` = `0x6018f30d` | `0x172` |
| `0x6018f19e` | THM_CALL | `OUTLINED_FUNCTION_1` = `0x6018f335` | `0x192` |
| `0x6018f1b0` | THM_CALL | `gen_rng_range` = `0x60198a13` | `0x985e` |
| `0x6018f200` | THM_CALL | `OUTLINED_FUNCTION_2` = `0x6018f33b` | `0x136` |
| `0x6018f20c` | THM_CALL | `gen_scale_quantize` = `0x60198b25` | `0x9914` |
| `0x6018f272` | THM_CALL | `gen_buf_sort` = `0x6019881b` | `0x95a4` |
| `0x6018f286` | THM_CALL | `gen_xform_reverse` = `0x6019934f` | `0xa0c4` |
| `0x6018f29a` | THM_CALL | `gen_xform_rotate` = `0x601993b3` | `0xa114` |
| `0x6018f2a6` | THM_CALL | `gen_buf_validate` = `0x60198905` | `0x965a` |
| `0x6018f2c2` | THM_JUMP24 | `gen_mutate_step_protected` = `0x6018eb8f` | `-0x738` |
| `0x6018f2d2` | THM_CALL | `gen_rng_bound` = `0x601989db` | `0x9704` |
| `0x6018f314` | THM_CALL | `gen_mutate_step_protected` = `0x6018eb8f` | `-0x78a` |
| `0x6018f330` | THM_JUMP24 | `attr_blocked` = `0x6018f30d` | `-0x28` |
| `0x6018f336` | THM_JUMP24 | `gen_rng_bound` = `0x601989db` | `0x96a0` |
| `0x6018f384` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x6019064c` |
| `0x6018f388` | ABS32 | `inv_subtle` = `0x6018f3a9` | `0x6018f3a9` |
| `0x6018f38c` | ABS32 | `cfw_add_action` = `0x6018cc95` | `0x6018cc95` |
| `0x6018f390` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x60190653` |
| `0x6018f394` | ABS32 | `inv_medium` = `0x6018f3b1` | `0x6018f3b1` |
| `0x6018f398` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x6019065a` |
| `0x6018f39c` | ABS32 | `inv_wild` = `0x6018f3b9` | `0x6018f3b9` |
| `0x6018f3a0` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x6019065f` |
| `0x6018f3a4` | ABS32 | `inv_undo` = `0x6018f3c1` | `0x6018f3c1` |
| `0x6018f3ac` | THM_JUMP24 | `do_randomize` = `0x6018f511` | `0x160` |
| `0x6018f3b4` | THM_JUMP24 | `do_randomize` = `0x6018f511` | `0x158` |
| `0x6018f3bc` | THM_JUMP24 | `do_randomize` = `0x6018f511` | `0x150` |
| `0x6018f434` | THM_JUMP24 | `toast` = `0x6018f861` | `0x428` |
| `0x6018f488` | THM_CALL | `cfw_edit_lock` = `0x6018ca41` | `-0x2a4c` |
| `0x6018f49c` | THM_CALL | `cfw_edit_unlock` = `0x6018ca5d` | `-0x2a44` |
| `0x6018f4c0` | THM_CALL | `toast` = `0x6018f861` | `0x39c` |
| `0x6018f4cc` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018f4d8` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x601906e8` |
| `0x6018f4dc` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x601906f8` |
| `0x6018f4e0` | ABS32 | `fw_topt_none` = `0x60078204` | `0x60078204` |
| `0x6018f4e4` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x60190712` |
| `0x6018f4ee` | THM_CALL | `fw_menu_build_synth` = `0x600ea4c9` | `-0xa502a` |
| `0x6018f4f4` | THM_CALL | `fw_operator_new` = `0x600aab65` | `-0xe4994` |
| `0x6018f502` | THM_CALL | `fw_menu_submenu_init` = `0x600e9d75` | `-0xa5792` |
| `0x6018f508` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x60190664` |
| `0x6018f50c` | ABS32 | `cfw_menu_build_rand` = `0x6018f349` | `0x6018f349` |
| `0x6018f56a` | THM_CALL | `fw_operator_new` = `0x600aab65` | `-0xe4a0a` |
| `0x6018f57c` | THM_CALL | `param_count` = `0x6018f86b` | `0x2ea` |
| `0x6018f600` | THM_CALL | `param_count` = `0x6018f86b` | `0x266` |
| `0x6018f67a` | THM_CALL | `has` = `0x6018f889` | `0x20a` |
| `0x6018f686` | THM_CALL | `has` = `0x6018f889` | `0x1fe` |
| `0x6018f692` | THM_CALL | `has` = `0x6018f889` | `0x1f2` |
| `0x6018f69e` | THM_CALL | `has` = `0x6018f889` | `0x1e6` |
| `0x6018f6aa` | THM_CALL | `has` = `0x6018f889` | `0x1da` |
| `0x6018f6ce` | THM_CALL | `has` = `0x6018f889` | `0x1b6` |
| `0x6018f6e6` | THM_CALL | `has` = `0x6018f889` | `0x19e` |
| `0x6018f6fa` | THM_CALL | `has` = `0x6018f889` | `0x18a` |
| `0x6018f70c` | THM_CALL | `rand01` = `0x6018f8c1` | `0x1b0` |
| `0x6018f726` | THM_CALL | `rand01` = `0x6018f8c1` | `0x196` |
| `0x6018f75c` | THM_CALL | `cfw_edit_lock` = `0x6018ca41` | `-0x2d20` |
| `0x6018f770` | THM_CALL | `cfw_edit_unlock` = `0x6018ca5d` | `-0x2d18` |
| `0x6018f7b8` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x2d48` |
| `0x6018f7be` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0x2d40` |
| `0x6018f7c4` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x2d54` |
| `0x6018f7d0` | THM_CALL | `toast` = `0x6018f861` | `0x8c` |
| `0x6018f7f4` | THM_JUMP24 | `toast` = `0x6018f861` | `0x68` |
| `0x6018f808` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018f810` | ABS32 | `fw_topt_none` = `0x60078204` | `0x60078204` |
| `0x6018f81c` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x6019068e` |
| `0x6018f820` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x60190697` |
| `0x6018f824` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x60190685` |
| `0x6018f828` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x6019069e` |
| `0x6018f82c` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x601906ae` |
| `0x6018f830` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x601906b5` |
| `0x6018f834` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x601906ba` |
| `0x6018f838` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x601906bf` |
| `0x6018f83c` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x601906c5` |
| `0x6018f844` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x601906d2` |
| `0x6018f84c` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x601906d9` |
| `0x6018f854` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x601906e0` |
| `0x6018f85c` | ABS32 | `[.rodata.str1.1]` = `0x6019064c` | `0x6019066e` |
| `0x6018f866` | THM_JUMP24 | `fw_toast_show` = `0x600d99c1` | `-0xb5eaa` |
| `0x6018f900` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018f93c` | ABS32 | `fw_millis` = `0x200064c8` | `0x200064c8` |
| `0x6018f940` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018f95a` | THM_JUMP24 | `fw_libc_init_array` = `0x6015091d` | `-0x3f042` |
| `0x6018f960` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018f96a` | THM_CALL | `fw_reader_gain` = `0x60112b75` | `-0x7cdfa` |
| `0x6018f96e` | THM_CALL | `mod_live` = `0x6018f981` | `0xe` |
| `0x6018f97a` | THM_JUMP24 | `cfw_mod_block` = `0x60194add` | `0x515e` |
| `0x6018f9a4` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018f9ac` | ABS32 | `fw_millis` = `0x200064c8` | `0x200064c8` |
| `0x6018f9b6` | THM_CALL | `fw_tgt_get` = `0x6010ddd9` | `-0x81be2` |
| `0x6018f9bc` | THM_CALL | `mod_live` = `0x6018f981` | `-0x40` |
| `0x6018f9ca` | THM_JUMP24 | `cfw_mod_note` = `0x60194e01` | `0x5432` |
| `0x6018f9de` | THM_CALL | `cfw_ram_check` = `0x6018f911` | `-0xd2` |
| `0x6018f9e4` | THM_CALL | `fw_app_update` = `0x600c84f5` | `-0xc74f4` |
| `0x6018f9fe` | THM_CALL | `screen` = `0x6018fc71` | `0x26e` |
| `0x6018fa98` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `-0x14f0` |
| `0x6018faa0` | THM_CALL | `cfw_startend_tick` = `0x60191089` | `0x15e4` |
| `0x6018faa4` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `-0x14fc` |
| `0x6018faac` | THM_CALL | `cfw_mod_tick` = `0x60195081` | `0x55d0` |
| `0x6018fab0` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `-0x1508` |
| `0x6018fab8` | THM_CALL | `cfw_pages_tick` = `0x601919c9` | `0x1f0c` |
| `0x6018fabc` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `-0x1514` |
| `0x6018facc` | THM_JUMP24 | `cfw_colors_tick` = `0x60194015` | `0x4544` |
| `0x6018fad8` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018fadc` | ABS32 | `fw_millis` = `0x200064c8` | `0x200064c8` |
| `0x6018fae0` | ABS32 | `[.rodata.cst16]` = `0x601907f4` | `0x601907f4` |
| `0x6018faec` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6018ff69` | `0x478` |
| `0x6018faf2` | THM_CALL | `OUTLINED_FUNCTION_5` = `0x6018ff97` | `0x4a0` |
| `0x6018faf8` | THM_JUMP24 | `OUTLINED_FUNCTION_6` = `0x6018ff9f` | `0x4a2` |
| `0x6018fafc` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `-0x1554` |
| `0x6018fb04` | THM_CALL | `OUTLINED_FUNCTION_1` = `0x6018ff75` | `0x46c` |
| `0x6018fb0e` | THM_CALL | `OUTLINED_FUNCTION_3` = `0x6018ff87` | `0x474` |
| `0x6018fb18` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6018ff8f` | `0x472` |
| `0x6018fb20` | THM_CALL | `OUTLINED_FUNCTION_2` = `0x6018ff7d` | `0x458` |
| `0x6018fb2c` | THM_JUMP24 | `fw_in_pad` = `0x600d9cd5` | `-0xb5e5c` |
| `0x6018fb34` | THM_CALL | `cfw_ram_check` = `0x6018f911` | `-0x228` |
| `0x6018fb44` | ABS32 | `fw_millis` = `0x200064c8` | `0x200064c8` |
| `0x6018fb48` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018fb54` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6018ff69` | `0x410` |
| `0x6018fb5a` | THM_CALL | `OUTLINED_FUNCTION_5` = `0x6018ff97` | `0x438` |
| `0x6018fb60` | THM_JUMP24 | `OUTLINED_FUNCTION_6` = `0x6018ff9f` | `0x43a` |
| `0x6018fb64` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `-0x15bc` |
| `0x6018fb6c` | THM_CALL | `OUTLINED_FUNCTION_1` = `0x6018ff75` | `0x404` |
| `0x6018fb76` | THM_CALL | `OUTLINED_FUNCTION_3` = `0x6018ff87` | `0x40c` |
| `0x6018fb80` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6018ff8f` | `0x40a` |
| `0x6018fb90` | THM_CALL | `cfw_tap_key` = `0x601900e5` | `0x550` |
| `0x6018fb98` | THM_CALL | `OUTLINED_FUNCTION_2` = `0x6018ff7d` | `0x3e0` |
| `0x6018fba4` | THM_JUMP24 | `fw_in_button` = `0x600d9d95` | `-0xb5e14` |
| `0x6018fbb0` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6018ff69` | `0x3b4` |
| `0x6018fbb6` | THM_CALL | `OUTLINED_FUNCTION_5` = `0x6018ff97` | `0x3dc` |
| `0x6018fbbc` | THM_JUMP24 | `OUTLINED_FUNCTION_6` = `0x6018ff9f` | `0x3de` |
| `0x6018fbc0` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `-0x1618` |
| `0x6018fbc8` | THM_CALL | `OUTLINED_FUNCTION_1` = `0x6018ff75` | `0x3a8` |
| `0x6018fbd2` | THM_CALL | `OUTLINED_FUNCTION_3` = `0x6018ff87` | `0x3b0` |
| `0x6018fbdc` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6018ff8f` | `0x3ae` |
| `0x6018fbe4` | THM_CALL | `OUTLINED_FUNCTION_2` = `0x6018ff7d` | `0x394` |
| `0x6018fbf0` | THM_JUMP24 | `fw_in_knob` = `0x600d9d3d` | `-0xb5eb8` |
| `0x6018fc04` | THM_CALL | `activity` = `0x6018fb31` | `-0xd8` |
| `0x6018fc08` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `-0x1660` |
| `0x6018fc10` | THM_CALL | `OUTLINED_FUNCTION_1` = `0x6018ff75` | `0x360` |
| `0x6018fc1c` | THM_CALL | `screen` = `0x6018fc71` | `0x50` |
| `0x6018fc48` | THM_JUMP24 | `fw_in_track` = `0x600d9d6d` | `-0xb5ee0` |
| `0x6018fc6c` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018fc98` | THM_CALL | `file_obj_init` = `0x6018ff59` | `0x2bc` |
| `0x6018fca2` | THM_CALL | `fw_file_open` = `0x600aa8d1` | `-0xe53d6` |
| `0x6018fcb0` | THM_CALL | `fw_file_read` = `0x600aa921` | `-0xe5394` |
| `0x6018fd0c` | THM_CALL | `fw_file_close` = `0x600aa895` | `-0xe547c` |
| `0x6018fd28` | THM_JUMP24 | `OUTLINED_FUNCTION_6` = `0x6018ff9f` | `0x272` |
| `0x6018fd2c` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018fd34` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x6019074b` |
| `0x6018fd3c` | ABS32 | `[.rodata.cst4]` = `0x60190804` | `0x60190804` |
| `0x6018fd40` | ABS32 | `fw_millis` = `0x200064c8` | `0x200064c8` |
| `0x6018fd4c` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6018ff69` | `0x218` |
| `0x6018fd52` | THM_CALL | `OUTLINED_FUNCTION_5` = `0x6018ff97` | `0x240` |
| `0x6018fd58` | THM_JUMP24 | `OUTLINED_FUNCTION_6` = `0x6018ff9f` | `0x242` |
| `0x6018fd5c` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `-0x17b4` |
| `0x6018fd64` | THM_CALL | `OUTLINED_FUNCTION_1` = `0x6018ff75` | `0x20c` |
| `0x6018fd6e` | THM_CALL | `OUTLINED_FUNCTION_3` = `0x6018ff87` | `0x214` |
| `0x6018fd78` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6018ff8f` | `0x212` |
| `0x6018fd88` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `-0x17e0` |
| `0x6018fd8e` | THM_CALL | `OUTLINED_FUNCTION_2` = `0x6018ff7d` | `0x1ea` |
| `0x6018fd9a` | THM_JUMP24 | `cfw_encoder_shift` = `0x60192515` | `0x2776` |
| `0x6018fd9e` | THM_CALL | `OUTLINED_FUNCTION_2` = `0x6018ff7d` | `0x1da` |
| `0x6018fdaa` | THM_JUMP24 | `fw_in_encoder` = `0x600d9e5d` | `-0xb5f52` |
| `0x6018fdb0` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018fdca` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `-0x1822` |
| `0x6018fdd4` | THM_CALL | `cfw_colors_pad` = `0x60193d99` | `0x3fc0` |
| `0x6018fde2` | THM_CALL | `cfw_ext_ok` = `0x6018e5ad` | `-0x183a` |
| `0x6018fdea` | THM_CALL | `cfw_lfo_led` = `0x60196a55` | `0x6c66` |
| `0x6018fe04` | THM_CALL | `fw_led_set` = `0x600ac581` | `-0xe3888` |
| `0x6018fe10` | ABS32 | `fw_led_trig_color` = `0x60078dac` | `0x60078dac` |
| `0x6018fe34` | THM_CALL | `fw_operator_new` = `0x600aab65` | `-0xe52d4` |
| `0x6018fe4a` | THM_CALL | `fw_menu_option_init` = `0x600e84a1` | `-0xa79ae` |
| `0x6018fe58` | ABS32 | `fw_fn_manager_word` = `0x600e44cd` | `0x600e44cd` |
| `0x6018fe68` | THM_CALL | `fw_menu_build_settings` = `0x600eac41` | `-0xa522c` |
| `0x6018fe6c` | THM_CALL | `screen` = `0x6018fc71` | `-0x200` |
| `0x6018fec8` | ABS32 | `changed` = `0x6018feed` | `0x6018feed` |
| `0x6018fecc` | ABS32 | `[.rodata.bri_item]` = `0x601907b4` | `0x601907b4` |
| `0x6018fed0` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018fed4` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x60190723` |
| `0x6018fed8` | ABS32 | `cfw_add_option` = `0x6018fe15` | `0x6018fe15` |
| `0x6018fedc` | ABS32 | `[.rodata.dim_item]` = `0x601907dc` | `0x601907dc` |
| `0x6018fee0` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x60190735` |
| `0x6018fee4` | ABS32 | `[.rodata.kt_item]` = `0x601907ec` | `0x601907ec` |
| `0x6018fee8` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x60190740` |
| `0x6018fef2` | THM_CALL | `screen` = `0x6018fc71` | `-0x286` |
| `0x6018ff22` | THM_CALL | `file_obj_init` = `0x6018ff59` | `0x32` |
| `0x6018ff2c` | THM_CALL | `fw_file_open` = `0x600aa8d1` | `-0xe5660` |
| `0x6018ff3a` | THM_CALL | `fw_file_write` = `0x600aa95d` | `-0xe55e2` |
| `0x6018ff40` | THM_CALL | `fw_file_close` = `0x600aa895` | `-0xe56b0` |
| `0x6018ff48` | ABS32 | `fw_millis` = `0x200064c8` | `0x200064c8` |
| `0x6018ff4c` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6018ff54` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x6019074b` |
| `0x6018ff70` | THM_JUMP24 | `activity` = `0x6018fb31` | `-0x444` |
| `0x6018ff78` | THM_JUMP24 | `cfw_lfo_input` = `0x60195961` | `0x59e4` |
| `0x6018ff8a` | THM_JUMP24 | `cfw_colors_input` = `0x60194349` | `0x43ba` |
| `0x6018ff92` | THM_JUMP24 | `cfw_pages_input` = `0x601925bd` | `0x2626` |
| `0x6018ff9a` | THM_JUMP24 | `cfw_points_input` = `0x6018e1b9` | `-0x1de6` |
| `0x601907b4` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x60190761` |
| `0x601907b8` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x60190765` |
| `0x601907bc` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x60190769` |
| `0x601907c0` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x6019076d` |
| `0x601907c4` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x60190771` |
| `0x601907c8` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x60190775` |
| `0x601907cc` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x60190779` |
| `0x601907d0` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x6019077d` |
| `0x601907d4` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x60190781` |
| `0x601907d8` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x60190785` |
| `0x601907dc` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x6019078a` |
| `0x601907e0` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x6019078e` |
| `0x601907e4` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x60190793` |
| `0x601907e8` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x60190799` |
| `0x601907ec` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x601907a0` |
| `0x601907f0` | ABS32 | `[.rodata.str1.1]` = `0x60190723` | `0x601907a7` |
| `0x6018ffea` | THM_JUMP24 | `fw_toast_show` = `0x600d99c1` | `-0xb662e` |
| `0x60190042` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0x1b7e` |
| `0x6019004a` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0x1b86` |
| `0x6019005a` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0x1b96` |
| `0x60190062` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0x1b9e` |
| `0x60190068` | THM_CALL | `cfw_edit_lock` = `0x6018ca41` | `-0x362c` |
| `0x60190078` | THM_CALL | `cfw_edit_unlock` = `0x6018ca5d` | `-0x3620` |
| `0x6019008a` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x361a` |
| `0x60190096` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0x3618` |
| `0x601900b0` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x3640` |
| `0x601900bc` | THM_CALL | `fw_toast_show` = `0x600d99c1` | `-0xb6700` |
| `0x601900cc` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x601900d0` | ABS32 | `fw_millis` = `0x200064c8` | `0x200064c8` |
| `0x601900d8` | ABS32 | `[.rodata.str1.1]` = `0x60190808` | `0x6019081a` |
| `0x601900dc` | ABS32 | `[.rodata.str1.1]` = `0x60190808` | `0x60190821` |
| `0x601900e0` | ABS32 | `[.rodata.str1.1]` = `0x60190808` | `0x60190808` |
| `0x601900fa` | THM_CALL | `cfw_page_title` = `0x6018e545` | `-0x1bba` |
| `0x60190102` | THM_CALL | `cfw_str_is` = `0x6018e515` | `-0x1bf2` |
| `0x6019010c` | THM_CALL | `cfw_tap` = `0x6018ffa5` | `-0x16c` |
| `0x60190118` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x6019011c` | ABS32 | `[.rodata.str1.1]` = `0x60190808` | `0x60190826` |
| `0x6019012e` | THM_CALL | `state` = `0x60190225` | `0xf2` |
| `0x60190148` | THM_CALL | `fw_f_opendir` = `0x600bf1f9` | `-0xd0f54` |
| `0x60190164` | THM_CALL | `fw_f_readdir` = `0x600bf319` | `-0xd0e50` |
| `0x601901a2` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x3732` |
| `0x601901bc` | THM_CALL | `fw_f_closedir` = `0x600bf2ad` | `-0xd0f14` |
| `0x601901ea` | THM_CALL | `fw_operator_new` = `0x600aab65` | `-0xe568a` |
| `0x601901f8` | THM_CALL | `fw_menu_action_init` = `0x600e7861` | `-0xa899c` |
| `0x60190218` | ABS32 | `[.rodata.str1.1]` = `0x6019082c` | `0x6019082c` |
| `0x6019021c` | ABS32 | `row_pressed` = `0x60190295` | `0x60190295` |
| `0x60190220` | ABS32 | `fw_fn_manager_word` = `0x600e44cd` | `0x600e44cd` |
| `0x60190240` | THM_CALL | `fw_operator_new` = `0x600aab65` | `-0xe56e0` |
| `0x60190264` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x60190272` | THM_CALL | `fw_menu_build_file` = `0x600e9fd9` | `-0xa629e` |
| `0x60190278` | THM_CALL | `fw_operator_new` = `0x600aab65` | `-0xe5718` |
| `0x60190286` | THM_CALL | `fw_menu_submenu_init` = `0x600e9d75` | `-0xa6516` |
| `0x6019028c` | ABS32 | `[.rodata.str1.1]` = `0x6019082c` | `0x60190836` |
| `0x60190290` | ABS32 | `cfw_menu_build_delproj` = `0x60190121` | `0x60190121` |
| `0x601902a2` | THM_CALL | `state` = `0x60190225` | `-0x82` |
| `0x601902e2` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x3872` |
| `0x601902e8` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x3878` |
| `0x601902f8` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x60190379` | `0x7c` |
| `0x60190326` | THM_CALL | `fw_rmtree` = `0x600aa6cd` | `-0xe5c5e` |
| `0x6019034a` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x60190379` | `0x2a` |
| `0x60190352` | THM_CALL | `fw_menu_back` = `0x60105085` | `-0x8b2d2` |
| `0x60190360` | ABS32 | `fw_millis` = `0x200064c8` | `0x200064c8` |
| `0x60190364` | ABS32 | `[.rodata.str1.1]` = `0x6019082c` | `0x60190856` |
| `0x60190368` | ABS32 | `cfw_put_str` = `0x6018ca75` | `0x6018ca75` |
| `0x6019036c` | ABS32 | `[.rodata.str1.1]` = `0x6019082c` | `0x60190871` |
| `0x60190370` | ABS32 | `[.rodata.str1.1]` = `0x6019082c` | `0x60190861` |
| `0x60190374` | ABS32 | `[.rodata.str1.1]` = `0x6019082c` | `0x60190845` |
| `0x6019037e` | THM_JUMP24 | `fw_toast_show` = `0x600d99c1` | `-0xb69c2` |
| `0x60190b94` | THM_CALL | `fw_file_open` = `0x600aa8d1` | `-0xe62c8` |
| `0x60190ba2` | THM_CALL | `fw_file_write` = `0x600aa95d` | `-0xe624a` |
| `0x60190bfe` | THM_CALL | `fw_file_write` = `0x600aa95d` | `-0xe62a6` |
| `0x60190c28` | THM_CALL | `fw_file_close` = `0x600aa895` | `-0xe6398` |
| `0x60190c38` | THM_JUMP24 | `OUTLINED_FUNCTION_5` = `0x6019e535` | `0xd8f8` |
| `0x60190c6e` | THM_CALL | `cfw_steps_sample` = `0x6018dc29` | `-0x304a` |
| `0x60190c78` | THM_CALL | `fw_menu_close` = `0x600e6a1d` | `-0xaa260` |
| `0x60190cc8` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x4258` |
| `0x60190cd8` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0x425a` |
| `0x60190ce6` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x4276` |
| `0x60190cec` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x427c` |
| `0x60190cf4` | THM_CALL | `fw_f_mkdir` = `0x600bf491` | `-0xd1868` |
| `0x60190cfa` | THM_CALL | `fw_f_mkdir` = `0x600bf491` | `-0xd186e` |
| `0x60190dc2` | THM_CALL | `OUTLINED_FUNCTION_70` = `0x6019e7a7` | `0xd9e0` |
| `0x60190ddc` | THM_CALL | `write_wav` = `0x60190b0d` | `-0x2d4` |
| `0x60190e00` | THM_CALL | `fw_pool_add_folder` = `0x600ca259` | `-0xc6bac` |
| `0x60190e08` | THM_CALL | `fw_pool_find_folder` = `0x600ca3b5` | `-0xc6a58` |
| `0x60190e1c` | THM_CALL | `fw_import_files` = `0x600ccea1` | `-0xc3f80` |
| `0x60190f0a` | THM_CALL | `cfw_step_at` = `0x6018cdd9` | `-0x4136` |
| `0x60190f28` | THM_CALL | `cfw_edit_begin` = `0x6018cf1d` | `-0x4010` |
| `0x60190f62` | THM_CALL | `OUTLINED_FUNCTION_67` = `0x6019e789` | `0xd822` |
| `0x60190f92` | THM_CALL | `cfw_edit_lock` = `0x6018ca41` | `-0x4556` |
| `0x60190fc2` | THM_CALL | `cfw_edit_unlock` = `0x6018ca5d` | `-0x456a` |
| `0x60190fda` | THM_CALL | `cfw_refresh_pads` = `0x6018cf3d` | `-0x40a2` |
| `0x60190fe8` | THM_CALL | `fw_toast_show` = `0x600d99c1` | `-0xb762c` |
| `0x60190ff8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e8aa` |
| `0x60190ffc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e839` |
| `0x60191000` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e834` |
| `0x60191004` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e83c` |
| `0x60191008` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e846` |
| `0x6019100c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e854` |
| `0x60191010` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e86a` |
| `0x60191014` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e883` |
| `0x6019101c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f102` |
| `0x60191020` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e84f` |
| `0x60191024` | ABS32 | `cfw_put_str` = `0x6018ca75` | `0x6018ca75` |
| `0x60191028` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f227` |
| `0x6019102c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e822` |
| `0x60191094` | THM_CALL | `cfw_view_state` = `0x6018e615` | `-0x2a84` |
| `0x601910a2` | THM_CALL | `cfw_param_screen` = `0x6018e52d` | `-0x2b7a` |
| `0x601910c6` | THM_CALL | `cfw_pts` = `0x6018dffd` | `-0x30ce` |
| `0x601910d6` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `-0x2c6e` |
| `0x601910e8` | THM_CALL | `cfw_page_title` = `0x6018e545` | `-0x2ba8` |
| `0x6019110c` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `-0x2ca4` |
| `0x6019111e` | THM_CALL | `cfw_stock_widgets` = `0x60191031` | `-0xf2` |
| `0x60191150` | THM_JUMP24 | `OUTLINED_FUNCTION_23` = `0x6019e5e9` | `0xd494` |
| `0x60191156` | THM_CALL | `cfw_str_is` = `0x6018e515` | `-0x2c46` |
| `0x60191160` | THM_CALL | `obj_ok` = `0x601912f9` | `0x194` |
| `0x60191182` | THM_CALL | `values` = `0x60191369` | `0x1e2` |
| `0x60191192` | THM_CALL | `cfw_edit_begin` = `0x6018cf1d` | `-0x427a` |
| `0x60191196` | THM_CALL | `cfw_edit_lock` = `0x6018ca41` | `-0x475a` |
| `0x601911ac` | THM_CALL | `cfw_edit_unlock` = `0x6018ca5d` | `-0x4754` |
| `0x601911bc` | THM_CALL | `cfw_stock_widgets` = `0x60191031` | `-0x190` |
| `0x601911cc` | THM_CALL | `values` = `0x60191369` | `0x198` |
| `0x60191200` | THM_CALL | `cfw_pool_sample` = `0x6018dbd3` | `-0x3632` |
| `0x60191208` | THM_CALL | `cfw_heads_key` = `0x60194fe9` | `0x3ddc` |
| `0x60191214` | THM_CALL | `cfw_mod_live` = `0x601948bd` | `0x36a4` |
| `0x60191220` | THM_CALL | `cfw_mod_live` = `0x601948bd` | `0x3698` |
| `0x60191242` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `-0x2dda` |
| `0x601912b8` | THM_CALL | `values` = `0x60191369` | `0xac` |
| `0x601912cc` | THM_CALL | `cfw_pts_keep_visible` = `0x6018e04d` | `-0x3284` |
| `0x601912e0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb02` |
| `0x601912e4` | ABS32 | `cfw_wave_vt` = `0x60190428` | `0x60190428` |
| `0x601912e8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e8ee` |
| `0x60191382` | THM_CALL | `OUTLINED_FUNCTION_15` = `0x6019e593` | `0xd20c` |
| `0x6019138c` | THM_CALL | `OUTLINED_FUNCTION_15` = `0x6019e593` | `0xd202` |
| `0x601913a2` | THM_CALL | `OUTLINED_FUNCTION_15` = `0x6019e593` | `0xd1ec` |
| `0x601913ba` | THM_JUMP24 | `OUTLINED_FUNCTION_46` = `0x6019e6d3` | `0xd314` |
| `0x601913c0` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x601913d2` | THM_CALL | `cfw_pts` = `0x6018dffd` | `-0x33da` |
| `0x601913e4` | THM_CALL | `OUTLINED_FUNCTION_61` = `0x6019e753` | `0xd36a` |
| `0x601913ee` | THM_CALL | `cfw_pts_zoom` = `0x6018e08f` | `-0x3364` |
| `0x60191400` | THM_CALL | `OUTLINED_FUNCTION_61` = `0x6019e753` | `0xd34e` |
| `0x6019140a` | THM_JUMP24 | `OUTLINED_FUNCTION_1` = `0x6019e519` | `0xd10a` |
| `0x60191410` | THM_CALL | `cfw_pts_span` = `0x6018e041` | `-0x33d4` |
| `0x6019141e` | THM_CALL | `cfw_pts_move` = `0x6018e07f` | `-0x33a4` |
| `0x60191438` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x60191448` | THM_CALL | `cfw_pts` = `0x6018dffd` | `-0x3450` |
| `0x60191478` | THM_CALL | `obj_ok` = `0x601912f9` | `-0x184` |
| `0x6019148c` | THM_CALL | `values` = `0x60191369` | `-0x128` |
| `0x601914a2` | THM_CALL | `cfw_pool_sample` = `0x6018dbd3` | `-0x38d4` |
| `0x601914ae` | THM_CALL | `fw_eve_begin` = `0x600a95f9` | `-0xe7eba` |
| `0x601914b2` | THM_CALL | `fw_eve_dlstart` = `0x600a9bc5` | `-0xe78f2` |
| `0x60191510` | THM_CALL | `OUTLINED_FUNCTION_9` = `0x6019e559` | `0xd044` |
| `0x60191520` | THM_CALL | `cfw_key_tile` = `0x6018dd35` | `-0x37f0` |
| `0x6019152e` | THM_CALL | `cfw_key_tile` = `0x6018dd35` | `-0x37fe` |
| `0x6019154e` | THM_CALL | `cfw_pts_span` = `0x6018e041` | `-0x3512` |
| `0x60191584` | THM_CALL | `text` = `0x6018eb0f` | `-0x2a7a` |
| `0x60191596` | THM_CALL | `cfw_axis` = `0x6018dcc5` | `-0x38d6` |
| `0x60191642` | THM_CALL | `cfw_draw_wave` = `0x6018df01` | `-0x3746` |
| `0x60191674` | THM_CALL | `cfw_draw_wave` = `0x6018df01` | `-0x3778` |
| `0x601916ba` | THM_CALL | `cfw_draw_wave` = `0x6018df01` | `-0x37be` |
| `0x601916f2` | THM_CALL | `OUTLINED_FUNCTION_8` = `0x6019e553` | `0xce5c` |
| `0x60191718` | THM_CALL | `OUTLINED_FUNCTION_77` = `0x6019e7e5` | `0xd0c8` |
| `0x60191734` | THM_CALL | `OUTLINED_FUNCTION_77` = `0x6019e7e5` | `0xd0ac` |
| `0x60191752` | THM_CALL | `OUTLINED_FUNCTION_43` = `0x6019e6ab` | `0xcf54` |
| `0x6019175c` | THM_CALL | `OUTLINED_FUNCTION_34` = `0x6019e657` | `0xcef6` |
| `0x60191762` | THM_CALL | `OUTLINED_FUNCTION_34` = `0x6019e657` | `0xcef0` |
| `0x6019177e` | THM_CALL | `vline` = `0x6018eb25` | `-0x2c5e` |
| `0x60191788` | THM_CALL | `OUTLINED_FUNCTION_34` = `0x6019e657` | `0xceca` |
| `0x6019178e` | THM_CALL | `OUTLINED_FUNCTION_34` = `0x6019e657` | `0xcec4` |
| `0x601917ae` | THM_CALL | `vline` = `0x6018eb25` | `-0x2c8e` |
| `0x601917b6` | THM_CALL | `dl` = `0x6018ea61` | `-0x2d5a` |
| `0x601917ce` | THM_CALL | `vline` = `0x6018eb25` | `-0x2cae` |
| `0x601917d6` | THM_CALL | `OUTLINED_FUNCTION_27` = `0x6019e60b` | `0xce30` |
| `0x601917ea` | THM_CALL | `cfw_draw_heads` = `0x60194f39` | `0x374a` |
| `0x6019180c` | THM_CALL | `cfw_mod_mapped` = `0x601949cf` | `0x31be` |
| `0x60191820` | THM_CALL | `cfw_mod_live` = `0x601948bd` | `0x3098` |
| `0x60191834` | THM_CALL | `OUTLINED_FUNCTION_43` = `0x6019e6ab` | `0xce72` |
| `0x6019186a` | THM_CALL | `vline` = `0x6018eb25` | `-0x2d4a` |
| `0x60191870` | THM_CALL | `OUTLINED_FUNCTION_44` = `0x6019e6bd` | `0xce48` |
| `0x60191896` | THM_CALL | `put_ms` = `0x6019195d` | `0xc2` |
| `0x601918aa` | THM_CALL | `text` = `0x6018eb0f` | `-0x2da0` |
| `0x601918b4` | THM_CALL | `put_ms` = `0x6019195d` | `0xa4` |
| `0x601918c2` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x4e52` |
| `0x601918d4` | THM_CALL | `text` = `0x6018eb0f` | `-0x2dca` |
| `0x601918e0` | THM_CALL | `put_ms` = `0x6019195d` | `0x78` |
| `0x601918ea` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x4e7a` |
| `0x601918f0` | THM_CALL | `OUTLINED_FUNCTION_31` = `0x6019e637` | `0xcd42` |
| `0x60191908` | THM_CALL | `text` = `0x6018eb0f` | `-0x2dfe` |
| `0x6019190e` | THM_CALL | `OUTLINED_FUNCTION_3` = `0x6019e527` | `0xcc14` |
| `0x60191912` | THM_CALL | `fw_eve_end` = `0x600a9619` | `-0xe82fe` |
| `0x60191920` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x60191924` | ABS32 | `dl` = `0x6018ea61` | `0x6018ea61` |
| `0x6019192c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb5b` |
| `0x60191930` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb52` |
| `0x60191938` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e8c3` |
| `0x6019193c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e8d6` |
| `0x60191950` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e8e0` |
| `0x60191958` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e8ea` |
| `0x6019196c` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x4efc` |
| `0x60191994` | THM_CALL | `OUTLINED_FUNCTION_69` = `0x6019e799` | `0xce00` |
| `0x601919a8` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0x4f2a` |
| `0x601919ae` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x4f3e` |
| `0x601919bc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f17c` |
| `0x601919c4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e8f8` |
| `0x601919d8` | THM_CALL | `cfw_view_state` = `0x6018e615` | `-0x33c8` |
| `0x601919de` | THM_CALL | `pg` = `0x60192285` | `0x8a2` |
| `0x601919fc` | THM_CALL | `cfw_param_screen` = `0x6018e52d` | `-0x34d4` |
| `0x60191a0e` | THM_CALL | `cfw_page_title` = `0x6018e545` | `-0x34ce` |
| `0x60191a16` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6019e52f` | `0xcb14` |
| `0x60191a62` | THM_CALL | `OUTLINED_FUNCTION_48` = `0x6019e6e5` | `0xcc7e` |
| `0x60191a72` | THM_CALL | `str_eq` = `0x601922d9` | `0x862` |
| `0x60191a82` | THM_CALL | `str_eq` = `0x601922d9` | `0x852` |
| `0x60191a9c` | THM_CALL | `str_eq` = `0x601922d9` | `0x838` |
| `0x60191ab0` | THM_CALL | `OUTLINED_FUNCTION_48` = `0x6019e6e5` | `0xcc30` |
| `0x60191abe` | THM_CALL | `OUTLINED_FUNCTION_48` = `0x6019e6e5` | `0xcc22` |
| `0x60191ad2` | THM_CALL | `cfw_mod_mapped` = `0x601949cf` | `0x2ef8` |
| `0x60191ada` | THM_CALL | `cfw_mod_mapped` = `0x601949cf` | `0x2ef0` |
| `0x60191ae8` | THM_CALL | `OUTLINED_FUNCTION_48` = `0x6019e6e5` | `0xcbf8` |
| `0x60191afc` | THM_CALL | `cfw_mod_mapped` = `0x601949cf` | `0x2ece` |
| `0x60191b0a` | THM_CALL | `cfw_mod_mapped` = `0x601949cf` | `0x2ec0` |
| `0x60191b16` | THM_CALL | `OUTLINED_FUNCTION_48` = `0x6019e6e5` | `0xcbca` |
| `0x60191b64` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `-0x36fc` |
| `0x60191baa` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `-0x3742` |
| `0x60191bd6` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0x3712` |
| `0x60191c00` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0x373c` |
| `0x60191c6a` | THM_CALL | `pk_get` = `0x601922f3` | `0x684` |
| `0x60191c72` | THM_CALL | `pk_count` = `0x60192341` | `0x6ca` |
| `0x60191c90` | THM_CALL | `pk_name` = `0x6019236d` | `0x6d8` |
| `0x60191cc8` | THM_CALL | `pk_name` = `0x6019236d` | `0x6a0` |
| `0x60191d50` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `-0x38e8` |
| `0x60191d62` | THM_CALL | `cfw_stock_widgets` = `0x60191031` | `-0xd36` |
| `0x60191d94` | THM_JUMP24 | `OUTLINED_FUNCTION_23` = `0x6019e5e9` | `0xc850` |
| `0x60191df4` | THM_CALL | `cfw_stock_widgets` = `0x60191031` | `-0xdc8` |
| `0x60191e3c` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0x3978` |
| `0x60191e54` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0x3990` |
| `0x60191eaa` | THM_CALL | `cfw_mod_mapped` = `0x601949cf` | `0x2b20` |
| `0x60191eb8` | THM_CALL | `cfw_mod_live` = `0x601948bd` | `0x2a00` |
| `0x60191eca` | THM_CALL | `cfw_mod_live` = `0x601948bd` | `0x29ee` |
| `0x60191f3a` | THM_CALL | `cfw_mod_save_data` = `0x60194749` | `0x280a` |
| `0x60191f40` | THM_CALL | `cfw_mod_track` = `0x601947af` | `0x286a` |
| `0x60191f4a` | THM_CALL | `peek` = `0x60194759` | `0x280a` |
| `0x60191fb0` | THM_CALL | `OUTLINED_FUNCTION_62` = `0x6019e75b` | `0xc7a6` |
| `0x60192144` | THM_CALL | `parse_db10` = `0x601923e5` | `0x29c` |
| `0x60192224` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x60192228` | ABS32 | `fw_millis` = `0x200064c8` | `0x200064c8` |
| `0x6019222c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e8fc` |
| `0x60192230` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eac1` |
| `0x60192234` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eab6` |
| `0x60192238` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec22` |
| `0x6019223c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e90a` |
| `0x60192240` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eafb` |
| `0x60192244` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eae1` |
| `0x60192248` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e918` |
| `0x6019224c` | ABS32 | `[.rodata.pk_from_title.pre]` = `0x6019f840` | `0x6019f840` |
| `0x60192250` | ABS32 | `[.rodata.cst4]` = `0x6019f850` | `0x6019f850` |
| `0x60192254` | ABS32 | `cfw_wave_vt` = `0x60190428` | `0x60190428` |
| `0x60192258` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f17c` |
| `0x6019225c` | ABS32 | `[.rodata.cfw_pages_tick.mt]` = `0x6019f81c` | `0x6019f81c` |
| `0x60192264` | ABS32 | `hash_str` = `0x601923cd` | `0x601923cd` |
| `0x60192268` | ABS32 | `fw_audio_out` = `0x2000281c` | `0x2000281c` |
| `0x60192270` | ABS32 | `[.rodata.cst16]` = `0x6019f82e` | `0x6019f82e` |
| `0x60192288` | THM_CALL | `pg_valid` = `0x60192459` | `0x1cc` |
| `0x60192292` | THM_CALL | `fw_operator_new` = `0x600aab65` | `-0xe7732` |
| `0x601922d0` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x60192332` | THM_CALL | `pk_count` = `0x60192341` | `0xa` |
| `0x601923b4` | ABS32 | `fw_scale_names` = `0x6007a828` | `0x6007a828` |
| `0x601923b8` | ABS32 | `fw_sat_names` = `0x6007ac70` | `0x6007ac70` |
| `0x601923bc` | ABS32 | `fw_limiter_presets` = `0x60078784` | `0x60078784` |
| `0x601923c0` | ABS32 | `fw_delay_presets` = `0x6007868c` | `0x6007868c` |
| `0x601923c4` | ABS32 | `fw_reverb_presets` = `0x6007872c` | `0x6007872c` |
| `0x601923c8` | ABS32 | `[.rodata.note_name]` = `0x6019ff14` | `0x6019ff14` |
| `0x601923ea` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0x3f26` |
| `0x601924a0` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x601924ba` | THM_CALL | `pg` = `0x60192285` | `-0x23a` |
| `0x601924c0` | THM_CALL | `pg_valid` = `0x60192459` | `-0x6c` |
| `0x601924d2` | THM_CALL | `pg` = `0x60192285` | `-0x252` |
| `0x601924d8` | THM_CALL | `pg_valid` = `0x60192459` | `-0x84` |
| `0x601924ea` | THM_CALL | `pg` = `0x60192285` | `-0x26a` |
| `0x601924f0` | THM_CALL | `pg_valid` = `0x60192459` | `-0x9c` |
| `0x60192502` | THM_CALL | `pg` = `0x60192285` | `-0x282` |
| `0x60192508` | THM_CALL | `pg_valid` = `0x60192459` | `-0xb4` |
| `0x60192526` | THM_CALL | `OUTLINED_FUNCTION_24` = `0x6019e5ef` | `0xc0c4` |
| `0x6019252e` | THM_CALL | `cfw_param_screen` = `0x6018e52d` | `-0x4006` |
| `0x60192538` | THM_CALL | `pg_valid` = `0x60192459` | `-0xe4` |
| `0x60192596` | THM_JUMP24 | `fw_in_encoder` = `0x600d9e5d` | `-0xb873e` |
| `0x601925a6` | THM_CALL | `fw_in_encoder` = `0x600d9e5d` | `-0xb874e` |
| `0x601925b8` | ABS32 | `fw_millis` = `0x200064c8` | `0x200064c8` |
| `0x601925ca` | THM_CALL | `pg_valid` = `0x60192459` | `-0x176` |
| `0x60192600` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `-0x4198` |
| `0x60192616` | THM_CALL | `cfw_mod_save_data` = `0x60194749` | `0x212e` |
| `0x6019263c` | THM_CALL | `OUTLINED_FUNCTION_81` = `0x6019e80d` | `0xc1cc` |
| `0x6019265a` | THM_CALL | `pk_count` = `0x60192341` | `-0x31e` |
| `0x6019267c` | THM_CALL | `pk_set` = `0x60192769` | `0xe8` |
| `0x601926ca` | THM_CALL | `pk_set` = `0x60192769` | `0x9a` |
| `0x601926d8` | THM_CALL | `OUTLINED_FUNCTION_81` = `0x6019e80d` | `0xc130` |
| `0x601926f6` | THM_CALL | `cfw_mod_track` = `0x601947af` | `0x20b4` |
| `0x6019270a` | THM_CALL | `cfw_mod_touch` = `0x6019477d` | `0x206e` |
| `0x60192722` | THM_JUMP24 | `OUTLINED_FUNCTION_71` = `0x6019e7af` | `0xc088` |
| `0x60192740` | THM_CALL | `pk_get` = `0x601922f3` | `-0x452` |
| `0x60192760` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x60192786` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0x42c2` |
| `0x6019278c` | THM_CALL | `OUTLINED_FUNCTION_24` = `0x6019e5ef` | `0xbe5e` |
| `0x601927d4` | THM_CALL | `fw_fx_saturation` = `0x600ecaad` | `-0xa5d2c` |
| `0x601927e4` | THM_CALL | `fw_fx_preset` = `0x600ec9a9` | `-0xa5e40` |
| `0x601927fa` | THM_JUMP24 | `OUTLINED_FUNCTION_32` = `0x6019e641` | `0xbe42` |
| `0x60192810` | THM_CALL | `pg_valid` = `0x60192459` | `-0x3bc` |
| `0x6019281a` | THM_CALL | `fw_eve_begin` = `0x600a95f9` | `-0xe9226` |
| `0x6019281e` | THM_CALL | `fw_eve_dlstart` = `0x600a9bc5` | `-0xe8c5e` |
| `0x60192858` | THM_CALL | `OUTLINED_FUNCTION_18` = `0x6019e5bd` | `0xbd60` |
| `0x601928de` | THM_CALL | `pk_title` = `0x60193b31` | `0x124e` |
| `0x6019290a` | THM_CALL | `cfw_key_tile` = `0x6018dd35` | `-0x4bda` |
| `0x60192916` | THM_CALL | `pk_title` = `0x60193b31` | `0x1216` |
| `0x6019293c` | THM_CALL | `cfw_key_tile` = `0x6018dd35` | `-0x4c0c` |
| `0x60192948` | THM_CALL | `pk_count` = `0x60192341` | `-0x60c` |
| `0x601929c4` | THM_CALL | `pk_name` = `0x6019236d` | `-0x65c` |
| `0x601929c8` | THM_CALL | `OUTLINED_FUNCTION_11` = `0x6019e56d` | `0xbba0` |
| `0x601929d6` | THM_CALL | `text` = `0x6018eb0f` | `-0x3ecc` |
| `0x60192a06` | THM_CALL | `pk_title` = `0x60193b31` | `0x1126` |
| `0x60192a22` | THM_CALL | `text` = `0x6018eb0f` | `-0x3f18` |
| `0x60192a2a` | THM_CALL | `pk_get` = `0x601922f3` | `-0x73c` |
| `0x60192a32` | THM_CALL | `pk_name` = `0x6019236d` | `-0x6ca` |
| `0x60192a4a` | THM_CALL | `text_f` = `0x6018eab1` | `-0x3f9e` |
| `0x60192a58` | THM_CALL | `OUTLINED_FUNCTION_14` = `0x6019e589` | `0xbb2c` |
| `0x60192a66` | THM_CALL | `text` = `0x6018eb0f` | `-0x3f5c` |
| `0x60192a80` | THM_CALL | `cfw_key_tile` = `0x6018dd35` | `-0x4d50` |
| `0x60192a88` | THM_CALL | `OUTLINED_FUNCTION_36` = `0x6019e667` | `0xbbda` |
| `0x60192ac0` | THM_CALL | `text_f` = `0x6018eab1` | `-0x4014` |
| `0x60192af0` | THM_CALL | `rows` = `0x60193b79` | `0x1084` |
| `0x60192b32` | THM_CALL | `text` = `0x6018eb0f` | `-0x4028` |
| `0x60192b44` | THM_CALL | `OUTLINED_FUNCTION_8` = `0x6019e553` | `0xba0a` |
| `0x60192b54` | THM_CALL | `vu_bar` = `0x60193c15` | `0x10bc` |
| `0x60192b66` | THM_CALL | `vu_bar` = `0x60193c15` | `0x10aa` |
| `0x60192bac` | THM_CALL | `text` = `0x6018eb0f` | `-0x40a2` |
| `0x60192c14` | THM_CALL | `cfw_mod_save_data` = `0x60194749` | `0x1b30` |
| `0x60192c1a` | THM_CALL | `cfw_mod_track` = `0x601947af` | `0x1b90` |
| `0x60192ca2` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x6232` |
| `0x60192ca8` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0x622a` |
| `0x60192cd4` | THM_CALL | `text` = `0x6018eb0f` | `-0x41ca` |
| `0x60192cea` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0x626c` |
| `0x60192cf2` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x6282` |
| `0x60192d12` | THM_CALL | `text_f` = `0x6018eab1` | `-0x4266` |
| `0x60192d20` | THM_CALL | `rows` = `0x60193b79` | `0xe54` |
| `0x60192d74` | THM_CALL | `dl` = `0x6018ea61` | `-0x4318` |
| `0x60192d7c` | THM_CALL | `dl` = `0x6018ea61` | `-0x4320` |
| `0x60192daa` | THM_CALL | `OUTLINED_FUNCTION_64` = `0x6019e76b` | `0xb9bc` |
| `0x60192dcc` | THM_CALL | `cfw_env_gain` = `0x60194a09` | `0x1c38` |
| `0x60192dec` | THM_CALL | `dl` = `0x6018ea61` | `-0x4390` |
| `0x60192df6` | THM_CALL | `OUTLINED_FUNCTION_2` = `0x6019e51f` | `0xb724` |
| `0x60192e00` | THM_CALL | `OUTLINED_FUNCTION_3` = `0x6019e527` | `0xb722` |
| `0x60192e18` | THM_CALL | `OUTLINED_FUNCTION_64` = `0x6019e76b` | `0xb94e` |
| `0x60192e2c` | THM_CALL | `cfw_env_gain` = `0x60194a09` | `0x1bd8` |
| `0x60192e6c` | THM_CALL | `vline` = `0x6018eb25` | `-0x434c` |
| `0x60192eb6` | THM_CALL | `OUTLINED_FUNCTION_3` = `0x6019e527` | `0xb66c` |
| `0x60192eba` | THM_CALL | `fw_eve_end` = `0x600a9619` | `-0xe98a6` |
| `0x60192fc8` | THM_CALL | `dl` = `0x6018ea61` | `-0x456c` |
| `0x60192fd0` | THM_CALL | `dl` = `0x6018ea61` | `-0x4574` |
| `0x60193030` | THM_CALL | `key_rect` = `0x60193d4d` | `0xd18` |
| `0x601930dc` | THM_CALL | `key_rect` = `0x60193d4d` | `0xc6c` |
| `0x601930ea` | THM_CALL | `OUTLINED_FUNCTION_27` = `0x6019e60b` | `0xb51c` |
| `0x60193120` | THM_CALL | `text` = `0x6018eb0f` | `-0x4616` |
| `0x6019319a` | THM_CALL | `dl` = `0x6018ea61` | `-0x473e` |
| `0x601931a2` | THM_CALL | `dl` = `0x6018ea61` | `-0x4746` |
| `0x60193254` | THM_CALL | `OUTLINED_FUNCTION_27` = `0x6019e60b` | `0xb3b2` |
| `0x60193290` | THM_CALL | `text` = `0x6018eb0f` | `-0x4786` |
| `0x601932ba` | THM_CALL | `parse_db10` = `0x601923e5` | `-0xeda` |
| `0x601933d0` | THM_CALL | `OUTLINED_FUNCTION_9` = `0x6019e559` | `0xb184` |
| `0x6019340e` | THM_CALL | `OUTLINED_FUNCTION_72` = `0x6019e7b5` | `0xb3a2` |
| `0x60193414` | THM_CALL | `vline` = `0x6018eb25` | `-0x48f4` |
| `0x6019341a` | THM_CALL | `OUTLINED_FUNCTION_9` = `0x6019e559` | `0xb13a` |
| `0x601934fc` | THM_CALL | `OUTLINED_FUNCTION_9` = `0x6019e559` | `0xb058` |
| `0x60193516` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x6aa6` |
| `0x6019351c` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0x6a9e` |
| `0x60193524` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x6ab4` |
| `0x60193588` | THM_CALL | `OUTLINED_FUNCTION_34` = `0x6019e657` | `0xb0ca` |
| `0x6019358e` | THM_CALL | `OUTLINED_FUNCTION_2` = `0x6019e51f` | `0xaf8c` |
| `0x601935a2` | THM_CALL | `OUTLINED_FUNCTION_56` = `0x6019e729` | `0xb182` |
| `0x601935cc` | THM_CALL | `OUTLINED_FUNCTION_14` = `0x6019e589` | `0xafb8` |
| `0x60193626` | THM_CALL | `vline` = `0x6018eb25` | `-0x4b06` |
| `0x60193642` | THM_CALL | `text` = `0x6018eb0f` | `-0x4b38` |
| `0x60193674` | THM_CALL | `OUTLINED_FUNCTION_9` = `0x6019e559` | `0xaee0` |
| `0x601936c0` | ABS32 | `dl` = `0x6018ea61` | `0x6018ea61` |
| `0x601936c4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f17c` |
| `0x601937f0` | THM_CALL | `dl` = `0x6018ea61` | `-0x4d94` |
| `0x6019384a` | THM_CALL | `dl` = `0x6018ea61` | `-0x4dee` |
| `0x60193858` | ABS32 | `dl` = `0x6018ea61` | `0x6018ea61` |
| `0x6019385c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f17c` |
| `0x6019389c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e94d` |
| `0x601938a0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e974` |
| `0x601938a4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e978` |
| `0x601938a8` | ABS32 | `text` = `0x6018eb0f` | `0x6018eb0f` |
| `0x601938ac` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e982` |
| `0x601938b0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e99b` |
| `0x601938b4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9d2` |
| `0x601938b8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9d4` |
| `0x601938bc` | ABS32 | `[.rodata.draw_master.lab]` = `0x6019f868` | `0x6019f868` |
| `0x601938c0` | ABS32 | `[.rodata.str2.2]` = `0x6019f85c` | `0x6019f85c` |
| `0x601938da` | THM_CALL | `OUTLINED_FUNCTION_2` = `0x6019e51f` | `0xac40` |
| `0x60193918` | THM_CALL | `OUTLINED_FUNCTION_58` = `0x6019e739` | `0xae1c` |
| `0x6019391c` | THM_CALL | `OUTLINED_FUNCTION_18` = `0x6019e5bd` | `0xac9c` |
| `0x60193978` | THM_CALL | `vline` = `0x6018eb25` | `-0x4e58` |
| `0x601939ac` | THM_CALL | `vline` = `0x6018eb25` | `-0x4e8c` |
| `0x601939b2` | THM_CALL | `OUTLINED_FUNCTION_44` = `0x6019e6bd` | `0xad06` |
| `0x601939ba` | THM_CALL | `OUTLINED_FUNCTION_14` = `0x6019e589` | `0xabca` |
| `0x601939c4` | THM_CALL | `OUTLINED_FUNCTION_56` = `0x6019e729` | `0xad60` |
| `0x601939ca` | THM_CALL | `OUTLINED_FUNCTION_11` = `0x6019e56d` | `0xab9e` |
| `0x60193a4e` | THM_CALL | `OUTLINED_FUNCTION_9` = `0x6019e559` | `0xab06` |
| `0x60193a6e` | THM_CALL | `vline` = `0x6018eb25` | `-0x4f4e` |
| `0x60193a74` | THM_CALL | `OUTLINED_FUNCTION_9` = `0x6019e559` | `0xaae0` |
| `0x60193a7c` | THM_CALL | `OUTLINED_FUNCTION_14` = `0x6019e589` | `0xab08` |
| `0x60193a86` | THM_CALL | `OUTLINED_FUNCTION_56` = `0x6019e729` | `0xac9e` |
| `0x60193a8c` | THM_CALL | `OUTLINED_FUNCTION_11` = `0x6019e56d` | `0xaadc` |
| `0x60193aa0` | ABS32 | `dl` = `0x6018ea61` | `0x6018ea61` |
| `0x60193aac` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f17c` |
| `0x60193ac0` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x60193ac4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ea10` |
| `0x60193ac8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ea00` |
| `0x60193acc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec1f` |
| `0x60193ad0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f743` |
| `0x60193ad8` | ABS32 | `[.rodata.draw_filter.gxs]` = `0x6019f8b4` | `0x6019f8b4` |
| `0x60193adc` | ABS32 | `[.rodata.draw_filter.fl]` = `0x6019f8bc` | `0x6019f8bc` |
| `0x60193af4` | ABS32 | `[.rodata.draw_volume.lab]` = `0x6019f89c` | `0x6019f89c` |
| `0x60193af8` | ABS32 | `[.rodata.draw_volume.marks]` = `0x6019f88e` | `0x6019f88e` |
| `0x60193b08` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9d2` |
| `0x60193b0c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9d4` |
| `0x60193b10` | ABS32 | `[.rodata.draw_note.white]` = `0x6019f880` | `0x6019f880` |
| `0x60193b14` | ABS32 | `[.rodata.draw_note.black_after]` = `0x6019f887` | `0x6019f887` |
| `0x60193b20` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5e9` |
| `0x60193b24` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9e0` |
| `0x60193b28` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9d6` |
| `0x60193b2c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9da` |
| `0x60193b60` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eafb` |
| `0x60193b64` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e969` |
| `0x60193b68` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e961` |
| `0x60193b6c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eaf5` |
| `0x60193b70` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f645` |
| `0x60193b74` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f640` |
| `0x60193bbe` | THM_CALL | `text` = `0x6018eb0f` | `-0x50b4` |
| `0x60193bd6` | THM_CALL | `text_f` = `0x6018eab1` | `-0x512a` |
| `0x60193bf6` | THM_CALL | `text` = `0x6018eb0f` | `-0x50ec` |
| `0x60193c0c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9b9` |
| `0x60193c26` | THM_CALL | `dl` = `0x6018ea61` | `-0x51ca` |
| `0x60193c30` | THM_CALL | `dl` = `0x6018ea61` | `-0x51d4` |
| `0x60193cce` | THM_CALL | `OUTLINED_FUNCTION_2` = `0x6019e51f` | `0xa84c` |
| `0x60193d0a` | THM_CALL | `OUTLINED_FUNCTION_72` = `0x6019e7b5` | `0xaaa6` |
| `0x60193d10` | THM_CALL | `vline` = `0x6018eb25` | `-0x51f0` |
| `0x60193d38` | ABS32 | `dl` = `0x6018ea61` | `0x6018ea61` |
| `0x60193d90` | ABS32 | `dl` = `0x6018ea61` | `0x6018ea61` |
| `0x60193da2` | THM_CALL | `col_peek` = `0x60193ead` | `0x106` |
| `0x60193ddc` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0x5918` |
| `0x60193e22` | THM_CALL | `OUTLINED_FUNCTION_35` = `0x6019e65d` | `0xa836` |
| `0x60193e4a` | THM_CALL | `OUTLINED_FUNCTION_15` = `0x6019e593` | `0xa744` |
| `0x60193e62` | THM_CALL | `pool_of` = `0x60193f11` | `0xaa` |
| `0x60193e6e` | THM_CALL | `OUTLINED_FUNCTION_74` = `0x6019e7cb` | `0xa958` |
| `0x60193e92` | THM_CALL | `color_of` = `0x60193f2b` | `0x94` |
| `0x60193ea4` | ABS32 | `fw_step_mode_vt` = `0x60080eb8` | `0x60080eb8` |
| `0x60193ea8` | ABS32 | `[.rodata.led_rgb]` = `0x6019f8c8` | `0x6019f8c8` |
| `0x60193eb4` | THM_CALL | `cfw_pages_colors` = `0x601924b5` | `-0x1a04` |
| `0x60193f1a` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6019e52f` | `0xa610` |
| `0x60193f3c` | THM_CALL | `load` = `0x60193f65` | `0x24` |
| `0x60193f4e` | THM_CALL | `name_eq` = `0x60193ff5` | `0xa2` |
| `0x60193f60` | THM_JUMP24 | `OUTLINED_FUNCTION_6` = `0x6019e53b` | `0xa5d6` |
| `0x60193f88` | THM_CALL | `fw_file_open` = `0x600aa8d1` | `-0xe96bc` |
| `0x60193f94` | THM_CALL | `fw_file_read` = `0x600aa921` | `-0xe9678` |
| `0x60193fb6` | THM_CALL | `fw_file_read` = `0x600aa921` | `-0xe969a` |
| `0x60193fca` | THM_CALL | `fw_file_close` = `0x600aa895` | `-0xe973a` |
| `0x60193fec` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ea20` |
| `0x60194020` | THM_CALL | `cfw_view_state` = `0x6018e615` | `-0x5a10` |
| `0x60194026` | THM_CALL | `col_peek` = `0x60193ead` | `-0x17e` |
| `0x6019402e` | THM_CALL | `cfw_pages_colors` = `0x601924b5` | `-0x1b7e` |
| `0x6019403c` | THM_CALL | `fw_operator_new` = `0x600aab65` | `-0xe94dc` |
| `0x6019406a` | THM_CALL | `load` = `0x60193f65` | `-0x10a` |
| `0x60194078` | THM_CALL | `pool_list` = `0x60194231` | `0x1b4` |
| `0x60194088` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `-0x5c20` |
| `0x601940a0` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `-0x5c38` |
| `0x601940ce` | THM_CALL | `show_slots` = `0x601942fd` | `0x22a` |
| `0x6019415c` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6019e52f` | `0xa3ce` |
| `0x60194192` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `-0x5d2a` |
| `0x601941d0` | THM_CALL | `show_slots` = `0x601942fd` | `0x128` |
| `0x60194220` | THM_JUMP24 | `OUTLINED_FUNCTION_23` = `0x6019e5e9` | `0xa3c4` |
| `0x6019422c` | ABS32 | `cfw_wave_vt` = `0x60190428` | `0x60190428` |
| `0x60194240` | THM_CALL | `OUTLINED_FUNCTION_24` = `0x6019e5ef` | `0xa3aa` |
| `0x60194254` | THM_JUMP24 | `OUTLINED_FUNCTION_42` = `0x6019e6a5` | `0xa44c` |
| `0x6019425a` | THM_CALL | `OUTLINED_FUNCTION_24` = `0x6019e5ef` | `0xa390` |
| `0x60194268` | THM_CALL | `pool_of` = `0x60193f11` | `-0x35c` |
| `0x60194274` | THM_CALL | `OUTLINED_FUNCTION_24` = `0x6019e5ef` | `0xa376` |
| `0x6019427c` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6019e52f` | `0xa2ae` |
| `0x601942a2` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6019e52f` | `0xa288` |
| `0x601942b4` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0x5df0` |
| `0x601942be` | THM_CALL | `cfw_str_is` = `0x6018e515` | `-0x5dae` |
| `0x601942f8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ea34` |
| `0x60194358` | THM_CALL | `col_peek` = `0x60193ead` | `-0x4b0` |
| `0x6019437a` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `-0x5f12` |
| `0x6019439c` | THM_CALL | `pool_list` = `0x60194231` | `-0x170` |
| `0x601943da` | THM_CALL | `OUTLINED_FUNCTION_51` = `0x6019e6f7` | `0xa318` |
| `0x60194406` | THM_CALL | `color_of` = `0x60193f2b` | `-0x4e0` |
| `0x60194452` | THM_CALL | `OUTLINED_FUNCTION_51` = `0x6019e6f7` | `0xa2a0` |
| `0x60194474` | THM_CALL | `fw_file_open` = `0x600aa8d1` | `-0xe9ba8` |
| `0x60194482` | THM_CALL | `fw_file_write` = `0x600aa95d` | `-0xe9b2a` |
| `0x60194496` | THM_CALL | `fw_file_write` = `0x600aa95d` | `-0xe9b3e` |
| `0x6019449c` | THM_CALL | `fw_file_close` = `0x600aa895` | `-0xe9c0c` |
| `0x601944ae` | THM_CALL | `OUTLINED_FUNCTION_51` = `0x6019e6f7` | `0xa244` |
| `0x601944c4` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x601944d0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ea20` |
| `0x601944f4` | THM_CALL | `name_eq` = `0x60193ff5` | `-0x504` |
| `0x6019454c` | THM_CALL | `col_peek` = `0x60193ead` | `-0x6a4` |
| `0x60194556` | THM_CALL | `fw_eve_begin` = `0x600a95f9` | `-0xeaf62` |
| `0x6019455a` | THM_CALL | `fw_eve_dlstart` = `0x600a9bc5` | `-0xea99a` |
| `0x60194564` | THM_CALL | `OUTLINED_FUNCTION_34` = `0x6019e657` | `0xa0ee` |
| `0x6019456a` | THM_CALL | `OUTLINED_FUNCTION_34` = `0x6019e657` | `0xa0e8` |
| `0x60194582` | THM_CALL | `OUTLINED_FUNCTION_74` = `0x6019e7cb` | `0xa244` |
| `0x60194590` | THM_CALL | `pool_list` = `0x60194231` | `-0x364` |
| `0x6019459a` | THM_CALL | `OUTLINED_FUNCTION_3` = `0x6019e527` | `0x9f88` |
| `0x6019459e` | THM_CALL | `fw_eve_end` = `0x600a9619` | `-0xeaf8a` |
| `0x601945c0` | THM_CALL | `dl` = `0x6018ea61` | `-0x5b64` |
| `0x601945c8` | THM_CALL | `dl` = `0x6018ea61` | `-0x5b6c` |
| `0x60194610` | THM_CALL | `color_of` = `0x60193f2b` | `-0x6ea` |
| `0x60194648` | THM_CALL | `OUTLINED_FUNCTION_2` = `0x6019e51f` | `0x9ed2` |
| `0x60194672` | THM_CALL | `text` = `0x6018eb0f` | `-0x5b68` |
| `0x601946c2` | THM_CALL | `OUTLINED_FUNCTION_44` = `0x6019e6bd` | `0x9ff6` |
| `0x60194702` | THM_CALL | `OUTLINED_FUNCTION_44` = `0x6019e6bd` | `0x9fb6` |
| `0x60194714` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x60194724` | ABS32 | `[.rodata.scr_rgb]` = `0x6019f8e8` | `0x6019f8e8` |
| `0x60194728` | ABS32 | `dl` = `0x6018ea61` | `0x6018ea61` |
| `0x60194734` | ABS32 | `[.rodata.col_name]` = `0x6019f910` | `0x6019f910` |
| `0x6019474c` | THM_CALL | `peek` = `0x60194759` | `0x8` |
| `0x60194760` | THM_CALL | `cfw_pages_mod` = `0x601924fd` | `-0x2268` |
| `0x60194780` | THM_CALL | `peek` = `0x60194759` | `-0x2c` |
| `0x60194798` | ABS32 | `fw_millis` = `0x200064c8` | `0x200064c8` |
| `0x601947a0` | THM_CALL | `peek` = `0x60194759` | `-0x4c` |
| `0x601947b2` | THM_CALL | `peek` = `0x60194759` | `-0x5e` |
| `0x6019484a` | THM_CALL | `rnd_of` = `0x60194899` | `0x4a` |
| `0x60194852` | THM_CALL | `rnd_of` = `0x60194899` | `0x42` |
| `0x60194878` | THM_JUMP24 | `rnd_of` = `0x60194899` | `0x1c` |
| `0x6019488e` | THM_JUMP24 | `OUTLINED_FUNCTION_6` = `0x6019e53b` | `0x9ca8` |
| `0x601948c2` | THM_CALL | `peek` = `0x60194759` | `-0x16e` |
| `0x601948ec` | THM_CALL | `target_of` = `0x60194911` | `0x20` |
| `0x60194904` | THM_CALL | `mod_of` = `0x60194961` | `0x58` |
| `0x6019495c` | ABS32 | `[.rodata.tgt]` = `0x6019f938` | `0x6019f938` |
| `0x601949ca` | THM_JUMP24 | `OUTLINED_FUNCTION_71` = `0x6019e7af` | `0x9de0` |
| `0x601949d4` | THM_CALL | `peek` = `0x60194759` | `-0x280` |
| `0x60194aea` | THM_CALL | `peek` = `0x60194759` | `-0x396` |
| `0x60194b12` | THM_CALL | `lfo_advance` = `0x60194db5` | `0x29e` |
| `0x60194b88` | THM_CALL | `target_of` = `0x60194911` | `-0x27c` |
| `0x60194be8` | THM_CALL | `mod_of` = `0x60194961` | `-0x28c` |
| `0x60194c04` | THM_CALL | `fw_tgt_set` = `0x6010dd81` | `-0x86e88` |
| `0x60194c22` | THM_CALL | `fw_tgt_set` = `0x6010dd81` | `-0x86ea6` |
| `0x60194d28` | THM_CALL | `cfw_env_gain` = `0x60194a09` | `-0x324` |
| `0x60194d9a` | THM_JUMP24 | `OUTLINED_FUNCTION_23` = `0x6019e5e9` | `0x984a` |
| `0x60194da0` | ABS32 | `fw_millis` = `0x200064c8` | `0x200064c8` |
| `0x60194dec` | THM_CALL | `cfw_lfo_eval` = `0x601947c5` | `-0x62c` |
| `0x60194e0c` | THM_CALL | `peek` = `0x60194759` | `-0x6b8` |
| `0x60194e96` | THM_CALL | `mod_of` = `0x60194961` | `-0x53a` |
| `0x60194eac` | THM_JUMP24 | `OUTLINED_FUNCTION_42` = `0x6019e6a5` | `0x97f4` |
| `0x60194eb0` | ABS32 | `[.rodata.tgt]` = `0x6019f938` | `0x6019f938` |
| `0x60194ec0` | THM_CALL | `peek` = `0x60194759` | `-0x76c` |
| `0x60194f2e` | THM_JUMP24 | `OUTLINED_FUNCTION_1` = `0x6019e519` | `0x95e6` |
| `0x60194f4c` | THM_CALL | `cfw_voice_heads` = `0x60194eb5` | `-0x9c` |
| `0x60194fb2` | THM_CALL | `vline` = `0x6018eb25` | `-0x6492` |
| `0x60194fbe` | THM_JUMP24 | `OUTLINED_FUNCTION_23` = `0x6019e5e9` | `0x9626` |
| `0x60194fd2` | THM_JUMP24 | `dl` = `0x6018ea61` | `-0x6576` |
| `0x60194fdc` | ABS32 | `dl` = `0x6018ea61` | `0x6018ea61` |
| `0x60194ff4` | THM_CALL | `peek` = `0x60194759` | `-0x8a0` |
| `0x6019501e` | THM_CALL | `cfw_voice_heads` = `0x60194eb5` | `-0x16e` |
| `0x60195042` | THM_JUMP24 | `OUTLINED_FUNCTION_1` = `0x6019e519` | `0x94d2` |
| `0x60195048` | ABS32 | `fw_millis` = `0x200064c8` | `0x200064c8` |
| `0x60195078` | ABS32 | `[.rodata.cst32]` = `0x6019f964` | `0x6019f964` |
| `0x60195094` | THM_CALL | `cfw_pages_mod` = `0x601924fd` | `-0x2b9c` |
| `0x601950b8` | THM_CALL | `fw_operator_new` = `0x600aab65` | `-0xea558` |
| `0x601950da` | THM_CALL | `defaults` = `0x60195869` | `0x78a` |
| `0x601950fc` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0x6c38` |
| `0x6019510e` | THM_CALL | `cfw_ptr_ok` = `0x6018e4c9` | `-0x6c4a` |
| `0x6019512a` | THM_CALL | `OUTLINED_FUNCTION_74` = `0x6019e7cb` | `0x969c` |
| `0x60195130` | THM_CALL | `OUTLINED_FUNCTION_24` = `0x6019e5ef` | `0x94ba` |
| `0x60195184` | THM_CALL | `OUTLINED_FUNCTION_74` = `0x6019e7cb` | `0x9642` |
| `0x601951d0` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6019e52f` | `0x935a` |
| `0x60195236` | THM_CALL | `cfw_lfo_hz` = `0x6019504d` | `-0x1ee` |
| `0x60195260` | THM_CALL | `cfw_edit_lock` = `0x6018ca41` | `-0x8824` |
| `0x60195276` | THM_CALL | `lfo_advance` = `0x60194db5` | `-0x4c6` |
| `0x6019527a` | THM_CALL | `cfw_edit_unlock` = `0x6018ca5d` | `-0x8822` |
| `0x60195280` | THM_CALL | `cfw_mod_ui` = `0x6019479d` | `-0xae8` |
| `0x6019529c` | THM_CALL | `OUTLINED_FUNCTION_28` = `0x6019e615` | `0x9374` |
| `0x601952d8` | THM_CALL | `OUTLINED_FUNCTION_24` = `0x6019e5ef` | `0x9312` |
| `0x601952e8` | THM_CALL | `peek.209` = `0x60197b61` | `0x2874` |
| `0x60195302` | THM_CALL | `OUTLINED_FUNCTION_28` = `0x6019e615` | `0x930e` |
| `0x6019532a` | THM_CALL | `refresh_row` = `0x60197f85` | `0x2c56` |
| `0x60195334` | THM_CALL | `peek.251` = `0x6019abbd` | `0x5884` |
| `0x60195352` | THM_CALL | `OUTLINED_FUNCTION_28` = `0x6019e615` | `0x92be` |
| `0x6019535a` | THM_CALL | `cfw_lfo_close_if_left` = `0x6018e6ad` | `-0x6cb2` |
| `0x601953ba` | THM_CALL | `genesis_audio_retire` = `0x6019a801` | `0x5442` |
| `0x601953e8` | THM_CALL | `OUTLINED_FUNCTION_28` = `0x6019e615` | `0x9228` |
| `0x6019540a` | THM_CALL | `cfw_mod_ui` = `0x6019479d` | `-0xc72` |
| `0x6019542c` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6019e52f` | `0x90fe` |
| `0x60195498` | THM_JUMP24 | `save` = `0x601958ad` | `0x410` |
| `0x601954a2` | THM_CALL | `save` = `0x601958ad` | `0x406` |
| `0x601954c6` | THM_CALL | `defaults` = `0x60195869` | `0x39e` |
| `0x601954de` | THM_CALL | `file_path` = `0x601958f5` | `0x412` |
| `0x601954ec` | THM_CALL | `fw_file_open` = `0x600aa8d1` | `-0xeac20` |
| `0x60195500` | THM_CALL | `fw_file_read` = `0x600aa921` | `-0xeabe4` |
| `0x601955a2` | THM_CALL | `cfw_pts` = `0x6018dffd` | `-0x75aa` |
| `0x601955b8` | THM_CALL | `cfw_lfo_close_if_left` = `0x6018e6ad` | `-0x6f10` |
| `0x601955c6` | THM_CALL | `cfw_mod_ui` = `0x6019479d` | `-0xe2e` |
| `0x601955e6` | THM_CALL | `track_sample` = `0x60197be1` | `0x25f6` |
| `0x601955f4` | THM_CALL | `wanted` = `0x60197c71` | `0x2678` |
| `0x60195604` | THM_CALL | `plan` = `0x60197c89` | `0x2680` |
| `0x60195658` | THM_CALL | `copy` = `0x6019592d` | `0x2d0` |
| `0x6019565e` | THM_CALL | `fw_file_close` = `0x600aa895` | `-0xeadce` |
| `0x60195662` | THM_CALL | `cfw_edit_lock` = `0x6018ca41` | `-0x8c26` |
| `0x6019566c` | THM_CALL | `copy` = `0x6019592d` | `0x2bc` |
| `0x60195670` | THM_CALL | `cfw_edit_unlock` = `0x6018ca5d` | `-0x8c18` |
| `0x60195682` | THM_JUMP24 | `OUTLINED_FUNCTION_23` = `0x6019e5e9` | `0x8f62` |
| `0x60195702` | THM_CALL | `refresh_row` = `0x60197f85` | `0x287e` |
| `0x60195714` | THM_CALL | `cfw_lfo_close_if_left` = `0x6018e6ad` | `-0x706c` |
| `0x60195722` | THM_CALL | `cfw_mod_ui` = `0x6019479d` | `-0xf8a` |
| `0x60195740` | THM_CALL | `OUTLINED_FUNCTION_10` = `0x6019e55f` | `0x8e1a` |
| `0x6019574c` | THM_CALL | `do_generate` = `0x6019adfd` | `0x56ac` |
| `0x6019576a` | THM_CALL | `say.257` = `0x6019c30d` | `0x6b9e` |
| `0x6019578a` | THM_CALL | `OUTLINED_FUNCTION_10` = `0x6019e55f` | `0x8dd0` |
| `0x60195790` | THM_CALL | `cfw_mod_track` = `0x601947af` | `-0xfe6` |
| `0x601957a4` | THM_CALL | `refresh_row` = `0x60197f85` | `0x27dc` |
| `0x6019580a` | THM_CALL | `cfw_heads_key` = `0x60194fe9` | `-0x826` |
| `0x60195834` | THM_CALL | `OUTLINED_FUNCTION_10` = `0x6019e55f` | `0x8d26` |
| `0x6019583c` | ABS32 | `fw_millis` = `0x200064c8` | `0x200064c8` |
| `0x60195840` | ABS32 | `fw_inst_vt_sample` = `0x600892e4` | `0x600892e4` |
| `0x60195844` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x60195848` | ABS32 | `[.rodata.div_beats]` = `0x6019f984` | `0x6019f984` |
| `0x60195858` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f15d` |
| `0x6019585c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f16c` |
| `0x60195860` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f17c` |
| `0x601958cc` | THM_CALL | `file_path` = `0x601958f5` | `0x24` |
| `0x601958d6` | THM_CALL | `fw_file_open` = `0x600aa8d1` | `-0xeb00a` |
| `0x601958e6` | THM_CALL | `fw_file_write` = `0x600aa95d` | `-0xeaf8e` |
| `0x601958ec` | THM_CALL | `fw_file_close` = `0x600aa895` | `-0xeb05c` |
| `0x601958fe` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x8e8e` |
| `0x60195928` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ea79` |
| `0x60195948` | THM_CALL | `cfw_mod_ui` = `0x6019479d` | `-0x11b0` |
| `0x60195972` | THM_CALL | `cfw_mod_ui` = `0x6019479d` | `-0x11da` |
| `0x60195978` | THM_CALL | `cfw_mod_save_data` = `0x60194749` | `-0x1234` |
| `0x601959a2` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `-0x753a` |
| `0x601959aa` | THM_CALL | `peek.251` = `0x6019abbd` | `0x520e` |
| `0x601959d0` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `-0x7568` |
| `0x60195a34` | THM_CALL | `OUTLINED_FUNCTION_49` = `0x6019e6eb` | `0x8cb2` |
| `0x60195a40` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `-0x75d8` |
| `0x60195a4a` | THM_CALL | `peek.209` = `0x60197b61` | `0x2112` |
| `0x60195a50` | THM_CALL | `cfw_pts` = `0x6018dffd` | `-0x7a58` |
| `0x60195a90` | THM_CALL | `cfw_view_alive` = `0x6018e46d` | `-0x7628` |
| `0x60195b46` | THM_CALL | `say.211` = `0x60197b85` | `0x203a` |
| `0x60195be6` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6019e52f` | `0x8944` |
| `0x60195c40` | THM_CALL | `step_valid` = `0x60197b91` | `0x1f4c` |
| `0x60195ca4` | THM_CALL | `track_sample` = `0x60197be1` | `0x1f38` |
| `0x60195cce` | THM_CALL | `valid` = `0x60197c53` | `0x1f80` |
| `0x60195cfc` | THM_CALL | `cfw_pts_zoom` = `0x6018e08f` | `-0x7c72` |
| `0x60195d54` | THM_CALL | `OUTLINED_FUNCTION_49` = `0x6019e6eb` | `0x8992` |
| `0x60195d6a` | THM_CALL | `OUTLINED_FUNCTION_73` = `0x6019e7c3` | `0x8a54` |
| `0x60195d84` | THM_CALL | `next_param` = `0x6019ce51` | `0x70c8` |
| `0x60195d88` | THM_CALL | `OUTLINED_FUNCTION_40` = `0x6019e68d` | `0x8900` |
| `0x60195dc0` | THM_CALL | `matrix_knob` = `0x60196949` | `0xb84` |
| `0x60195e92` | THM_CALL | `OUTLINED_FUNCTION_63` = `0x6019e765` | `0x88ce` |
| `0x60195eac` | THM_CALL | `OUTLINED_FUNCTION_73` = `0x6019e7c3` | `0x8912` |
| `0x60195ed2` | THM_CALL | `set_amt` = `0x60196981` | `0xaaa` |
| `0x60195f00` | THM_CALL | `OUTLINED_FUNCTION_49` = `0x6019e6eb` | `0x87e6` |
| `0x60195f14` | THM_CALL | `cfw_pts_span` = `0x6018e041` | `-0x7ed8` |
| `0x60195f42` | THM_CALL | `edit_cell` = `0x60196a09` | `0xac2` |
| `0x60195f46` | THM_CALL | `cfw_mod_touch` = `0x6019477d` | `-0x17ce` |
| `0x60195f9a` | THM_CALL | `set_amt` = `0x60196981` | `0x9e2` |
| `0x60195fba` | THM_CALL | `OUTLINED_FUNCTION_63` = `0x6019e765` | `0x87a6` |
| `0x6019603a` | THM_CALL | `invalidate` = `0x6019acc5` | `0x4c86` |
| `0x60196040` | THM_CALL | `refresh_track` = `0x6019ad99` | `0x4d54` |
| `0x60196058` | THM_CALL | `say.257` = `0x6019c30d` | `0x62b0` |
| `0x601960d0` | THM_CALL | `OUTLINED_FUNCTION_40` = `0x6019e68d` | `0x85b8` |
| `0x60196148` | THM_CALL | `OUTLINED_FUNCTION_73` = `0x6019e7c3` | `0x8676` |
| `0x6019615e` | THM_CALL | `next_param` = `0x6019ce51` | `0x6cee` |
| `0x6019616e` | THM_CALL | `cfw_pts_span` = `0x6018e041` | `-0x8132` |
| `0x6019617e` | THM_CALL | `cfw_pts_move` = `0x6018e07f` | `-0x8104` |
| `0x60196194` | THM_CALL | `cfw_pts_toggle` = `0x6018e0d3` | `-0x80c6` |
| `0x601961d8` | THM_CALL | `OUTLINED_FUNCTION_13` = `0x6019e57f` | `0x83a2` |
| `0x60196216` | THM_CALL | `OUTLINED_FUNCTION_49` = `0x6019e6eb` | `0x84d0` |
| `0x60196278` | THM_CALL | `OUTLINED_FUNCTION_63` = `0x6019e765` | `0x84e8` |
| `0x601962aa` | THM_CALL | `OUTLINED_FUNCTION_81` = `0x6019e80d` | `0x855e` |
| `0x601962e2` | THM_JUMP24 | `OUTLINED_FUNCTION_5` = `0x6019e535` | `0x824e` |
| `0x60196318` | THM_CALL | `OUTLINED_FUNCTION_40` = `0x6019e68d` | `0x8370` |
| `0x6019632c` | THM_CALL | `OUTLINED_FUNCTION_40` = `0x6019e68d` | `0x835c` |
| `0x60196332` | THM_CALL | `OUTLINED_FUNCTION_73` = `0x6019e7c3` | `0x848c` |
| `0x6019633e` | THM_CALL | `cfw_pts_delete_near` = `0x6018e13b` | `-0x8208` |
| `0x60196386` | THM_CALL | `cfw_pts` = `0x6018dffd` | `-0x838e` |
| `0x6019639a` | THM_CALL | `track_sample` = `0x60197be1` | `0x1842` |
| `0x601963a6` | THM_CALL | `wanted` = `0x60197c71` | `0x18c6` |
| `0x601963bc` | THM_CALL | `plan` = `0x60197c89` | `0x18c8` |
| `0x601963d0` | THM_CALL | `OUTLINED_FUNCTION_13` = `0x6019e57f` | `0x81aa` |
| `0x601963da` | THM_CALL | `OUTLINED_FUNCTION_13` = `0x6019e57f` | `0x81a0` |
| `0x60196462` | THM_CALL | `do_apply` = `0x6019c9e9` | `0x6582` |
| `0x60196476` | THM_CALL | `seed_step` = `0x6019cf55` | `0x6ada` |
| `0x60196482` | THM_CALL | `fw_menu_back` = `0x60105085` | `-0x91402` |
| `0x6019649e` | THM_CALL | `bind_lab` = `0x6019c5bf` | `0x611c` |
| `0x601964a2` | THM_CALL | `OUTLINED_FUNCTION_40` = `0x6019e68d` | `0x81e6` |
| `0x601964b6` | THM_CALL | `OUTLINED_FUNCTION_13` = `0x6019e57f` | `0x80c4` |
| `0x601964fe` | THM_CALL | `first_track` = `0x601969af` | `0x4ac` |
| `0x60196534` | THM_CALL | `add_amt` = `0x601969c5` | `0x48c` |
| `0x60196550` | THM_CALL | `OUTLINED_FUNCTION_73` = `0x6019e7c3` | `0x826e` |
| `0x60196576` | THM_CALL | `OUTLINED_FUNCTION_40` = `0x6019e68d` | `0x8112` |
| `0x6019657c` | THM_CALL | `do_generate` = `0x6019adfd` | `0x487c` |
| `0x60196590` | THM_CALL | `adjust` = `0x6019cfd5` | `0x6a40` |
| `0x601965ae` | THM_CALL | `cfw_pts_keep_visible` = `0x6018e04d` | `-0x8566` |
| `0x601965d8` | THM_CALL | `set_amt` = `0x60196981` | `0x3a4` |
| `0x601965f0` | THM_CALL | `OUTLINED_FUNCTION_63` = `0x6019e765` | `0x8170` |
| `0x6019660e` | THM_CALL | `do_apply` = `0x6019c9e9` | `0x63d6` |
| `0x60196620` | THM_CALL | `step_valid` = `0x60197b91` | `0x156c` |
| `0x60196652` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x9be2` |
| `0x6019665a` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0x9bdc` |
| `0x6019666a` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x9bfa` |
| `0x60196672` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0x9c02` |
| `0x6019667a` | THM_CALL | `fw_f_mkdir` = `0x600bf491` | `-0xd71ee` |
| `0x60196680` | THM_CALL | `fw_f_mkdir` = `0x600bf491` | `-0xd71f4` |
| `0x60196742` | THM_CALL | `OUTLINED_FUNCTION_70` = `0x6019e7a7` | `0x8060` |
| `0x6019675e` | THM_CALL | `write_wav` = `0x60190b0d` | `-0x5c56` |
| `0x6019678c` | THM_CALL | `place` = `0x60197d21` | `0x1590` |
| `0x601967a2` | THM_CALL | `fw_pool_add_folder` = `0x600ca259` | `-0xcc54e` |
| `0x601967aa` | THM_CALL | `fw_pool_find_folder` = `0x600ca3b5` | `-0xcc3fa` |
| `0x601967c0` | THM_CALL | `fw_import_files` = `0x600ccea1` | `-0xc9924` |
| `0x601967f4` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x60196864` | THM_CALL | `fw_toast_show` = `0x600d99c1` | `-0xbcea8` |
| `0x60196874` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f17d` |
| `0x60196878` | ABS32 | `[.rodata.counts]` = `0x6019fcc8` | `0x6019fcc8` |
| `0x6019687c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e839` |
| `0x60196880` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e834` |
| `0x60196884` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e83c` |
| `0x60196888` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e846` |
| `0x6019688c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e854` |
| `0x60196890` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e86a` |
| `0x60196894` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e883` |
| `0x60196898` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e898` |
| `0x6019689c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e84f` |
| `0x601968a0` | ABS32 | `cfw_put_str` = `0x6018ca75` | `0x6018ca75` |
| `0x601968a4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f227` |
| `0x601968a8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e822` |
| `0x601968ac` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f0b0` |
| `0x601968b0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ef81` |
| `0x601968b4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f19d` |
| `0x601968b8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f17c` |
| `0x601968bc` | ABS32 | `fw_millis` = `0x200064c8` | `0x200064c8` |
| `0x601968c0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f1c1` |
| `0x601968c4` | ABS32 | `[.rodata.lab_name]` = `0x6019fdbc` | `0x6019fdbc` |
| `0x601968c8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f1af` |
| `0x601968cc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f187` |
| `0x601968d0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f196` |
| `0x601968d4` | ABS32 | `[.rodata.knob_target.map]` = `0x6019fa00` | `0x6019fa00` |
| `0x601968d8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eaae` |
| `0x601968dc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eaa6` |
| `0x601968e0` | ABS32 | `[.rodata.tgt_name]` = `0x6019f9c8` | `0x6019f9c8` |
| `0x601968e4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ea91` |
| `0x601968e8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ea8b` |
| `0x601968ec` | ABS32 | `[.rodata.matrix_cell]` = `0x6019f9b4` | `0x6019f9b4` |
| `0x60196936` | THM_CALL | `OUTLINED_FUNCTION_12` = `0x6019e575` | `0x7c3a` |
| `0x60196964` | THM_CALL | `edit_cell` = `0x60196a09` | `0xa0` |
| `0x6019696c` | THM_JUMP24 | `cfw_mod_touch` = `0x6019477d` | `-0x21f4` |
| `0x60196978` | THM_JUMP24 | `add_amt` = `0x601969c5` | `0x48` |
| `0x6019697c` | ABS32 | `[.rodata.matrix_cell]` = `0x6019f9b4` | `0x6019f9b4` |
| `0x601969aa` | THM_JUMP24 | `cfw_mod_touch` = `0x6019477d` | `-0x2232` |
| `0x60196a02` | THM_JUMP24 | `cfw_mod_touch` = `0x6019477d` | `-0x228a` |
| `0x60196a4c` | ABS32 | `[.rodata.edit_cell.top]` = `0x6019fa23` | `0x6019fa23` |
| `0x60196a50` | ABS32 | `[.rodata.edit_cell.off]` = `0x6019fa1e` | `0x6019fa1e` |
| `0x60196a5e` | THM_CALL | `cfw_mod_ui` = `0x6019479d` | `-0x22c6` |
| `0x60196a86` | THM_CALL | `peek.251` = `0x6019abbd` | `0x4132` |
| `0x60196afc` | THM_CALL | `peek.209` = `0x60197b61` | `0x1060` |
| `0x60196b5e` | THM_CALL | `OUTLINED_FUNCTION_24` = `0x6019e5ef` | `0x7a8c` |
| `0x60196b9e` | THM_CALL | `OUTLINED_FUNCTION_45` = `0x6019e6c3` | `0x7b20` |
| `0x60196bc2` | THM_CALL | `OUTLINED_FUNCTION_45` = `0x6019e6c3` | `0x7afc` |
| `0x60196bd4` | THM_CALL | `OUTLINED_FUNCTION_60` = `0x6019e749` | `0x7b70` |
| `0x60196bec` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x60196bf4` | ABS32 | `[.rodata.led_off]` = `0x6019fcd6` | `0x6019fcd6` |
| `0x60196bf8` | ABS32 | `[.rodata.led_lit]` = `0x6019fcd3` | `0x6019fcd3` |
| `0x60196bfc` | ABS32 | `[.rodata.led_blue]` = `0x6019f9c3` | `0x6019f9c3` |
| `0x60196c00` | ABS32 | `[.rodata.led_on]` = `0x6019fddc` | `0x6019fddc` |
| `0x60196c04` | ABS32 | `[.rodata.led_off.297]` = `0x6019fddf` | `0x6019fddf` |
| `0x60196c12` | THM_CALL | `cfw_mod_ui` = `0x6019479d` | `-0x247a` |
| `0x60196c18` | THM_CALL | `cfw_mod_save_data` = `0x60194749` | `-0x24d4` |
| `0x60196c22` | THM_CALL | `fw_eve_begin` = `0x600a95f9` | `-0xed62e` |
| `0x60196c26` | THM_CALL | `fw_eve_dlstart` = `0x600a9bc5` | `-0xed066` |
| `0x60196c5a` | THM_CALL | `OUTLINED_FUNCTION_18` = `0x6019e5bd` | `0x795e` |
| `0x60196c98` | THM_CALL | `first_track` = `0x601969af` | `-0x2ee` |
| `0x60196caa` | THM_CALL | `cfw_key_tile` = `0x6018dd35` | `-0x8f7a` |
| `0x60196cb4` | THM_CALL | `OUTLINED_FUNCTION_26` = `0x6019e603` | `0x794a` |
| `0x60196ce0` | THM_CALL | `OUTLINED_FUNCTION_56` = `0x6019e729` | `0x7a44` |
| `0x60196cea` | THM_CALL | `focus_name` = `0x601975d5` | `0x8e6` |
| `0x60196cfc` | THM_CALL | `text` = `0x6018eb0f` | `-0x81f2` |
| `0x60196d16` | THM_CALL | `track_boxes` = `0x6019763d` | `0x922` |
| `0x60196d44` | THM_CALL | `peek` = `0x60194759` | `-0x25f0` |
| `0x60196d84` | THM_CALL | `cfw_key_tile` = `0x6018dd35` | `-0x9054` |
| `0x60196d8e` | THM_CALL | `OUTLINED_FUNCTION_26` = `0x6019e603` | `0x7870` |
| `0x60196dae` | THM_CALL | `peek` = `0x60194759` | `-0x265a` |
| `0x60196eb6` | THM_CALL | `card` = `0x601976ed` | `0x832` |
| `0x60196ef6` | THM_CALL | `card` = `0x601976ed` | `0x7f2` |
| `0x60196f2e` | THM_CALL | `text` = `0x6018eb0f` | `-0x8424` |
| `0x60196f50` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xa4e0` |
| `0x60196f7a` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xa4fc` |
| `0x60196f84` | THM_CALL | `put_hz` = `0x60197751` | `0x7c8` |
| `0x60196fe0` | THM_CALL | `text` = `0x6018eb0f` | `-0x84d6` |
| `0x60197024` | THM_CALL | `OUTLINED_FUNCTION_19` = `0x6019e5c5` | `0x759c` |
| `0x60197030` | THM_CALL | `OUTLINED_FUNCTION_19` = `0x6019e5c5` | `0x7590` |
| `0x60197056` | THM_CALL | `OUTLINED_FUNCTION_19` = `0x6019e5c5` | `0x756a` |
| `0x6019706c` | THM_CALL | `OUTLINED_FUNCTION_19` = `0x6019e5c5` | `0x7554` |
| `0x60197072` | THM_CALL | `OUTLINED_FUNCTION_9` = `0x6019e559` | `0x74e2` |
| `0x601970a6` | THM_CALL | `OUTLINED_FUNCTION_19` = `0x6019e5c5` | `0x751a` |
| `0x601970ac` | THM_CALL | `OUTLINED_FUNCTION_2` = `0x6019e51f` | `0x746e` |
| `0x601970d2` | THM_CALL | `card` = `0x601976ed` | `0x616` |
| `0x6019716c` | THM_CALL | `vline` = `0x6018eb25` | `-0x864c` |
| `0x60197172` | THM_CALL | `OUTLINED_FUNCTION_44` = `0x6019e6bd` | `0x7546` |
| `0x60197190` | THM_CALL | `dl` = `0x6018ea61` | `-0x8734` |
| `0x601971b6` | THM_CALL | `cfw_lfo_eval` = `0x601947c5` | `-0x29f6` |
| `0x601971d0` | THM_CALL | `dl` = `0x6018ea61` | `-0x8774` |
| `0x601971e4` | THM_CALL | `OUTLINED_FUNCTION_2` = `0x6019e51f` | `0x7336` |
| `0x60197202` | THM_CALL | `cfw_lfo_eval` = `0x601947c5` | `-0x2a42` |
| `0x60197262` | THM_CALL | `OUTLINED_FUNCTION_18` = `0x6019e5bd` | `0x7356` |
| `0x6019728e` | THM_CALL | `OUTLINED_FUNCTION_18` = `0x6019e5bd` | `0x732a` |
| `0x6019729c` | THM_CALL | `first_track` = `0x601969af` | `-0x8f2` |
| `0x60197302` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xa892` |
| `0x60197308` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xa898` |
| `0x60197326` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xa8a8` |
| `0x60197336` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xa8b8` |
| `0x6019734e` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xa8de` |
| `0x6019738e` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xa91e` |
| `0x601973b4` | THM_CALL | `OUTLINED_FUNCTION_8` = `0x6019e553` | `0x719a` |
| `0x601973cc` | THM_CALL | `text` = `0x6018eb0f` | `-0x88c2` |
| `0x60197444` | THM_CALL | `card` = `0x601976ed` | `0x2a4` |
| `0x60197470` | THM_CALL | `OUTLINED_FUNCTION_8` = `0x6019e553` | `0x70de` |
| `0x601974ac` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xaa2e` |
| `0x601974d6` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xaa66` |
| `0x601974f6` | THM_CALL | `text` = `0x6018eb0f` | `-0x89ec` |
| `0x60197504` | THM_CALL | `put_hz` = `0x60197751` | `0x248` |
| `0x60197512` | THM_CALL | `focus_name` = `0x601975d5` | `0xbe` |
| `0x60197524` | THM_CALL | `OUTLINED_FUNCTION_8` = `0x6019e553` | `0x702a` |
| `0x6019753c` | THM_CALL | `track_boxes` = `0x6019763d` | `0xfc` |
| `0x60197542` | THM_CALL | `OUTLINED_FUNCTION_3` = `0x6019e527` | `0x6fe0` |
| `0x60197546` | THM_CALL | `fw_eve_end` = `0x600a9619` | `-0xedf32` |
| `0x60197554` | ABS32 | `dl` = `0x6018ea61` | `0x6018ea61` |
| `0x6019755c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb2d` |
| `0x60197560` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb27` |
| `0x60197564` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ebba` |
| `0x60197584` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ebc5` |
| `0x60197588` | ABS32 | `[.rodata.tgt_name]` = `0x6019f9c8` | `0x6019f9c8` |
| `0x6019758c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ebbe` |
| `0x60197590` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ebc1` |
| `0x60197594` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ebf1` |
| `0x60197598` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ebf9` |
| `0x6019759c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ebd9` |
| `0x601975a4` | ABS32 | `[.rodata.cell_name]` = `0x6019fa94` | `0x6019fa94` |
| `0x601975a8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec28` |
| `0x601975ac` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec22` |
| `0x601975b0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec1f` |
| `0x601975b4` | ABS32 | `[.rodata.shape_name]` = `0x6019faa8` | `0x6019faa8` |
| `0x601975b8` | ABS32 | `[.rodata.div_name]` = `0x6019fa64` | `0x6019fa64` |
| `0x601975bc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec1b` |
| `0x601975c0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec37` |
| `0x601975c4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec2d` |
| `0x601975c8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb33` |
| `0x601975cc` | ABS32 | `[.rodata.matrix_cell]` = `0x6019f9b4` | `0x6019f9b4` |
| `0x601975d0` | ABS32 | `[.rodata.matrix_name]` = `0x6019fa28` | `0x6019fa28` |
| `0x60197604` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xab86` |
| `0x6019760a` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xab9a` |
| `0x60197614` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xaba4` |
| `0x6019761c` | THM_CALL | `first_track` = `0x601969af` | `-0xc72` |
| `0x60197624` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xaba6` |
| `0x60197630` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f196` |
| `0x60197634` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb44` |
| `0x60197638` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb39` |
| `0x601976b0` | THM_CALL | `card` = `0x601976ed` | `0x38` |
| `0x601976d8` | THM_CALL | `card` = `0x601976ed` | `0x10` |
| `0x601976e6` | THM_JUMP24 | `OUTLINED_FUNCTION_23` = `0x6019e5e9` | `0x6efe` |
| `0x60197726` | THM_CALL | `OUTLINED_FUNCTION_29` = `0x6019e61d` | `0x6ef2` |
| `0x60197732` | THM_CALL | `OUTLINED_FUNCTION_29` = `0x6019e61d` | `0x6ee6` |
| `0x60197748` | ABS32 | `dl` = `0x6018ea61` | `0x6018ea61` |
| `0x60197758` | THM_CALL | `cfw_lfo_hz` = `0x6019504d` | `-0x2710` |
| `0x60197778` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xacfa` |
| `0x60197786` | THM_CALL | `OUTLINED_FUNCTION_41` = `0x6019e693` | `0x6f08` |
| `0x601977c8` | THM_CALL | `ui` = `0x60197815` | `0x48` |
| `0x601977d8` | THM_CALL | `fw_operator_new` = `0x600aab65` | `-0xecc78` |
| `0x601977e6` | THM_CALL | `fw_menu_submenu_init` = `0x600e9d75` | `-0xada76` |
| `0x601977ec` | THM_CALL | `fw_operator_new` = `0x600aab65` | `-0xecc8c` |
| `0x601977f8` | THM_CALL | `fw_menu_submenu_init` = `0x600e9d75` | `-0xada88` |
| `0x601977fe` | THM_JUMP24 | `OUTLINED_FUNCTION_46` = `0x6019e6d3` | `0x6ed0` |
| `0x60197804` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec6a` |
| `0x60197808` | ABS32 | `build_load` = `0x60197861` | `0x60197861` |
| `0x6019780c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec76` |
| `0x60197810` | ABS32 | `build_save` = `0x601978d1` | `0x601978d1` |
| `0x60197818` | THM_CALL | `pg` = `0x60192285` | `-0x5598` |
| `0x60197838` | THM_CALL | `fw_operator_new` = `0x600aab65` | `-0xeccd8` |
| `0x6019786a` | THM_CALL | `ui` = `0x60197815` | `-0x5a` |
| `0x60197872` | THM_CALL | `store_load` = `0x60197911` | `0x9a` |
| `0x60197890` | THM_CALL | `user_name` = `0x60197979` | `0xe4` |
| `0x60197894` | THM_CALL | `OUTLINED_FUNCTION_47` = `0x6019e6d9` | `0x6e40` |
| `0x601978ba` | THM_CALL | `add_row` = `0x60197a65` | `0x1a6` |
| `0x601978c4` | THM_JUMP24 | `OUTLINED_FUNCTION_32` = `0x6019e641` | `0x6d78` |
| `0x601978c8` | ABS32 | `inv_load` = `0x60197aa9` | `0x60197aa9` |
| `0x601978cc` | ABS32 | `[.rodata.cc_factory]` = `0x6019fac4` | `0x6019fac4` |
| `0x601978da` | THM_CALL | `ui` = `0x60197815` | `-0xca` |
| `0x601978e2` | THM_CALL | `store_load` = `0x60197911` | `0x2a` |
| `0x601978f8` | THM_CALL | `user_name` = `0x60197979` | `0x7c` |
| `0x601978fc` | THM_CALL | `OUTLINED_FUNCTION_47` = `0x6019e6d9` | `0x6dd8` |
| `0x60197906` | THM_JUMP24 | `OUTLINED_FUNCTION_32` = `0x6019e641` | `0x6d36` |
| `0x6019790c` | ABS32 | `inv_save` = `0x6019799d` | `0x6019799d` |
| `0x60197936` | THM_CALL | `fw_file_open` = `0x600aa8d1` | `-0xed06a` |
| `0x60197944` | THM_CALL | `fw_file_read` = `0x600aa921` | `-0xed028` |
| `0x60197968` | THM_CALL | `fw_file_close` = `0x600aa895` | `-0xed0d8` |
| `0x60197970` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec82` |
| `0x60197986` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xaf16` |
| `0x6019798c` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xaf0e` |
| `0x60197998` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec92` |
| `0x601979a8` | THM_CALL | `ui` = `0x60197815` | `-0x198` |
| `0x60197a08` | THM_CALL | `fw_file_open` = `0x600aa8d1` | `-0xed13c` |
| `0x60197a16` | THM_CALL | `fw_file_write` = `0x600aa95d` | `-0xed0be` |
| `0x60197a1c` | THM_CALL | `fw_file_close` = `0x600aa895` | `-0xed18c` |
| `0x60197a26` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xafb6` |
| `0x60197a30` | THM_CALL | `user_name` = `0x60197979` | `-0xbc` |
| `0x60197a3a` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xafca` |
| `0x60197a48` | THM_CALL | `OUTLINED_FUNCTION_12` = `0x6019e575` | `0x6b28` |
| `0x60197a4c` | THM_CALL | `OUTLINED_FUNCTION_66` = `0x6019e77f` | `0x6d2e` |
| `0x60197a52` | THM_JUMP24 | `OUTLINED_FUNCTION_32` = `0x6019e641` | `0x6bea` |
| `0x60197a5c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec82` |
| `0x60197a60` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ef77` |
| `0x60197a80` | THM_CALL | `fw_operator_new` = `0x600aab65` | `-0xecf20` |
| `0x60197a8e` | THM_CALL | `fw_menu_action_init` = `0x600e7861` | `-0xb0232` |
| `0x60197aa4` | ABS32 | `fw_fn_manager_word` = `0x600e44cd` | `0x600e44cd` |
| `0x60197ab2` | THM_CALL | `ui` = `0x60197815` | `-0x2a2` |
| `0x60197b18` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xb0a8` |
| `0x60197b46` | THM_CALL | `OUTLINED_FUNCTION_12` = `0x6019e575` | `0x6a2a` |
| `0x60197b4a` | THM_CALL | `OUTLINED_FUNCTION_66` = `0x6019e77f` | `0x6c30` |
| `0x60197b58` | ABS32 | `[.rodata.cc_factory]` = `0x6019fac4` | `0x6019fac4` |
| `0x60197b5c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec98` |
| `0x60197b68` | THM_CALL | `cfw_pages_slicer` = `0x601924cd` | `-0x56a0` |
| `0x60197b8c` | THM_JUMP24 | `fw_toast_show` = `0x600d99c1` | `-0xbe1d0` |
| `0x60197ba8` | THM_CALL | `valid` = `0x60197c53` | `0xa6` |
| `0x60197bb8` | THM_JUMP24 | `OUTLINED_FUNCTION_6` = `0x6019e53b` | `0x697e` |
| `0x60197c12` | THM_CALL | `OUTLINED_FUNCTION_67` = `0x6019e789` | `0x6b72` |
| `0x60197c16` | THM_CALL | `OUTLINED_FUNCTION_35` = `0x6019e65d` | `0x6a42` |
| `0x60197c24` | THM_CALL | `OUTLINED_FUNCTION_15` = `0x6019e593` | `0x696a` |
| `0x60197c40` | THM_CALL | `cfw_sample_get` = `0x6018dbc9` | `-0xa07c` |
| `0x60197c4e` | THM_JUMP24 | `OUTLINED_FUNCTION_50` = `0x6019e6f1` | `0x6a9e` |
| `0x60197c5c` | THM_CALL | `cfw_sample_get` = `0x6018dbc9` | `-0xa098` |
| `0x60197c84` | ABS32 | `[.rodata.counts]` = `0x6019fcc8` | `0x6019fcc8` |
| `0x60197c9c` | THM_CALL | `track_len` = `0x60197bbd` | `-0xe4` |
| `0x60197cb8` | THM_CALL | `OUTLINED_FUNCTION_67` = `0x6019e789` | `0x6acc` |
| `0x60197cee` | THM_CALL | `cut_pos` = `0x60197e9d` | `0x1aa` |
| `0x60197d1c` | THM_JUMP24 | `OUTLINED_FUNCTION_50` = `0x6019e6f1` | `0x69d0` |
| `0x60197d3a` | THM_CALL | `plan` = `0x60197c89` | `-0xb6` |
| `0x60197d46` | THM_CALL | `track_len` = `0x60197bbd` | `-0x18e` |
| `0x60197d84` | THM_CALL | `cfw_edit_begin` = `0x6018cf1d` | `-0xae6c` |
| `0x60197d96` | THM_CALL | `OUTLINED_FUNCTION_67` = `0x6019e789` | `0x69ee` |
| `0x60197dbe` | THM_CALL | `fw_step_toggle` = `0x600de6f1` | `-0xb96d2` |
| `0x60197de0` | THM_CALL | `cfw_step_at` = `0x6018cdd9` | `-0xb00c` |
| `0x60197de6` | THM_CALL | `cfw_edit_lock` = `0x6018ca41` | `-0xb3aa` |
| `0x60197e1c` | THM_CALL | `cut_pos` = `0x60197e9d` | `0x7c` |
| `0x60197e40` | THM_CALL | `cut_pos` = `0x60197e9d` | `0x58` |
| `0x60197e4c` | THM_CALL | `cfw_edit_unlock` = `0x6018ca5d` | `-0xb3f4` |
| `0x60197e56` | THM_CALL | `cfw_refresh_pads` = `0x6018cf3d` | `-0xaf1e` |
| `0x60197e66` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xb3e8` |
| `0x60197e6c` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xb3fc` |
| `0x60197e76` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xb3f8` |
| `0x60197e82` | THM_CALL | `say.211` = `0x60197b85` | `-0x302` |
| `0x60197e94` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f102` |
| `0x60197e98` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f108` |
| `0x60197ed8` | THM_CALL | `cfw_pages_slicer` = `0x601924cd` | `-0x5a10` |
| `0x60197ef0` | THM_CALL | `fw_operator_new` = `0x600aab65` | `-0xed390` |
| `0x60197f32` | THM_CALL | `cfw_pts` = `0x6018dffd` | `-0x9f3a` |
| `0x60197f46` | THM_CALL | `cfw_mod_track` = `0x601947af` | `-0x379c` |
| `0x60197f7a` | THM_JUMP24 | `OUTLINED_FUNCTION_32` = `0x6019e641` | `0x66c2` |
| `0x60197f9a` | THM_JUMP24 | `OUTLINED_FUNCTION_46` = `0x6019e6d3` | `0x6734` |
| `0x60197fbe` | THM_CALL | `peek.209` = `0x60197b61` | `-0x462` |
| `0x60197fc4` | THM_CALL | `cfw_pts` = `0x6018dffd` | `-0x9fcc` |
| `0x60197fe2` | THM_CALL | `fw_eve_begin` = `0x600a95f9` | `-0xee9ee` |
| `0x60197fe6` | THM_CALL | `fw_eve_dlstart` = `0x600a9bc5` | `-0xee426` |
| `0x60197ff2` | THM_CALL | `dl` = `0x6018ea61` | `-0x9596` |
| `0x60197ffa` | THM_CALL | `dl` = `0x6018ea61` | `-0x959e` |
| `0x60198010` | THM_CALL | `box` = `0x60198741` | `0x72c` |
| `0x60198020` | THM_CALL | `OUTLINED_FUNCTION_3` = `0x6019e527` | `0x6502` |
| `0x60198024` | THM_CALL | `fw_eve_end` = `0x600a9619` | `-0xeea10` |
| `0x6019804c` | THM_CALL | `track_sample` = `0x60197be1` | `-0x470` |
| `0x6019805c` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xb5ec` |
| `0x60198066` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xb5e8` |
| `0x6019807c` | THM_CALL | `OUTLINED_FUNCTION_68` = `0x6019e78f` | `0x670e` |
| `0x60198084` | THM_CALL | `OUTLINED_FUNCTION_36` = `0x6019e667` | `0x65de` |
| `0x601980a2` | THM_CALL | `step_valid` = `0x60197b91` | `-0x516` |
| `0x601980be` | THM_CALL | `wanted` = `0x60197c71` | `-0x452` |
| `0x601980d6` | THM_CALL | `text` = `0x6018eb0f` | `-0x95cc` |
| `0x601980dc` | THM_CALL | `OUTLINED_FUNCTION_14` = `0x6019e589` | `0x64a8` |
| `0x601980ea` | THM_CALL | `text` = `0x6018eb0f` | `-0x95e0` |
| `0x60198104` | THM_CALL | `cfw_pts_span` = `0x6018e041` | `-0xa0c8` |
| `0x60198124` | THM_CALL | `cut_pos` = `0x60197e9d` | `-0x28c` |
| `0x60198134` | THM_CALL | `cut_pos` = `0x60197e9d` | `-0x29c` |
| `0x6019814e` | THM_CALL | `OUTLINED_FUNCTION_39` = `0x6019e681` | `0x652e` |
| `0x60198164` | THM_CALL | `OUTLINED_FUNCTION_39` = `0x6019e681` | `0x6518` |
| `0x60198170` | THM_CALL | `box` = `0x60198741` | `0x5cc` |
| `0x60198188` | THM_CALL | `cfw_axis` = `0x6018dcc5` | `-0xa4c8` |
| `0x60198192` | THM_CALL | `OUTLINED_FUNCTION_9` = `0x6019e559` | `0x63c2` |
| `0x601981b0` | THM_CALL | `OUTLINED_FUNCTION_70` = `0x6019e7a7` | `0x65f2` |
| `0x601981c2` | THM_CALL | `OUTLINED_FUNCTION_70` = `0x6019e7a7` | `0x65e0` |
| `0x601981d4` | THM_CALL | `cfw_draw_wave` = `0x6018df01` | `-0xa2d8` |
| `0x601981da` | THM_CALL | `OUTLINED_FUNCTION_9` = `0x6019e559` | `0x637a` |
| `0x60198204` | THM_CALL | `cut_pos` = `0x60197e9d` | `-0x36c` |
| `0x6019821a` | THM_CALL | `OUTLINED_FUNCTION_39` = `0x6019e681` | `0x6462` |
| `0x60198224` | THM_CALL | `vline` = `0x6018eb25` | `-0x9704` |
| `0x6019824a` | THM_CALL | `OUTLINED_FUNCTION_57` = `0x6019e72f` | `0x64e0` |
| `0x60198268` | THM_CALL | `cfw_draw_heads` = `0x60194f39` | `-0x3334` |
| `0x6019827c` | THM_CALL | `cfw_pts_span` = `0x6018e041` | `-0xa240` |
| `0x60198292` | THM_CALL | `OUTLINED_FUNCTION_61` = `0x6019e753` | `0x64bc` |
| `0x601982ac` | THM_CALL | `cfw_key_tile` = `0x6018dd35` | `-0xa57c` |
| `0x601982b6` | THM_CALL | `OUTLINED_FUNCTION_26` = `0x6019e603` | `0x6348` |
| `0x601982fe` | THM_CALL | `vline` = `0x6018eb25` | `-0x97de` |
| `0x60198304` | THM_CALL | `OUTLINED_FUNCTION_57` = `0x6019e72f` | `0x6426` |
| `0x60198314` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xb896` |
| `0x6019832a` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xb8ba` |
| `0x60198340` | THM_CALL | `text_f` = `0x6018eab1` | `-0x9894` |
| `0x60198360` | THM_CALL | `OUTLINED_FUNCTION_70` = `0x6019e7a7` | `0x6442` |
| `0x60198368` | THM_CALL | `OUTLINED_FUNCTION_69` = `0x6019e799` | `0x642c` |
| `0x6019837e` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xb900` |
| `0x60198398` | THM_CALL | `OUTLINED_FUNCTION_41` = `0x6019e693` | `0x62f6` |
| `0x601983ba` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xb94a` |
| `0x601983d8` | THM_CALL | `text` = `0x6018eb0f` | `-0x98ce` |
| `0x601983e8` | THM_CALL | `OUTLINED_FUNCTION_8` = `0x6019e553` | `0x6166` |
| `0x601983fa` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xb98a` |
| `0x60198402` | THM_CALL | `OUTLINED_FUNCTION_31` = `0x6019e637` | `0x6230` |
| `0x60198442` | THM_CALL | `cfw_sample_get` = `0x6018dbc9` | `-0xa87e` |
| `0x60198464` | THM_CALL | `box` = `0x60198741` | `0x2d8` |
| `0x60198478` | THM_CALL | `text` = `0x6018eb0f` | `-0x996e` |
| `0x60198482` | THM_CALL | `step_valid` = `0x60197b91` | `-0x8f6` |
| `0x60198496` | THM_CALL | `OUTLINED_FUNCTION_68` = `0x6019e78f` | `0x62f4` |
| `0x6019849c` | THM_CALL | `OUTLINED_FUNCTION_36` = `0x6019e667` | `0x61c6` |
| `0x601984ca` | THM_CALL | `text_f` = `0x6018eab1` | `-0x9a1e` |
| `0x601984fa` | THM_CALL | `OUTLINED_FUNCTION_61` = `0x6019e753` | `0x6254` |
| `0x6019850a` | THM_CALL | `cfw_key_tile` = `0x6018dd35` | `-0xa7da` |
| `0x60198512` | THM_CALL | `OUTLINED_FUNCTION_26` = `0x6019e603` | `0x60ec` |
| `0x6019851c` | THM_CALL | `track_len` = `0x60197bbd` | `-0x964` |
| `0x60198572` | THM_CALL | `box` = `0x60198741` | `0x1ca` |
| `0x6019858e` | THM_CALL | `plan` = `0x60197c89` | `-0x90a` |
| `0x601985ac` | THM_CALL | `cfw_put_uint` = `0x6018ca83` | `-0xbb2e` |
| `0x601985ba` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xbb4a` |
| `0x601985c6` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xbb56` |
| `0x601985e4` | THM_CALL | `text_f` = `0x6018eab1` | `-0x9b38` |
| `0x601985f6` | THM_CALL | `OUTLINED_FUNCTION_14` = `0x6019e589` | `0x5f8e` |
| `0x60198600` | THM_CALL | `text` = `0x6018eb0f` | `-0x9af6` |
| `0x60198606` | THM_CALL | `OUTLINED_FUNCTION_61` = `0x6019e753` | `0x6148` |
| `0x60198628` | THM_CALL | `OUTLINED_FUNCTION_8` = `0x6019e553` | `0x5f26` |
| `0x60198684` | THM_CALL | `text` = `0x6018eb0f` | `-0x9b7a` |
| `0x60198696` | THM_CALL | `cfw_put_str` = `0x6018ca75` | `-0xbc26` |
| `0x6019869c` | THM_CALL | `OUTLINED_FUNCTION_31` = `0x6019e637` | `0x5f96` |
| `0x601986b6` | THM_CALL | `text` = `0x6018eb0f` | `-0x9bac` |
| `0x601986c0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f196` |
| `0x601986c8` | ABS32 | `dl` = `0x6018ea61` | `0x6018ea61` |
| `0x601986cc` | ABS32 | `cfw_ram` = `0x20002700` | `0x20002700` |
| `0x601986d0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f05d` |
| `0x601986d4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f723` |
| `0x601986d8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019efc6` |
| `0x601986e4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f033` |
| `0x601986e8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f02b` |
| `0x601986ec` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f064` |
| `0x601986f0` | ABS32 | `[.rodata.layout_name]` = `0x6019fcdc` | `0x6019fcdc` |
| `0x601986f4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f089` |
| `0x601986f8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f0b0` |
| `0x601986fc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f0c7` |
| `0x60198700` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f06d` |
| `0x60198704` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f0e6` |
| `0x60198708` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f05b` |
| `0x6019870c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f01f` |
| `0x60198710` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f019` |
| `0x60198714` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f026` |
| `0x60198718` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f11a` |
| `0x6019871c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f03a` |
| `0x60198720` | ABS32 | `text` = `0x6018eb0f` | `0x6018eb0f` |
| `0x60198724` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019efcd` |
| `0x60198728` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019efdb` |
| `0x6019872c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eff6` |
| `0x60198730` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f17c` |
| `0x60198734` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ef94` |
| `0x60198738` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019efa6` |
| `0x60198796` | THM_CALL | `OUTLINED_FUNCTION_58` = `0x6019e739` | `0x5f9e` |
| `0x601987ac` | ABS32 | `dl` = `0x6018ea61` | `0x6018ea61` |
| `0x601988d6` | THM_CALL | `__aeabi_memcpy` = `0x6019a737` | `0x1e5c` |
| `0x60198a26` | THM_CALL | `gen_rng_bound` = `0x601989db` | `-0x50` |
| `0x60198a4c` | ABS32 | `[.rodata.SCALES]` = `0x6019fce8` | `0x6019fce8` |
| `0x60198ab4` | ABS32 | `[.rodata.SCALES]` = `0x6019fce8` | `0x6019fce8` |
| `0x60198ad4` | THM_CALL | `gen_scale_degree_count` = `0x60198a31` | `-0xa8` |
| `0x60198b1a` | THM_JUMP24 | `OUTLINED_FUNCTION_6` = `0x6019e53b` | `0x5a1c` |
| `0x60198b20` | ABS32 | `[.rodata.SCALES]` = `0x6019fce8` | `0x6019fce8` |
| `0x60198b66` | THM_CALL | `gen_scale_contains` = `0x60198a51` | `-0x11a` |
| `0x60198b98` | THM_JUMP24 | `OUTLINED_FUNCTION_50` = `0x6019e6f1` | `0x5b54` |
| `0x60198bac` | THM_CALL | `gen_scale_degree_to_midi` = `0x60198ab9` | `-0xf8` |
| `0x60198bde` | THM_CALL | `interval_from` = `0x60198c37` | `0x54` |
| `0x60198bea` | THM_CALL | `interval_from` = `0x60198c37` | `0x48` |
| `0x60198c26` | THM_JUMP24 | `OUTLINED_FUNCTION_6` = `0x6019e53b` | `0x5910` |
| `0x60198c48` | THM_CALL | `degree_midi` = `0x60198b9d` | `-0xb0` |
| `0x60198c56` | THM_CALL | `degree_midi` = `0x60198b9d` | `-0xbe` |
| `0x60198c98` | THM_JUMP24 | `OUTLINED_FUNCTION_1` = `0x6019e519` | `0x587c` |
| `0x60198ccc` | THM_CALL | `OUTLINED_FUNCTION_59` = `0x6019e743` | `0x5a72` |
| `0x60198ce6` | THM_JUMP24 | `OUTLINED_FUNCTION_1` = `0x6019e519` | `0x582e` |
| `0x60198daa` | THM_CALL | `emit_from_pitches` = `0x60198dbb` | `0xc` |
| `0x60198db0` | ABS32 | `choose_uniform` = `0x60198db5` | `0x60198db5` |
| `0x60198db6` | THM_JUMP24 | `gen_rng_bound` = `0x601989db` | `-0x3e0` |
| `0x60198dce` | THM_CALL | `check_melody_cfg` = `0x60198eb5` | `0xe2` |
| `0x60198dda` | THM_JUMP24 | `OUTLINED_FUNCTION_5` = `0x6019e535` | `0x5756` |
| `0x60198dec` | THM_CALL | `gen_scale_contains` = `0x60198a51` | `-0x3a0` |
| `0x60198e72` | THM_CALL | `gen_rng_range` = `0x60198a13` | `-0x464` |
| `0x60198e9a` | THM_CALL | `gen_buf_push` = `0x601987c7` | `-0x6d8` |
| `0x60198f32` | THM_CALL | `gen_rng_bound` = `0x601989db` | `-0x55c` |
| `0x60198f74` | THM_JUMP24 | `gen_rng_bound` = `0x601989db` | `-0x59e` |
| `0x60198f7e` | THM_CALL | `gen_rng_bound` = `0x601989db` | `-0x5a8` |
| `0x60198f8c` | THM_JUMP24 | `OUTLINED_FUNCTION_1` = `0x6019e519` | `0x5588` |
| `0x60198fa0` | THM_CALL | `check_melody_cfg` = `0x60198eb5` | `-0xf0` |
| `0x60198fc4` | THM_CALL | `emit_from_pitches` = `0x60198dbb` | `-0x20e` |
| `0x60198fca` | THM_JUMP24 | `OUTLINED_FUNCTION_6` = `0x6019e53b` | `0x556c` |
| `0x60198fd0` | ABS32 | `choose_walk` = `0x60198f0b` | `0x60198f0b` |
| `0x60198ff0` | THM_JUMP24 | `OUTLINED_FUNCTION_5` = `0x6019e535` | `0x5540` |
| `0x601991de` | THM_CALL | `gen_rng_bound` = `0x601989db` | `-0x808` |
| `0x6019925a` | THM_CALL | `gen_buf_push` = `0x601987c7` | `-0xa98` |
| `0x601993a4` | THM_JUMP24 | `gen_buf_sort` = `0x6019881b` | `-0xb8e` |
| `0x60199446` | THM_JUMP24 | `OUTLINED_FUNCTION_1` = `0x6019e519` | `0x50ce` |
| `0x60199452` | THM_JUMP24 | `gen_buf_sort` = `0x6019881b` | `-0xc3c` |
| `0x60199488` | THM_CALL | `gen_rng_range` = `0x60198a13` | `-0xa7a` |
| `0x601994aa` | THM_JUMP24 | `OUTLINED_FUNCTION_50` = `0x6019e6f1` | `0x5242` |
| `0x601994c8` | THM_CALL | `check_cfg` = `0x6019952d` | `0x60` |
| `0x601994d8` | THM_CALL | `copy_pod` = `0x601995f1` | `0x114` |
| `0x60199514` | THM_CALL | `draw_cell` = `0x601995ff` | `0xe6` |
| `0x60199528` | THM_JUMP24 | `OUTLINED_FUNCTION_1` = `0x6019e519` | `0x4fec` |
| `0x601995de` | THM_CALL | `span_count` = `0x60199677` | `0x94` |
| `0x60199614` | THM_CALL | `OUTLINED_FUNCTION_59` = `0x6019e743` | `0x512a` |
| `0x60199630` | THM_CALL | `span_count` = `0x60199677` | `0x42` |
| `0x6019963a` | THM_CALL | `gen_rng_bound` = `0x601989db` | `-0xc64` |
| `0x6019965c` | THM_CALL | `gen_scale_contains` = `0x60198a51` | `-0xc10` |
| `0x60199672` | THM_JUMP24 | `OUTLINED_FUNCTION_71` = `0x6019e7af` | `0x5138` |
| `0x60199692` | THM_CALL | `gen_scale_contains` = `0x60198a51` | `-0xc46` |
| `0x601996e8` | THM_JUMP24 | `OUTLINED_FUNCTION_71` = `0x6019e7af` | `0x50c2` |
| `0x6019970e` | THM_CALL | `gen_scale_degree_count` = `0x60198a31` | `-0xce2` |
| `0x60199720` | THM_CALL | `gen_scale_degree_to_midi` = `0x60198ab9` | `-0xc6c` |
| `0x60199750` | THM_CALL | `gen_scale_degree_count` = `0x60198a31` | `-0xd24` |
| `0x6019978e` | THM_CALL | `pitch_of` = `0x601997f5` | `0x62` |
| `0x601997a6` | THM_CALL | `pitch_of` = `0x601997f5` | `0x4a` |
| `0x601997be` | THM_CALL | `pitch_of` = `0x601997f5` | `0x32` |
| `0x601997d6` | THM_CALL | `pitch_of` = `0x601997f5` | `0x1a` |
| `0x601997f0` | THM_JUMP24 | `OUTLINED_FUNCTION_5` = `0x6019e535` | `0x4d40` |
| `0x6019984c` | THM_CALL | `degree_of` = `0x601996d3` | `-0x17e` |
| `0x6019988a` | THM_JUMP24 | `OUTLINED_FUNCTION_42` = `0x6019e6a5` | `0x4e16` |
| `0x601999a4` | THM_CALL | `gen_buf_validate` = `0x60198905` | `-0x10a4` |
| `0x601999e6` | THM_JUMP24 | `OUTLINED_FUNCTION_50` = `0x6019e6f1` | `0x4d06` |
| `0x60199a00` | THM_CALL | `cfw_step_at` = `0x6018cdd9` | `-0xcc2c` |
| `0x60199a46` | THM_CALL | `genesis_midi_validate_track` = `0x601999eb` | `-0x60` |
| `0x60199a90` | THM_CALL | `genesis_midi_validate_track` = `0x601999eb` | `-0xaa` |
| `0x60199a9c` | THM_JUMP24 | `OUTLINED_FUNCTION_1` = `0x6019e519` | `0x4a78` |
| `0x60199aa0` | THM_JUMP24 | `OUTLINED_FUNCTION_38` = `0x6019e67b` | `0x4bd6` |
| `0x60199aa8` | THM_CALL | `genesis_midi_pattern_length` = `0x60199a3f` | `-0x6e` |
| `0x60199aba` | THM_CALL | `cfw_step_at` = `0x6018cdd9` | `-0xcce6` |
| `0x60199ac2` | THM_CALL | `OUTLINED_FUNCTION_35` = `0x6019e65d` | `0x4b96` |
| `0x60199ae8` | THM_CALL | `OUTLINED_FUNCTION_15` = `0x6019e593` | `0x4aa6` |
| `0x60199b00` | THM_CALL | `OUTLINED_FUNCTION_15` = `0x6019e593` | `0x4a8e` |
| `0x60199b18` | THM_CALL | `OUTLINED_FUNCTION_15` = `0x6019e593` | `0x4a76` |
| `0x60199b30` | THM_CALL | `OUTLINED_FUNCTION_15` = `0x6019e593` | `0x4a5e` |
| `0x60199b78` | THM_CALL | `udiv32` = `0x60199b9b` | `0x1e` |
| `0x60199b8e` | THM_JUMP24 | `OUTLINED_FUNCTION_38` = `0x6019e67b` | `0x4ae8` |
| `0x60199b96` | THM_JUMP24 | `OUTLINED_FUNCTION_6` = `0x6019e53b` | `0x49a0` |
| `0x60199bdc` | THM_JUMP24 | `OUTLINED_FUNCTION_38` = `0x6019e67b` | `0x4a9a` |
| `0x60199bf0` | THM_CALL | `udiv32` = `0x60199b9b` | `-0x5a` |
| `0x60199c3e` | THM_JUMP24 | `OUTLINED_FUNCTION_5` = `0x6019e535` | `0x48f2` |
| `0x60199c42` | THM_JUMP24 | `OUTLINED_FUNCTION_38` = `0x6019e67b` | `0x4a34` |
| `0x60199c4e` | THM_CALL | `genesis_midi_validate_track` = `0x601999eb` | `-0x268` |
| `0x60199c5e` | THM_CALL | `genesis_midi_pattern_length` = `0x60199a3f` | `-0x224` |
| `0x60199cc6` | THM_CALL | `map_event` = `0x60199d19` | `0x4e` |
| `0x60199d04` | THM_CALL | `gen_buf_validate` = `0x60198905` | `-0x1404` |
| `0x60199d2e` | THM_CALL | `genesis_midi_ticks_to_step` = `0x60199b65` | `-0x1ce` |
| `0x60199d3a` | THM_CALL | `genesis_midi_ticks_to_dur` = `0x60199bc5` | `-0x17a` |
| `0x60199d46` | THM_JUMP24 | `OUTLINED_FUNCTION_1` = `0x6019e519` | `0x47ce` |
| `0x60199d86` | THM_JUMP24 | `cfw_edit_begin` = `0x6018cf1d` | `-0xce6e` |
| `0x60199d8c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f1d0` |
| `0x60199d9e` | THM_CALL | `genesis_midi_validate_track` = `0x601999eb` | `-0x3b8` |
| `0x60199da8` | THM_JUMP24 | `OUTLINED_FUNCTION_1` = `0x6019e519` | `0x476c` |
| `0x60199db0` | THM_CALL | `genesis_midi_pattern_length` = `0x60199a3f` | `-0x376` |
| `0x60199dc2` | THM_CALL | `cfw_step_at` = `0x6018cdd9` | `-0xcfee` |
| `0x60199dcc` | THM_CALL | `cfw_edit_lock` = `0x6018ca41` | `-0xd390` |
| `0x60199de6` | THM_CALL | `fw_step_toggle` = `0x600de6f1` | `-0xbb6fa` |
| `0x60199dea` | THM_CALL | `cfw_edit_unlock` = `0x6018ca5d` | `-0xd392` |
| `0x60199e02` | THM_JUMP24 | `cfw_refresh_pads` = `0x6018cf3d` | `-0xceca` |
| `0x60199e24` | THM_CALL | `genesis_midi_validate_track` = `0x601999eb` | `-0x43e` |
| `0x60199e4a` | THM_CALL | `genesis_midi_pattern_length` = `0x60199a3f` | `-0x410` |
| `0x60199e6c` | THM_CALL | `genesis_midi_begin` = `0x60199d79` | `-0xf8` |
| `0x60199ed2` | THM_CALL | `cfw_step_at` = `0x6018cdd9` | `-0xd0fe` |
| `0x60199ee2` | THM_CALL | `cfw_edit_lock` = `0x6018ca41` | `-0xd4a6` |
| `0x60199efa` | THM_CALL | `fw_step_toggle` = `0x600de6f1` | `-0xbb80e` |
| `0x60199f22` | THM_CALL | `genesis_midi_remove` = `0x60199d91` | `-0x196` |
| `0x60199f3e` | THM_CALL | `param_unlock` = `0x6019a065` | `0x122` |
| `0x60199f58` | THM_CALL | `param_unlock` = `0x6019a065` | `0x108` |
| `0x60199f72` | THM_CALL | `param_unlock` = `0x6019a065` | `0xee` |
| `0x60199f82` | THM_CALL | `genesis_midi_validate_track` = `0x601999eb` | `-0x59c` |
| `0x60199f92` | THM_CALL | `genesis_midi_pattern_length` = `0x60199a3f` | `-0x558` |
| `0x60199fb4` | THM_CALL | `cfw_step_at` = `0x6018cdd9` | `-0xd1e0` |
| `0x60199fc2` | THM_CALL | `cfw_edit_lock` = `0x6018ca41` | `-0xd586` |
| `0x60199fda` | THM_CALL | `fw_step_toggle` = `0x600de6f1` | `-0xbb8ee` |
| `0x6019a00a` | THM_CALL | `cfw_edit_unlock` = `0x6018ca5d` | `-0xd5b2` |
| `0x6019a034` | THM_CALL | `chord_store` = `0x6019a08f` | `0x56` |
| `0x6019a044` | THM_JUMP24 | `OUTLINED_FUNCTION_5` = `0x6019e535` | `0x44ec` |
| `0x6019a04a` | THM_CALL | `genesis_midi_commit` = `0x60199dff` | `-0x250` |
| `0x6019a060` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f139` |
| `0x6019a06a` | THM_CALL | `cfw_step_at` = `0x6018cdd9` | `-0xd296` |
| `0x6019a072` | THM_CALL | `cfw_edit_lock` = `0x6018ca41` | `-0xd636` |
| `0x6019a080` | THM_CALL | `cfw_edit_unlock` = `0x6018ca5d` | `-0xd628` |
| `0x6019a0a6` | THM_CALL | `cfw_step_at` = `0x6018cdd9` | `-0xd2d2` |
| `0x6019a0ae` | THM_CALL | `cfw_edit_lock` = `0x6018ca41` | `-0xd672` |
| `0x6019a0da` | THM_CALL | `cfw_edit_unlock` = `0x6018ca5d` | `-0xd682` |
| `0x6019a0e0` | THM_JUMP24 | `OUTLINED_FUNCTION_6` = `0x6019e53b` | `0x4456` |
| `0x6019a110` | THM_CALL | `genesis_midi_validate_events` = `0x60199c09` | `-0x50c` |
| `0x6019a11a` | THM_JUMP24 | `OUTLINED_FUNCTION_5` = `0x6019e535` | `0x4416` |
| `0x6019a13c` | THM_CALL | `genesis_midi_pattern_length` = `0x60199a3f` | `-0x702` |
| `0x6019a160` | THM_CALL | `map_event` = `0x60199d19` | `-0x44c` |
| `0x6019a1b4` | THM_CALL | `genesis_midi_read_step` = `0x60199a7d` | `-0x73c` |
| `0x6019a1c2` | THM_CALL | `OUTLINED_FUNCTION_16` = `0x6019e599` | `0x43d2` |
| `0x6019a222` | THM_CALL | `genesis_midi_read_step` = `0x60199a7d` | `-0x7aa` |
| `0x6019a262` | THM_CALL | `genesis_midi_validate_track` = `0x601999eb` | `-0x87c` |
| `0x6019a272` | THM_CALL | `genesis_midi_pattern_length` = `0x60199a3f` | `-0x838` |
| `0x6019a2ba` | THM_CALL | `OUTLINED_FUNCTION_80` = `0x6019e807` | `0x4548` |
| `0x6019a2da` | THM_CALL | `genesis_midi_begin` = `0x60199d79` | `-0x566` |
| `0x6019a2fe` | THM_CALL | `OUTLINED_FUNCTION_16` = `0x6019e599` | `0x4296` |
| `0x6019a326` | THM_CALL | `genesis_midi_remove` = `0x60199d91` | `-0x59a` |
| `0x6019a354` | THM_CALL | `chord_store` = `0x6019a08f` | `-0x2ca` |
| `0x6019a3b6` | THM_CALL | `map_event` = `0x60199d19` | `-0x6a2` |
| `0x6019a3d2` | THM_CALL | `cfw_step_at` = `0x6018cdd9` | `-0xd5fe` |
| `0x6019a3de` | THM_CALL | `cfw_edit_lock` = `0x6018ca41` | `-0xd9a2` |
| `0x6019a3f8` | THM_CALL | `fw_step_toggle` = `0x600de6f1` | `-0xbbd0c` |
| `0x6019a436` | THM_CALL | `cfw_edit_unlock` = `0x6018ca5d` | `-0xd9de` |
| `0x6019a444` | THM_CALL | `chord_store` = `0x6019a08f` | `-0x3ba` |
| `0x6019a474` | THM_CALL | `OUTLINED_FUNCTION_81` = `0x6019e80d` | `0x4394` |
| `0x6019a484` | THM_CALL | `cfw_edit_unlock` = `0x6018ca5d` | `-0xda2c` |
| `0x6019a494` | THM_CALL | `genesis_midi_restore` = `0x60199e09` | `-0x690` |
| `0x6019a4bc` | THM_CALL | `OUTLINED_FUNCTION_16` = `0x6019e599` | `0x40d8` |
| `0x6019a4ca` | THM_CALL | `genesis_midi_read_step` = `0x60199a7d` | `-0xa52` |
| `0x6019a524` | THM_CALL | `map_event` = `0x60199d19` | `-0x810` |
| `0x6019a5d0` | THM_CALL | `genesis_midi_commit` = `0x60199dff` | `-0x7d6` |
| `0x6019a5dc` | THM_CALL | `genesis_midi_commit` = `0x60199dff` | `-0x7e2` |
| `0x6019a5e8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f1d0` |
| `0x6019a618` | THM_CALL | `map_event` = `0x60199d19` | `-0x904` |
| `0x6019a652` | THM_JUMP24 | `OUTLINED_FUNCTION_5` = `0x6019e535` | `0x3ede` |
| `0x6019a6aa` | THM_CALL | `genesis_midi_pattern_length` = `0x60199a3f` | `-0xc70` |
| `0x6019a6c6` | THM_CALL | `genesis_midi_validate_events` = `0x60199c09` | `-0xac2` |
| `0x6019a6f8` | THM_CALL | `map_event` = `0x60199d19` | `-0x9e4` |
| `0x6019a732` | THM_JUMP24 | `OUTLINED_FUNCTION_5` = `0x6019e535` | `0x3dfe` |
| `0x6019a79e` | THM_JUMP24 | `OUTLINED_FUNCTION_6` = `0x6019e53b` | `0x3d98` |
| `0x6019a7a8` | ABS32 | `fw_malloc_free_list` = `0x20039b54` | `0x20039b54` |
| `0x6019a7ac` | ABS32 | `fw_heap_lo` = `0x2003b264` | `0x2003b264` |
| `0x6019a7b0` | ABS32 | `fw_heap_hi` = `0x2005ca64` | `0x2005ca64` |
| `0x6019a7c8` | THM_CALL | `genesis_heap_fits` = `0x6019a74d` | `-0x80` |
| `0x6019a7d4` | THM_CALL | `fw_malloc_r` = `0x60150bf5` | `-0x49be4` |
| `0x6019a7fc` | ABS32 | `fw_impure_ptr` = `0x200015e8` | `0x200015e8` |
| `0x6019a864` | THM_CALL | `OUTLINED_FUNCTION_62` = `0x6019e75b` | `0x3ef2` |
| `0x6019a872` | THM_CALL | `OUTLINED_FUNCTION_62` = `0x6019e75b` | `0x3ee4` |
| `0x6019a8c6` | THM_CALL | `genesis_audio_retire` = `0x6019a801` | `-0xca` |
| `0x6019a908` | THM_CALL | `genesis_heap_fits` = `0x6019a74d` | `-0x1c0` |
| `0x6019a916` | THM_CALL | `fw_file_open` = `0x600aa8d1` | `-0xf004a` |
| `0x6019a928` | THM_CALL | `fw_file_read` = `0x600aa921` | `-0xf000c` |
| `0x6019a93c` | THM_CALL | `fw_file_read` = `0x600aa921` | `-0xf0020` |
| `0x6019a944` | THM_CALL | `fw_file_close` = `0x600aa895` | `-0xf00b4` |
| `0x6019a9dc` | THM_CALL | `fw_file_close` = `0x600aa895` | `-0xf014c` |
| `0x6019a9e4` | THM_JUMP24 | `OUTLINED_FUNCTION_5` = `0x6019e535` | `0x3b4c` |
| `0x6019aa7c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f148` |
| `0x6019aaa2` | THM_CALL | `OUTLINED_FUNCTION_62` = `0x6019e75b` | `0x3cb4` |
| `0x6019aaac` | THM_CALL | `OUTLINED_FUNCTION_62` = `0x6019e75b` | `0x3caa` |
| `0x6019aaec` | THM_JUMP24 | `genesis_audio_load` = `0x6019a8a9` | `-0x248` |
| `0x6019aafa` | THM_CALL | `genesis_audio_retire` = `0x6019a801` | `-0x2fe` |
| `0x6019ab4c` | THM_JUMP24 | `OUTLINED_FUNCTION_6` = `0x6019e53b` | `0x39ea` |
| `0x6019aba6` | THM_CALL | `peek.251` = `0x6019abbd` | `0x12` |
| `0x6019abc4` | THM_CALL | `cfw_pages_genesis` = `0x601924e5` | `-0x86e4` |
| `0x6019abe6` | THM_CALL | `state` = `0x6019ac01` | `0x16` |
| `0x6019abfa` | THM_JUMP24 | `invalidate` = `0x6019acc5` | `0xc6` |
| `0x6019ac0a` | THM_CALL | `cfw_pages_genesis` = `0x601924e5` | `-0x872a` |
| `0x6019ac22` | THM_CALL | `fw_operator_new` = `0x600aab65` | `-0xf00c2` |
| `0x6019aca4` | THM_JUMP24 | `OUTLINED_FUNCTION_6` = `0x6019e53b` | `0x3892` |
| `0x6019ad06` | THM_CALL | `state` = `0x6019ac01` | `-0x10a` |
| `0x6019ad3e` | THM_CALL | `refresh_track` = `0x6019ad99` | `0x56` |
| `0x6019ad4e` | THM_CALL | `refresh_track` = `0x6019ad99` | `0x46` |
| `0x6019ad64` | THM_CALL | `refresh_track` = `0x6019ad99` | `0x30` |
| `0x6019ad88` | THM_CALL | `invalidate` = `0x6019acc5` | `-0xc8` |
| `0x6019ad90` | THM_JUMP24 | `OUTLINED_FUNCTION_32` = `0x6019e641` | `0x38ac` |
| `0x6019ad94` | ABS32 | `fw_millis` = `0x200064c8` | `0x200064c8` |
| `0x6019adaa` | THM_CALL | `genesis_midi_validate_track` = `0x601999eb` | `-0x13c4` |
| `0x6019adc0` | THM_CALL | `genesis_midi_pattern_length` = `0x60199a3f` | `-0x1386` |
| `0x6019adda` | THM_CALL | `invalidate` = `0x6019acc5` | `-0x11a` |
| `0x6019ade8` | THM_CALL | `invalidate` = `0x6019acc5` | `-0x128` |
| `0x6019ae20` | THM_CALL | `refresh_track` = `0x6019ad99` | `-0x8c` |
| `0x6019ae92` | THM_JUMP24 | `say.257` = `0x6019c30d` | `0x1476` |
| `0x6019aed4` | THM_CALL | `generate_audio` = `0x6019c375` | `0x149c` |
| `0x6019aefa` | THM_CALL | `OUTLINED_FUNCTION_82` = `0x6019e815` | `0x3916` |
| `0x6019af38` | THM_CALL | `project_harmonic` = `0x6019c4d1` | `0x1594` |
| `0x6019af48` | THM_CALL | `adopt_native` = `0x6019c519` | `0x15cc` |
| `0x6019b01c` | THM_CALL | `gen_rhythm_euclidean` = `0x60198ceb` | `-0x2336` |
| `0x6019b04c` | THM_CALL | `gen_rhythm_probability` = `0x60198c9d` | `-0x23b4` |
| `0x6019b060` | THM_CALL | `OUTLINED_FUNCTION_76` = `0x6019e7d7` | `0x3772` |
| `0x6019b064` | THM_CALL | `OUTLINED_FUNCTION_79` = `0x6019e7f9` | `0x3790` |
| `0x6019b07a` | THM_CALL | `OUTLINED_FUNCTION_7` = `0x6019e541` | `0x34c2` |
| `0x6019b08a` | THM_CALL | `gen_melody_uniform` = `0x60198da1` | `-0x22ee` |
| `0x6019b090` | THM_CALL | `OUTLINED_FUNCTION_76` = `0x6019e7d7` | `0x3742` |
| `0x6019b098` | THM_CALL | `OUTLINED_FUNCTION_79` = `0x6019e7f9` | `0x375c` |
| `0x6019b0b4` | THM_CALL | `OUTLINED_FUNCTION_7` = `0x6019e541` | `0x3488` |
| `0x6019b0ca` | THM_CALL | `gen_melody_walk` = `0x60198f91` | `-0x213e` |
| `0x6019b0da` | THM_CALL | `genesis_midi_read_step` = `0x60199a7d` | `-0x1662` |
| `0x6019b10c` | THM_CALL | `bind_lab` = `0x6019c5bf` | `0x14ae` |
| `0x6019b126` | THM_CALL | `evo_bind` = `0x6019c60d` | `0x14e2` |
| `0x6019b15c` | THM_CALL | `fill_turing` = `0x6019c761` | `0x1600` |
| `0x6019b172` | THM_CALL | `turing_sig` = `0x601998b5` | `-0x18c2` |
| `0x6019b18c` | THM_CALL | `gen_turing_init` = `0x601994af` | `-0x1ce2` |
| `0x6019b208` | THM_CALL | `gen_scale_contains` = `0x60198a51` | `-0x27bc` |
| `0x6019b218` | THM_CALL | `OUTLINED_FUNCTION_82` = `0x6019e815` | `0x35f8` |
| `0x6019b274` | THM_CALL | `gen_scale_degree_count` = `0x60198a31` | `-0x2848` |
| `0x6019b296` | THM_CALL | `gen_scale_degree_to_midi` = `0x60198ab9` | `-0x27e2` |
| `0x6019b2ec` | THM_CALL | `OUTLINED_FUNCTION_7` = `0x6019e541` | `0x3250` |
| `0x6019b2fe` | THM_CALL | `gen_arp` = `0x60198fd5` | `-0x232e` |
| `0x6019b306` | THM_CALL | `gen_melody_uniform` = `0x60198da1` | `-0x256a` |
| `0x6019b31c` | THM_CALL | `OUTLINED_FUNCTION_33` = `0x6019e647` | `0x3326` |
| `0x6019b350` | THM_CALL | `gen_scale_degree_count` = `0x60198a31` | `-0x2924` |
| `0x6019b366` | THM_CALL | `OUTLINED_FUNCTION_33` = `0x6019e647` | `0x32dc` |
| `0x6019b3a6` | THM_CALL | `evo_gate` = `0x6019c8b7` | `0x150c` |
| `0x6019b400` | THM_CALL | `clamp_rot` = `0x6019c8e1` | `0x14dc` |
| `0x6019b496` | THM_CALL | `OUTLINED_FUNCTION_60` = `0x6019e749` | `0x32ae` |
| `0x6019b4a2` | THM_CALL | `gen_mutate_protect_step` = `0x6018eb5d` | `-0xc94a` |
| `0x6019b4dc` | THM_CALL | `gen_evo_hash` = `0x60199895` | `-0x1c4c` |
| `0x6019b4f6` | THM_CALL | `gen_mutate` = `0x6018ebad` | `-0xc94e` |
| `0x6019b4fe` | THM_CALL | `OUTLINED_FUNCTION_55` = `0x6019e721` | `0x321e` |
| `0x6019b520` | THM_CALL | `gen_evo_hash` = `0x60199895` | `-0x1c90` |
| `0x6019b544` | THM_CALL | `publish` = `0x601998f1` | `-0x1c58` |
| `0x6019b5f4` | THM_CALL | `OUTLINED_FUNCTION_17` = `0x6019e5a5` | `0x2fac` |
| `0x6019b616` | THM_CALL | `gen_scale_degree_count` = `0x60198a31` | `-0x2bea` |
| `0x6019b6a4` | THM_CALL | `gen_rng_bound` = `0x601989db` | `-0x2cce` |
| `0x6019b6cc` | THM_CALL | `degree_midi` = `0x60198b9d` | `-0x2b34` |
| `0x6019b6f8` | THM_CALL | `gen_rng_bound` = `0x601989db` | `-0x2d22` |
| `0x6019b708` | THM_CALL | `triad_id` = `0x60198bd1` | `-0x2b3c` |
| `0x6019b714` | THM_CALL | `interval_from` = `0x60198c37` | `-0x2ae2` |
| `0x6019b752` | THM_CALL | `triad_id` = `0x60198bd1` | `-0x2b86` |
| `0x6019b7ce` | THM_CALL | `gen_buf_push` = `0x601987c7` | `-0x300c` |
| `0x6019b818` | THM_CALL | `gen_buf_push` = `0x601987c7` | `-0x3056` |
| `0x6019b842` | THM_CALL | `copy_pod` = `0x601995f1` | `-0x2256` |
| `0x6019b8a8` | THM_CALL | `check_cfg` = `0x6019952d` | `-0x2380` |
| `0x6019b8d4` | THM_CALL | `span_count` = `0x60199677` | `-0x2262` |
| `0x6019b8e2` | THM_CALL | `copy_pod` = `0x601995f1` | `-0x22f6` |
| `0x6019b92c` | THM_CALL | `OUTLINED_FUNCTION_55` = `0x6019e721` | `0x2df0` |
| `0x6019b948` | THM_CALL | `zero_model` = `0x601996a5` | `-0x22a8` |
| `0x6019b972` | THM_CALL | `degree_of` = `0x601996d3` | `-0x22a4` |
| `0x6019b9f6` | THM_CALL | `evo_gate` = `0x6019c8b7` | `0xebc` |
| `0x6019babc` | THM_CALL | `OUTLINED_FUNCTION_55` = `0x6019e721` | `0x2c60` |
| `0x6019bac0` | THM_CALL | `OUTLINED_FUNCTION_52` = `0x6019e6ff` | `0x2c3a` |
| `0x6019bad4` | THM_CALL | `gen_buf_validate` = `0x60198905` | `-0x31d4` |
| `0x6019bbac` | THM_CALL | `genesis_midi_preview_build` = `0x6019a657` | `-0x155a` |
| `0x6019bc58` | THM_CALL | `say.257` = `0x6019c30d` | `0x6b0` |
| `0x6019bc60` | THM_JUMP24 | `OUTLINED_FUNCTION_23` = `0x6019e5e9` | `0x2984` |
| `0x6019bc76` | THM_CALL | `pattern_now` = `0x6019c915` | `0xc9a` |
| `0x6019bcb2` | THM_CALL | `OUTLINED_FUNCTION_80` = `0x6019e807` | `0x2b50` |
| `0x6019bcc8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f2f7` |
| `0x6019bccc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f2e7` |
| `0x6019bcd0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f17c` |
| `0x6019bcd4` | ABS32 | `[.rodata.cst4]` = `0x6019f850` | `0x6019f854` |
| `0x6019bcd8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f305` |
| `0x6019bcec` | THM_CALL | `hash_dest` = `0x6019c935` | `0xc44` |
| `0x6019bd74` | THM_CALL | `gen_scale_degree_count` = `0x60198a31` | `-0x3348` |
| `0x6019bd82` | THM_CALL | `OUTLINED_FUNCTION_55` = `0x6019e721` | `0x299a` |
| `0x6019bd86` | THM_CALL | `OUTLINED_FUNCTION_52` = `0x6019e6ff` | `0x2974` |
| `0x6019bdb0` | THM_CALL | `OUTLINED_FUNCTION_55` = `0x6019e721` | `0x296c` |
| `0x6019bdee` | THM_CALL | `zero_model` = `0x601996a5` | `-0x274e` |
| `0x6019bece` | THM_CALL | `gen_evo_hash` = `0x60199895` | `-0x263e` |
| `0x6019beea` | THM_CALL | `gen_scale_degree_count` = `0x60198a31` | `-0x34be` |
| `0x6019bf22` | THM_CALL | `OUTLINED_FUNCTION_55` = `0x6019e721` | `0x27fa` |
| `0x6019c02e` | THM_CALL | `gen_buf_push` = `0x601987c7` | `-0x386c` |
| `0x6019c052` | THM_CALL | `OUTLINED_FUNCTION_59` = `0x6019e743` | `0x26ec` |
| `0x6019c060` | THM_CALL | `draw_cell` = `0x601995ff` | `-0x2a66` |
| `0x6019c098` | THM_CALL | `copy_pod` = `0x601995f1` | `-0x2aac` |
| `0x6019c0b0` | THM_CALL | `copy_pod` = `0x601995f1` | `-0x2ac4` |
| `0x6019c0d0` | THM_CALL | `publish` = `0x601998f1` | `-0x27e4` |
| `0x6019c0f6` | THM_CALL | `gen_buf_validate` = `0x60198905` | `-0x37f6` |
| `0x6019c142` | THM_CALL | `chords_fit` = `0x6019c57d` | `0x436` |
| `0x6019c164` | THM_CALL | `place.245` = `0x60199741` | `-0x2a28` |
| `0x6019c1b8` | THM_CALL | `OUTLINED_FUNCTION_59` = `0x6019e743` | `0x2586` |
| `0x6019c1c8` | THM_CALL | `place.245` = `0x60199741` | `-0x2a8c` |
| `0x6019c200` | THM_CALL | `gen_buf_push` = `0x601987c7` | `-0x3a3e` |
| `0x6019c236` | THM_CALL | `gen_rng_bound` = `0x601989db` | `-0x3860` |
| `0x6019c25c` | THM_CALL | `gen_rng_bound` = `0x601989db` | `-0x3886` |
| `0x6019c278` | THM_CALL | `gen_evo_hash` = `0x60199895` | `-0x29e8` |
| `0x6019c298` | THM_CALL | `publish` = `0x601998f1` | `-0x29ac` |
| `0x6019c2a0` | THM_CALL | `OUTLINED_FUNCTION_17` = `0x6019e5a5` | `0x2300` |
| `0x6019c2b4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f310` |
| `0x6019c2b8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f17c` |
| `0x6019c2bc` | ABS32 | `[.rodata.PROGS]` = `0x6019fd8f` | `0x6019fd8f` |
| `0x6019c2c0` | ABS32 | `[.rodata.SEEDED_IDS]` = `0x6019fdb2` | `0x6019fdb2` |
| `0x6019c2c4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f31b` |
| `0x6019c2c8` | ABS32 | `[.rodata.lab_name]` = `0x6019fdbc` | `0x6019fdbc` |
| `0x6019c2cc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f32a` |
| `0x6019c2d0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f3b9` |
| `0x6019c2d4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f400` |
| `0x6019c2d8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f3f7` |
| `0x6019c2dc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f3ed` |
| `0x6019c2e0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f3e2` |
| `0x6019c2e4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f3d9` |
| `0x6019c2e8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f3c9` |
| `0x6019c2ec` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f37b` |
| `0x6019c2f0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f38b` |
| `0x6019c2f4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f333` |
| `0x6019c2f8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f36b` |
| `0x6019c2fc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f362` |
| `0x6019c300` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f359` |
| `0x6019c304` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f34d` |
| `0x6019c308` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f342` |
| `0x6019c362` | THM_CALL | `OUTLINED_FUNCTION_12` = `0x6019e575` | `0x220e` |
| `0x6019c3b4` | THM_CALL | `project_bpm` = `0x6019c9b5` | `0x5fc` |
| `0x6019c3ba` | THM_CALL | `genesis_audio_tempo_ok` = `0x6019a84d` | `-0x1b72` |
| `0x6019c3c2` | THM_CALL | `genesis_audio_retire` = `0x6019a801` | `-0x1bc6` |
| `0x6019c3d2` | THM_CALL | `genesis_audio_get` = `0x6019a7b5` | `-0x1c22` |
| `0x6019c3e6` | THM_CALL | `project_bpm` = `0x6019c9b5` | `0x5ca` |
| `0x6019c400` | THM_CALL | `genesis_audio_begin` = `0x6019aa8d` | `-0x1978` |
| `0x6019c41a` | THM_CALL | `say.257` = `0x6019c30d` | `-0x112` |
| `0x6019c466` | THM_CALL | `genesis_audio_event_word` = `0x6019ab33` | `-0x1938` |
| `0x6019c482` | THM_CALL | `gen_buf_push` = `0x601987c7` | `-0x3cc0` |
| `0x6019c49c` | THM_CALL | `OUTLINED_FUNCTION_49` = `0x6019e6eb` | `0x224a` |
| `0x6019c4a2` | THM_CALL | `invalidate` = `0x6019acc5` | `-0x17e2` |
| `0x6019c4b4` | THM_JUMP24 | `OUTLINED_FUNCTION_5` = `0x6019e535` | `0x207c` |
| `0x6019c4c0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f39f` |
| `0x6019c4c4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f3af` |
| `0x6019c4c8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f17c` |
| `0x6019c4cc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f395` |
| `0x6019c4e2` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6019e52f` | `0x2048` |
| `0x6019c4ee` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6019e52f` | `0x203c` |
| `0x6019c50e` | THM_JUMP24 | `OUTLINED_FUNCTION_1` = `0x6019e519` | `0x2006` |
| `0x6019c530` | THM_CALL | `project_harmonic` = `0x6019c4d1` | `-0x64` |
| `0x6019c578` | ABS32 | `[.rodata.native_to_gen]` = `0x6019fea0` | `0x6019fea0` |
| `0x6019c5a6` | THM_CALL | `fw_chord_in_scale` = `0x6010d07d` | `-0x8f52e` |
| `0x6019c606` | THM_JUMP24 | `adopt_native` = `0x6019c519` | `-0xf2` |
| `0x6019c63a` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6019e511` | `0x1ed2` |
| `0x6019c640` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6019e511` | `0x1ecc` |
| `0x6019c648` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6019e511` | `0x1ec4` |
| `0x6019c64e` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6019e511` | `0x1ebe` |
| `0x6019c654` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6019e511` | `0x1eb8` |
| `0x6019c65a` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6019e511` | `0x1eb2` |
| `0x6019c660` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6019e511` | `0x1eac` |
| `0x6019c666` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6019e511` | `0x1ea6` |
| `0x6019c66c` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6019e511` | `0x1ea0` |
| `0x6019c672` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6019e511` | `0x1e9a` |
| `0x6019c678` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6019e511` | `0x1e94` |
| `0x6019c69c` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6019e511` | `0x1e70` |
| `0x6019c6a4` | THM_CALL | `OUTLINED_FUNCTION_0` = `0x6019e511` | `0x1e68` |
| `0x6019c6c0` | THM_CALL | `OUTLINED_FUNCTION_53` = `0x6019e70f` | `0x204a` |
| `0x6019c6d4` | THM_CALL | `OUTLINED_FUNCTION_53` = `0x6019e70f` | `0x2036` |
| `0x6019c6f8` | THM_CALL | `pattern_now` = `0x6019c915` | `0x218` |
| `0x6019c726` | THM_CALL | `OUTLINED_FUNCTION_80` = `0x6019e807` | `0x20dc` |
| `0x6019c73e` | THM_CALL | `gen_evo_hash` = `0x60199895` | `-0x2eae` |
| `0x6019c752` | THM_JUMP24 | `OUTLINED_FUNCTION_42` = `0x6019e6a5` | `0x1f4e` |
| `0x6019c75c` | ABS32 | `gen_evo_hash` = `0x60199895` | `0x60199895` |
| `0x6019c778` | THM_CALL | `evo_gate` = `0x6019c8b7` | `0x13a` |
| `0x6019c828` | THM_CALL | `genesis_midi_read_step` = `0x60199a7d` | `-0x2db0` |
| `0x6019c8a0` | THM_JUMP24 | `OUTLINED_FUNCTION_42` = `0x6019e6a5` | `0x1e00` |
| `0x6019c91c` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6019e52f` | `0x1c0e` |
| `0x6019c966` | THM_CALL | `OUTLINED_FUNCTION_80` = `0x6019e807` | `0x1e9c` |
| `0x6019c982` | THM_CALL | `OUTLINED_FUNCTION_25` = `0x6019e5f5` | `0x1c6e` |
| `0x6019c98a` | THM_CALL | `OUTLINED_FUNCTION_25` = `0x6019e5f5` | `0x1c66` |
| `0x6019c992` | THM_CALL | `OUTLINED_FUNCTION_25` = `0x6019e5f5` | `0x1c5e` |
| `0x6019c9a8` | THM_JUMP24 | `OUTLINED_FUNCTION_42` = `0x6019e6a5` | `0x1cf8` |
| `0x6019c9be` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6019e52f` | `0x1b6c` |
| `0x6019c9ce` | THM_CALL | `OUTLINED_FUNCTION_4` = `0x6019e52f` | `0x1b5c` |
| `0x6019ca2c` | THM_JUMP24 | `say.257` = `0x6019c30d` | `-0x724` |
| `0x6019ca32` | THM_CALL | `evo_bind` = `0x6019c60d` | `-0x42a` |
| `0x6019ca58` | THM_CALL | `OUTLINED_FUNCTION_75` = `0x6019e7d1` | `0x1d74` |
| `0x6019ca6a` | THM_JUMP24 | `invalidate` = `0x6019acc5` | `-0x1daa` |
| `0x6019caae` | THM_JUMP24 | `toast_apply_err` = `0x6019d545` | `0xa92` |
| `0x6019cabc` | THM_CALL | `genesis_midi_validate_track` = `0x601999eb` | `-0x30d6` |
| `0x6019cacc` | THM_CALL | `genesis_midi_pattern_length` = `0x60199a3f` | `-0x3092` |
| `0x6019caf0` | THM_CALL | `pattern_now` = `0x6019c915` | `-0x1e0` |
| `0x6019cb08` | THM_CALL | `hash_dest` = `0x6019c935` | `-0x1d8` |
| `0x6019cb38` | THM_CALL | `project_bpm` = `0x6019c9b5` | `-0x188` |
| `0x6019cb3e` | THM_CALL | `genesis_audio_tempo_ok` = `0x6019a84d` | `-0x22f6` |
| `0x6019cb80` | THM_CALL | `toast_apply_err` = `0x6019d545` | `0x9c0` |
| `0x6019cb9a` | THM_CALL | `genesis_midi_validate_events` = `0x60199c09` | `-0x2f96` |
| `0x6019cba6` | THM_CALL | `toast_apply_err` = `0x6019d545` | `0x99a` |
| `0x6019cbd6` | THM_CALL | `project_harmonic` = `0x6019c4d1` | `-0x70a` |
| `0x6019cc02` | THM_CALL | `chords_fit` = `0x6019c57d` | `-0x68a` |
| `0x6019cc4c` | THM_CALL | `genesis_midi_apply_ex` = `0x6019a0e5` | `-0x2b6c` |
| `0x6019cc7a` | THM_CALL | `invalidate` = `0x6019acc5` | `-0x1fba` |
| `0x6019cc86` | THM_CALL | `OUTLINED_FUNCTION_75` = `0x6019e7d1` | `0x1b46` |
| `0x6019ccec` | THM_CALL | `toast_apply_err` = `0x6019d545` | `0x854` |
| `0x6019cd08` | THM_CALL | `OUTLINED_FUNCTION_75` = `0x6019e7d1` | `0x1ac4` |
| `0x6019cd0e` | THM_CALL | `invalidate` = `0x6019acc5` | `-0x204e` |
| `0x6019cd44` | THM_CALL | `copy_pod` = `0x601995f1` | `-0x3758` |
| `0x6019cdc8` | THM_CALL | `fw_toast_show` = `0x600d99c1` | `-0xc340c` |
| `0x6019cdf4` | THM_CALL | `OUTLINED_FUNCTION_75` = `0x6019e7d1` | `0x19d8` |
| `0x6019ce0e` | THM_JUMP24 | `OUTLINED_FUNCTION_32` = `0x6019e641` | `0x182e` |
| `0x6019ce2c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f43e` |
| `0x6019ce30` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f17c` |
| `0x6019ce34` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f19d` |
| `0x6019ce3c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f333` |
| `0x6019ce44` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f474` |
| `0x6019ce48` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f461` |
| `0x6019ce4c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f44c` |
| `0x6019cea6` | THM_CALL | `vis_bit` = `0x6019d533` | `0x688` |
| `0x6019cec8` | THM_CALL | `OUTLINED_FUNCTION_81` = `0x6019e80d` | `0x1940` |
| `0x6019cf32` | THM_CALL | `vis_bit` = `0x6019d533` | `0x5fc` |
| `0x6019cf4c` | ABS32 | `[.rodata.vis_always]` = `0x6019fec7` | `0x6019fec7` |
| `0x6019cf50` | ABS32 | `[.rodata.vis_lab]` = `0x6019fecd` | `0x6019fecd` |
| `0x6019cfb8` | THM_JUMP24 | `OUTLINED_FUNCTION_6` = `0x6019e53b` | `0x157e` |
| `0x6019cfd0` | ABS32 | `fw_millis` = `0x200064c8` | `0x200064c8` |
| `0x6019d042` | THM_CALL | `invalidate` = `0x6019acc5` | `-0x2382` |
| `0x6019d054` | THM_CALL | `fill_turing` = `0x6019c761` | `-0x8f8` |
| `0x6019d068` | THM_CALL | `gen_turing_init` = `0x601994af` | `-0x3bbe` |
| `0x6019d0ac` | THM_CALL | `refresh_track` = `0x6019ad99` | `-0x2318` |
| `0x6019d0b4` | THM_CALL | `param_ptr` = `0x6019d371` | `0x2b8` |
| `0x6019d0de` | THM_CALL | `say.257` = `0x6019c30d` | `-0xdd6` |
| `0x6019d0ea` | THM_CALL | `say.257` = `0x6019c30d` | `-0xde2` |
| `0x6019d0f0` | THM_CALL | `invalidate` = `0x6019acc5` | `-0x2430` |
| `0x6019d0f6` | THM_JUMP24 | `OUTLINED_FUNCTION_46` = `0x6019e6d3` | `0x15d8` |
| `0x6019d12a` | THM_CALL | `turing_sig` = `0x601998b5` | `-0x387a` |
| `0x6019d2ec` | THM_CALL | `adopt_native` = `0x6019c519` | `-0xdd8` |
| `0x6019d2f8` | THM_CALL | `clamp_rot` = `0x6019c8e1` | `-0xa1c` |
| `0x6019d30a` | THM_CALL | `bind_lab` = `0x6019c5bf` | `-0xd50` |
| `0x6019d310` | THM_CALL | `refresh_track` = `0x6019ad99` | `-0x257c` |
| `0x6019d342` | THM_CALL | `genesis_audio_retire` = `0x6019a801` | `-0x2b46` |
| `0x6019d352` | THM_JUMP24 | `invalidate` = `0x6019acc5` | `-0x2692` |
| `0x6019d360` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f4e1` |
| `0x6019d364` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f17c` |
| `0x6019d368` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f4c5` |
| `0x6019d36c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f4d2` |
| `0x6019d584` | THM_JUMP24 | `say.257` = `0x6019c30d` | `-0x127c` |
| `0x6019d588` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f484` |
| `0x6019d58c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f4aa` |
| `0x6019d590` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f49f` |
| `0x6019d594` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f494` |
| `0x6019d598` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f43e` |
| `0x6019d59c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f2e7` |
| `0x6019d5a0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f19d` |
| `0x6019d5a4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f4b8` |
| `0x6019d5a8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f17c` |
| `0x6019d5b6` | THM_CALL | `peek.251` = `0x6019abbd` | `-0x29fe` |
| `0x6019d5c6` | THM_CALL | `bind_lab` = `0x6019c5bf` | `-0x100c` |
| `0x6019d5ca` | THM_CALL | `fw_eve_begin` = `0x600a95f9` | `-0xf3fd6` |
| `0x6019d5ce` | THM_CALL | `fw_eve_dlstart` = `0x600a9bc5` | `-0xf3a0e` |
| `0x6019d606` | THM_CALL | `OUTLINED_FUNCTION_9` = `0x6019e559` | `0xf4e` |
| `0x6019d61a` | THM_CALL | `OUTLINED_FUNCTION_8` = `0x6019e553` | `0xf34` |
| `0x6019d64a` | THM_CALL | `text` = `0x6018eb0f` | `-0xeb40` |
| `0x6019d65a` | THM_CALL | `OUTLINED_FUNCTION_11` = `0x6019e56d` | `0xf0e` |
| `0x6019d666` | THM_CALL | `text` = `0x6018eb0f` | `-0xeb5c` |
| `0x6019d6a0` | THM_CALL | `text` = `0x6018eb0f` | `-0xeb96` |
| `0x6019d6bc` | THM_CALL | `OUTLINED_FUNCTION_8` = `0x6019e553` | `0xe92` |
| `0x6019d6ca` | THM_CALL | `put_u` = `0x6019e475` | `0xda6` |
| `0x6019d6dc` | THM_CALL | `text` = `0x6018eb0f` | `-0xebd2` |
| `0x6019d6ec` | THM_CALL | `OUTLINED_FUNCTION_11` = `0x6019e56d` | `0xe7c` |
| `0x6019d6f8` | THM_CALL | `text` = `0x6018eb0f` | `-0xebee` |
| `0x6019d704` | THM_CALL | `learn_line` = `0x6019e421` | `0xd18` |
| `0x6019d708` | THM_CALL | `OUTLINED_FUNCTION_11` = `0x6019e56d` | `0xe60` |
| `0x6019d712` | THM_CALL | `OUTLINED_FUNCTION_78` = `0x6019e7f3` | `0x10dc` |
| `0x6019d7d2` | THM_CALL | `OUTLINED_FUNCTION_20` = `0x6019e5cd` | `0xdf6` |
| `0x6019d7ea` | THM_CALL | `OUTLINED_FUNCTION_65` = `0x6019e779` | `0xf8a` |
| `0x6019d7f2` | THM_CALL | `OUTLINED_FUNCTION_20` = `0x6019e5cd` | `0xdd6` |
| `0x6019d80c` | THM_CALL | `OUTLINED_FUNCTION_65` = `0x6019e779` | `0xf68` |
| `0x6019d816` | THM_CALL | `OUTLINED_FUNCTION_20` = `0x6019e5cd` | `0xdb2` |
| `0x6019d862` | THM_CALL | `OUTLINED_FUNCTION_11` = `0x6019e56d` | `0xd06` |
| `0x6019d86c` | THM_CALL | `OUTLINED_FUNCTION_78` = `0x6019e7f3` | `0xf82` |
| `0x6019d88e` | THM_CALL | `OUTLINED_FUNCTION_11` = `0x6019e56d` | `0xcda` |
| `0x6019d896` | THM_CALL | `text` = `0x6018eb0f` | `-0xed8c` |
| `0x6019d8ac` | THM_CALL | `OUTLINED_FUNCTION_11` = `0x6019e56d` | `0xcbc` |
| `0x6019d8b8` | THM_CALL | `text` = `0x6018eb0f` | `-0xedae` |
| `0x6019d8c6` | THM_CALL | `learn_line` = `0x6019e421` | `0xb56` |
| `0x6019d8ca` | THM_CALL | `OUTLINED_FUNCTION_11` = `0x6019e56d` | `0xc9e` |
| `0x6019d8d6` | THM_CALL | `text` = `0x6018eb0f` | `-0xedcc` |
| `0x6019d8e4` | THM_CALL | `OUTLINED_FUNCTION_54` = `0x6019e71b` | `0xe32` |
| `0x6019d8fa` | THM_CALL | `text` = `0x6018eb0f` | `-0xedf0` |
| `0x6019d926` | THM_CALL | `fmt_note` = `0x6019e4c5` | `0xb9a` |
| `0x6019da00` | THM_CALL | `OUTLINED_FUNCTION_54` = `0x6019e71b` | `0xd16` |
| `0x6019da40` | THM_CALL | `OUTLINED_FUNCTION_54` = `0x6019e71b` | `0xcd6` |
| `0x6019da96` | THM_CALL | `text` = `0x6018eb0f` | `-0xef8c` |
| `0x6019dac8` | THM_CALL | `OUTLINED_FUNCTION_30` = `0x6019e62d` | `0xb60` |
| `0x6019dae0` | THM_CALL | `OUTLINED_FUNCTION_65` = `0x6019e779` | `0xc94` |
| `0x6019daea` | THM_CALL | `OUTLINED_FUNCTION_30` = `0x6019e62d` | `0xb3e` |
| `0x6019db02` | THM_CALL | `OUTLINED_FUNCTION_65` = `0x6019e779` | `0xc72` |
| `0x6019db0c` | THM_CALL | `OUTLINED_FUNCTION_30` = `0x6019e62d` | `0xb1c` |
| `0x6019db38` | THM_CALL | `put_u` = `0x6019e475` | `0x938` |
| `0x6019db7c` | THM_CALL | `put_u` = `0x6019e475` | `0x8f4` |
| `0x6019dc3a` | THM_CALL | `OUTLINED_FUNCTION_60` = `0x6019e749` | `0xb0a` |
| `0x6019dc7e` | THM_CALL | `fmt_note` = `0x6019e4c5` | `0x842` |
| `0x6019dc98` | THM_CALL | `text_f` = `0x6018eab1` | `-0xf1ec` |
| `0x6019dce4` | THM_CALL | `text_f` = `0x6018eab1` | `-0xf238` |
| `0x6019dd0e` | THM_CALL | `put_u` = `0x6019e475` | `0x762` |
| `0x6019dd3e` | THM_CALL | `text` = `0x6018eb0f` | `-0xf234` |
| `0x6019dd4a` | THM_CALL | `put_u` = `0x6019e475` | `0x726` |
| `0x6019dd5c` | THM_CALL | `text` = `0x6018eb0f` | `-0xf252` |
| `0x6019ddca` | THM_CALL | `OUTLINED_FUNCTION_8` = `0x6019e553` | `0x784` |
| `0x6019dddc` | THM_CALL | `OUTLINED_FUNCTION_8` = `0x6019e553` | `0x772` |
| `0x6019ddf8` | THM_CALL | `OUTLINED_FUNCTION_8` = `0x6019e553` | `0x756` |
| `0x6019de00` | THM_CALL | `OUTLINED_FUNCTION_37` = `0x6019e671` | `0x86c` |
| `0x6019de1a` | THM_CALL | `OUTLINED_FUNCTION_11` = `0x6019e56d` | `0x74e` |
| `0x6019de24` | THM_CALL | `OUTLINED_FUNCTION_78` = `0x6019e7f3` | `0x9ca` |
| `0x6019de2c` | THM_CALL | `OUTLINED_FUNCTION_37` = `0x6019e671` | `0x840` |
| `0x6019debe` | THM_CALL | `param_ptr` = `0x6019d371` | `-0xb52` |
| `0x6019df4c` | THM_CALL | `OUTLINED_FUNCTION_11` = `0x6019e56d` | `0x61c` |
| `0x6019df58` | THM_CALL | `OUTLINED_FUNCTION_78` = `0x6019e7f3` | `0x896` |
| `0x6019df60` | THM_CALL | `OUTLINED_FUNCTION_37` = `0x6019e671` | `0x70c` |
| `0x6019df82` | THM_CALL | `fmt_note` = `0x6019e4c5` | `0x53e` |
| `0x6019df96` | THM_CALL | `OUTLINED_FUNCTION_21` = `0x6019e5d9` | `0x63e` |
| `0x6019dfa2` | THM_CALL | `OUTLINED_FUNCTION_22` = `0x6019e5e1` | `0x63a` |
| `0x6019dfb6` | THM_CALL | `OUTLINED_FUNCTION_21` = `0x6019e5d9` | `0x61e` |
| `0x6019dfc2` | THM_CALL | `OUTLINED_FUNCTION_22` = `0x6019e5e1` | `0x61a` |
| `0x6019dfd4` | THM_CALL | `OUTLINED_FUNCTION_21` = `0x6019e5d9` | `0x600` |
| `0x6019dfe0` | THM_CALL | `OUTLINED_FUNCTION_22` = `0x6019e5e1` | `0x5fc` |
| `0x6019e012` | THM_CALL | `OUTLINED_FUNCTION_21` = `0x6019e5d9` | `0x5c2` |
| `0x6019e01e` | THM_CALL | `OUTLINED_FUNCTION_22` = `0x6019e5e1` | `0x5be` |
| `0x6019e02e` | THM_CALL | `OUTLINED_FUNCTION_21` = `0x6019e5d9` | `0x5a6` |
| `0x6019e03a` | THM_CALL | `OUTLINED_FUNCTION_22` = `0x6019e5e1` | `0x5a2` |
| `0x6019e044` | THM_CALL | `param_ptr` = `0x6019d371` | `-0xcd8` |
| `0x6019e054` | THM_CALL | `OUTLINED_FUNCTION_21` = `0x6019e5d9` | `0x580` |
| `0x6019e060` | THM_CALL | `OUTLINED_FUNCTION_22` = `0x6019e5e1` | `0x57c` |
| `0x6019e0ea` | THM_CALL | `cfw_sample_get` = `0x6018dbc9` | `-0x10526` |
| `0x6019e0fe` | THM_CALL | `OUTLINED_FUNCTION_54` = `0x6019e71b` | `0x618` |
| `0x6019e15e` | THM_CALL | `OUTLINED_FUNCTION_21` = `0x6019e5d9` | `0x476` |
| `0x6019e168` | THM_CALL | `OUTLINED_FUNCTION_22` = `0x6019e5e1` | `0x474` |
| `0x6019e1a2` | THM_CALL | `OUTLINED_FUNCTION_21` = `0x6019e5d9` | `0x432` |
| `0x6019e1aa` | THM_CALL | `OUTLINED_FUNCTION_22` = `0x6019e5e1` | `0x432` |
| `0x6019e1b8` | THM_CALL | `OUTLINED_FUNCTION_54` = `0x6019e71b` | `0x55e` |
| `0x6019e204` | THM_CALL | `OUTLINED_FUNCTION_21` = `0x6019e5d9` | `0x3d0` |
| `0x6019e20c` | THM_CALL | `OUTLINED_FUNCTION_22` = `0x6019e5e1` | `0x3d0` |
| `0x6019e216` | THM_CALL | `put_u` = `0x6019e475` | `0x25a` |
| `0x6019e24c` | THM_CALL | `text_f` = `0x6018eab1` | `-0xf7a0` |
| `0x6019e2a4` | THM_CALL | `text` = `0x6018eb0f` | `-0xf79a` |
| `0x6019e2c6` | THM_CALL | `put_u` = `0x6019e475` | `0x1aa` |
| `0x6019e30a` | THM_CALL | `cfw_key_tile` = `0x6018dd35` | `-0x105da` |
| `0x6019e316` | THM_CALL | `cfw_key_tile` = `0x6018dd35` | `-0x105e6` |
| `0x6019e31c` | THM_CALL | `OUTLINED_FUNCTION_3` = `0x6019e527` | `0x206` |
| `0x6019e320` | THM_CALL | `fw_eve_end` = `0x600a9619` | `-0xf4d0c` |
| `0x6019e328` | THM_JUMP24 | `OUTLINED_FUNCTION_5` = `0x6019e535` | `0x208` |
| `0x6019e32c` | ABS32 | `dl` = `0x6018ea61` | `0x6018ea61` |
| `0x6019e330` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f1d0` |
| `0x6019e334` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f1e0` |
| `0x6019e338` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f1d8` |
| `0x6019e344` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f1ea` |
| `0x6019e34c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f1fd` |
| `0x6019e350` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f1f5` |
| `0x6019e354` | ABS32 | `[.rodata.lab_name]` = `0x6019fdbc` | `0x6019fdbc` |
| `0x6019e358` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f206` |
| `0x6019e35c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f20b` |
| `0x6019e360` | ABS32 | `[.rodata.scale_name]` = `0x6019fde4` | `0x6019fde4` |
| `0x6019e364` | ABS32 | `[.rodata.chord_mode_name]` = `0x6019fe3c` | `0x6019fe3c` |
| `0x6019e368` | ABS32 | `[.rodata.chord_prog_name]` = `0x6019fe1c` | `0x6019fe1c` |
| `0x6019e36c` | ABS32 | `[.rodata.cst4]` = `0x6019f850` | `0x6019f854` |
| `0x6019e370` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f212` |
| `0x6019e374` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f20d` |
| `0x6019e378` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f217` |
| `0x6019e37c` | ABS32 | `text` = `0x6018eb0f` | `0x6018eb0f` |
| `0x6019e380` | ABS32 | `put_u` = `0x6019e475` | `0x6019e475` |
| `0x6019e384` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f21c` |
| `0x6019e388` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f220` |
| `0x6019e38c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f224` |
| `0x6019e390` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f227` |
| `0x6019e394` | ABS32 | `[.rodata.chord_short_name]` = `0x6019fe4c` | `0x6019fe4c` |
| `0x6019e398` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f229` |
| `0x6019e39c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f22d` |
| `0x6019e3a0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f259` |
| `0x6019e3a4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f24d` |
| `0x6019e3a8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f266` |
| `0x6019e3ac` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f26d` |
| `0x6019e3b0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f27b` |
| `0x6019e3b4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f232` |
| `0x6019e3b8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f251` |
| `0x6019e3bc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f281` |
| `0x6019e3c0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f72a` |
| `0x6019e3c4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f72e` |
| `0x6019e3c8` | ABS32 | `[.rodata.param_label.names]` = `0x6019ff44` | `0x6019ff44` |
| `0x6019e3cc` | ABS32 | `[.rodata.cst4]` = `0x6019f850` | `0x6019f858` |
| `0x6019e3d0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f75f` |
| `0x6019e3d4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f75b` |
| `0x6019e3d8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f754` |
| `0x6019e3dc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f74d` |
| `0x6019e3e0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f747` |
| `0x6019e3e4` | ABS32 | `[.rodata.chord_full_name]` = `0x601a0034` | `0x601a0034` |
| `0x6019e3e8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f743` |
| `0x6019e3ec` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f740` |
| `0x6019e3f0` | ABS32 | `[.rodata.style_name]` = `0x6019ff00` | `0x6019ff00` |
| `0x6019e3f4` | ABS32 | `[.rodata.preset_name]` = `0x601a0024` | `0x601a0024` |
| `0x6019e3f8` | ABS32 | `[.rodata.arp_mode_name]` = `0x601a0004` | `0x601a0004` |
| `0x6019e3fc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f733` |
| `0x6019e400` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f738` |
| `0x6019e404` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f285` |
| `0x6019e408` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f2a4` |
| `0x6019e40c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f2b4` |
| `0x6019e410` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f2c7` |
| `0x6019e414` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f2cb` |
| `0x6019e418` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f2d5` |
| `0x6019e41c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f2e2` |
| `0x6019e460` | ABS32 | `[.rodata.style_name]` = `0x6019ff00` | `0x6019ff00` |
| `0x6019e464` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f4ed` |
| `0x6019e468` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f4f5` |
| `0x6019e46c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f4fb` |
| `0x6019e470` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f503` |
| `0x6019e4be` | THM_JUMP24 | `OUTLINED_FUNCTION_46` = `0x6019e6d3` | `0x210` |
| `0x6019e50c` | ABS32 | `[.rodata.note_name]` = `0x6019ff14` | `0x6019ff14` |
| `0x6019e522` | THM_JUMP24 | `dl` = `0x6018ea61` | `-0xfac6` |
| `0x6019e52a` | THM_JUMP24 | `dl` = `0x6018ea61` | `-0xface` |
| `0x6019e530` | THM_JUMP24 | `cfw_ptr_ok` = `0x6018e4c9` | `-0x1006c` |
| `0x6019e554` | THM_JUMP24 | `text` = `0x6018eb0f` | `-0xfa4a` |
| `0x6019e57a` | THM_JUMP24 | `fw_toast_show` = `0x600d99c1` | `-0xc4bbe` |
| `0x6019e584` | THM_JUMP24 | `track_len` = `0x60197bbd` | `-0x69cc` |
| `0x6019e5a0` | THM_JUMP24 | `event_step` = `0x6019a5ed` | `-0x3fb8` |
| `0x6019e5f0` | THM_JUMP24 | `cfw_ptr_ok` = `0x6018e4c9` | `-0x1012c` |
| `0x6019e606` | THM_JUMP24 | `cfw_key_tile` = `0x6018dd35` | `-0x108d6` |
| `0x6019e610` | THM_JUMP24 | `dl` = `0x6018ea61` | `-0xfbb4` |
| `0x6019e618` | THM_JUMP24 | `cfw_view_alive` = `0x6018e46d` | `-0x101b0` |
| `0x6019e63c` | THM_JUMP24 | `cfw_put_uint` = `0x6018ca83` | `-0x11bbe` |
| `0x6019e652` | THM_JUMP24 | `read_source` = `0x6019c7e9` | `-0x1e6e` |
| `0x6019e658` | THM_JUMP24 | `dl` = `0x6018ea61` | `-0xfbfc` |
| `0x6019e66c` | THM_JUMP24 | `cfw_key_tile` = `0x6018dd35` | `-0x1093c` |
| `0x6019e676` | THM_JUMP24 | `cfw_key_tile` = `0x6018dd35` | `-0x10946` |
| `0x6019e68e` | THM_JUMP24 | `invalidate` = `0x6019acc5` | `-0x39ce` |
| `0x6019e6e0` | THM_JUMP24 | `add_row` = `0x60197a65` | `-0x6c80` |
| `0x6019e6e6` | THM_JUMP24 | `cfw_str_is` = `0x6018e515` | `-0x101d6` |
| `0x6019e6ec` | THM_JUMP24 | `say.257` = `0x6019c30d` | `-0x23e4` |
| `0x6019e6fa` | THM_JUMP24 | `set_color` = `0x601944d5` | `-0xa22a` |
| `0x6019e71c` | THM_JUMP24 | `put_u` = `0x6019e475` | `-0x2ac` |
| `0x6019e72a` | THM_JUMP24 | `text` = `0x6018eb0f` | `-0xfc20` |
| `0x6019e734` | THM_JUMP24 | `dl` = `0x6018ea61` | `-0xfcd8` |
| `0x6019e744` | THM_JUMP24 | `gen_rng_bound` = `0x601989db` | `-0x5d6e` |
| `0x6019e766` | THM_JUMP24 | `say` = `0x601968f1` | `-0x7e7a` |
| `0x6019e784` | THM_JUMP24 | `fw_menu_back` = `0x60105085` | `-0x99704` |
| `0x6019e78a` | THM_JUMP24 | `cfw_step_at` = `0x6018cdd9` | `-0x119b6` |
| `0x6019e794` | THM_JUMP24 | `cfw_key_tile` = `0x6018dd35` | `-0x10a64` |
| `0x6019e7cc` | THM_JUMP24 | `cfw_ptr_ok` = `0x6018e4c9` | `-0x10308` |
| `0x6019e7d2` | THM_JUMP24 | `say.257` = `0x6019c30d` | `-0x24ca` |
| `0x6019e7f4` | THM_JUMP24 | `text` = `0x6018eb0f` | `-0xfcea` |
| `0x6019e808` | THM_JUMP24 | `genesis_midi_read_step` = `0x60199a7d` | `-0x4d90` |
| `0x6019f840` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e926` |
| `0x6019f844` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e92f` |
| `0x6019f848` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e937` |
| `0x6019f84c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e941` |
| `0x6019f868` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9bd` |
| `0x6019f86c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9c1` |
| `0x6019f870` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9c5` |
| `0x6019f874` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9c9` |
| `0x6019f878` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9cd` |
| `0x6019f87c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9d0` |
| `0x6019f89c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9e2` |
| `0x6019f8a0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9e6` |
| `0x6019f8a4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9ea` |
| `0x6019f8a8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9d0` |
| `0x6019f8ac` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9ee` |
| `0x6019f8b0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9f1` |
| `0x6019f8bc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9f5` |
| `0x6019f8c0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9f9` |
| `0x6019f8c4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019e9fc` |
| `0x6019f910` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ea40` |
| `0x6019f914` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ea46` |
| `0x6019f918` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ea4a` |
| `0x6019f91c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ea51` |
| `0x6019f920` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ea58` |
| `0x6019f924` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ea5d` |
| `0x6019f928` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ea63` |
| `0x6019f92c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ea68` |
| `0x6019f930` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ea6d` |
| `0x6019f934` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ea74` |
| `0x6019f9c8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eab6` |
| `0x6019f9cc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eabd` |
| `0x6019f9d0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eac1` |
| `0x6019f9d4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eac6` |
| `0x6019f9d8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ead0` |
| `0x6019f9dc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ead7` |
| `0x6019f9e0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eae1` |
| `0x6019f9e4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eaeb` |
| `0x6019f9e8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eaf5` |
| `0x6019f9ec` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eafb` |
| `0x6019f9f0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb02` |
| `0x6019f9f4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb0f` |
| `0x6019f9f8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb1a` |
| `0x6019f9fc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb21` |
| `0x6019fa28` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb4c` |
| `0x6019fa2c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eac1` |
| `0x6019fa30` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb52` |
| `0x6019fa34` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb56` |
| `0x6019fa38` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eaf5` |
| `0x6019fa3c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eabd` |
| `0x6019fa40` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eab6` |
| `0x6019fa44` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb5b` |
| `0x6019fa48` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb61` |
| `0x6019fa4c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb67` |
| `0x6019fa50` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb6c` |
| `0x6019fa54` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ead0` |
| `0x6019fa58` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb1a` |
| `0x6019fa5c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb21` |
| `0x6019fa60` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb71` |
| `0x6019fa64` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb76` |
| `0x6019fa68` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb7d` |
| `0x6019fa6c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb84` |
| `0x6019fa70` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb8b` |
| `0x6019fa74` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb91` |
| `0x6019fa78` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb95` |
| `0x6019fa7c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb99` |
| `0x6019fa80` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb9f` |
| `0x6019fa84` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eba3` |
| `0x6019fa88` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eba9` |
| `0x6019fa8c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ebae` |
| `0x6019fa90` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ebb5` |
| `0x6019fa94` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eb71` |
| `0x6019fa98` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec02` |
| `0x6019fa9c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec08` |
| `0x6019faa0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec0e` |
| `0x6019faa4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec13` |
| `0x6019faa8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec3d` |
| `0x6019faac` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec42` |
| `0x6019fab0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec4b` |
| `0x6019fab4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec53` |
| `0x6019fab8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec5d` |
| `0x6019fabc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5b0` |
| `0x6019fac0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ec64` |
| `0x6019fac4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eca0` |
| `0x6019fad0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ecb2` |
| `0x6019fadc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ecc1` |
| `0x6019fae8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ecd0` |
| `0x6019faf4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ecde` |
| `0x6019fb00` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ecef` |
| `0x6019fb0c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ed08` |
| `0x6019fb18` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ed1f` |
| `0x6019fb24` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ed32` |
| `0x6019fb30` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ed44` |
| `0x6019fb3c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ed56` |
| `0x6019fb48` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ed6a` |
| `0x6019fb54` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ed7d` |
| `0x6019fb60` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ed8d` |
| `0x6019fb6c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ed9b` |
| `0x6019fb78` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eda5` |
| `0x6019fb84` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019edba` |
| `0x6019fb90` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019edca` |
| `0x6019fb9c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eddc` |
| `0x6019fba8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019edf4` |
| `0x6019fbb4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ee05` |
| `0x6019fbc0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ee1a` |
| `0x6019fbcc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ee29` |
| `0x6019fbd8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ee37` |
| `0x6019fbe4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ee44` |
| `0x6019fbf0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ee51` |
| `0x6019fbfc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ee5f` |
| `0x6019fc08` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ee6a` |
| `0x6019fc14` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ee77` |
| `0x6019fc20` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ee87` |
| `0x6019fc2c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ee94` |
| `0x6019fc38` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eea1` |
| `0x6019fc44` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eeb7` |
| `0x6019fc50` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eec9` |
| `0x6019fc5c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eee3` |
| `0x6019fc68` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019eef5` |
| `0x6019fc74` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ef0c` |
| `0x6019fc80` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ef1c` |
| `0x6019fc8c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ef2b` |
| `0x6019fc98` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ef39` |
| `0x6019fca4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ef4a` |
| `0x6019fcb0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ef5a` |
| `0x6019fcbc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019ef66` |
| `0x6019fcdc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f11d` |
| `0x6019fce0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f125` |
| `0x6019fce4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f130` |
| `0x6019fce8` | ABS32 | `[.rodata.SC_CHROMATIC]` = `0x6019fd20` | `0x6019fd20` |
| `0x6019fcec` | ABS32 | `[.rodata.SC_MAJOR]` = `0x6019fd2d` | `0x6019fd2d` |
| `0x6019fcf0` | ABS32 | `[.rodata.SC_NAT_MIN]` = `0x6019fd35` | `0x6019fd35` |
| `0x6019fcf4` | ABS32 | `[.rodata.SC_HAR_MIN]` = `0x6019fd3d` | `0x6019fd3d` |
| `0x6019fcf8` | ABS32 | `[.rodata.SC_MEL_MIN]` = `0x6019fd45` | `0x6019fd45` |
| `0x6019fcfc` | ABS32 | `[.rodata.SC_DORIAN]` = `0x6019fd4d` | `0x6019fd4d` |
| `0x6019fd00` | ABS32 | `[.rodata.SC_PHRYG]` = `0x6019fd55` | `0x6019fd55` |
| `0x6019fd04` | ABS32 | `[.rodata.SC_LYDIAN]` = `0x6019fd5d` | `0x6019fd5d` |
| `0x6019fd08` | ABS32 | `[.rodata.SC_MIXO]` = `0x6019fd65` | `0x6019fd65` |
| `0x6019fd0c` | ABS32 | `[.rodata.SC_LOCR]` = `0x6019fd6d` | `0x6019fd6d` |
| `0x6019fd10` | ABS32 | `[.rodata.SC_MAJ_PENT]` = `0x6019fd75` | `0x6019fd75` |
| `0x6019fd14` | ABS32 | `[.rodata.SC_MIN_PENT]` = `0x6019fd7b` | `0x6019fd7b` |
| `0x6019fd18` | ABS32 | `[.rodata.SC_BLUES]` = `0x6019fd81` | `0x6019fd81` |
| `0x6019fd1c` | ABS32 | `[.rodata.SC_WHOLE]` = `0x6019fd88` | `0x6019fd88` |
| `0x6019fdbc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f40a` |
| `0x6019fdc0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f411` |
| `0x6019fdc4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f418` |
| `0x6019fdc8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f41c` |
| `0x6019fdcc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f423` |
| `0x6019fdd0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f42a` |
| `0x6019fdd4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f431` |
| `0x6019fdd8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f438` |
| `0x6019fde4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f522` |
| `0x6019fde8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f528` |
| `0x6019fdec` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f52e` |
| `0x6019fdf0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f534` |
| `0x6019fdf4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f53a` |
| `0x6019fdf8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f540` |
| `0x6019fdfc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f544` |
| `0x6019fe00` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f548` |
| `0x6019fe04` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f54c` |
| `0x6019fe08` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f551` |
| `0x6019fe0c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f555` |
| `0x6019fe10` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f55a` |
| `0x6019fe14` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f55f` |
| `0x6019fe18` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f565` |
| `0x6019fe1c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f56b` |
| `0x6019fe20` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f575` |
| `0x6019fe24` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f57f` |
| `0x6019fe28` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f586` |
| `0x6019fe2c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f590` |
| `0x6019fe30` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f59d` |
| `0x6019fe34` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5a9` |
| `0x6019fe38` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5b0` |
| `0x6019fe3c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5b7` |
| `0x6019fe40` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5bd` |
| `0x6019fe44` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5c1` |
| `0x6019fe48` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5c7` |
| `0x6019fe4c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5e9` |
| `0x6019fe50` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5eb` |
| `0x6019fe54` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5ee` |
| `0x6019fe58` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5f1` |
| `0x6019fe5c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5f5` |
| `0x6019fe60` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5f9` |
| `0x6019fe64` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5fd` |
| `0x6019fe68` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f601` |
| `0x6019fe6c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f605` |
| `0x6019fe70` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f609` |
| `0x6019fe74` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f60c` |
| `0x6019fe78` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f60f` |
| `0x6019fe7c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f612` |
| `0x6019fe80` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f615` |
| `0x6019fe84` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f619` |
| `0x6019fe88` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f61d` |
| `0x6019fe8c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f620` |
| `0x6019fe90` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f623` |
| `0x6019fe94` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f627` |
| `0x6019fe98` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f62b` |
| `0x6019fe9c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f62f` |
| `0x6019ff00` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f20d` |
| `0x6019ff04` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f50c` |
| `0x6019ff08` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f512` |
| `0x6019ff0c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f517` |
| `0x6019ff10` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f51c` |
| `0x6019ff14` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5cc` |
| `0x6019ff18` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5ce` |
| `0x6019ff1c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5d1` |
| `0x6019ff20` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5d3` |
| `0x6019ff24` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5d6` |
| `0x6019ff28` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5d8` |
| `0x6019ff2c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5da` |
| `0x6019ff30` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5dd` |
| `0x6019ff34` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5df` |
| `0x6019ff38` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5e2` |
| `0x6019ff3c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5e4` |
| `0x6019ff40` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5e7` |
| `0x6019ff44` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f24d` |
| `0x6019ff48` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f633` |
| `0x6019ff4c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f639` |
| `0x6019ff50` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5c7` |
| `0x6019ff54` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f640` |
| `0x6019ff58` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f645` |
| `0x6019ff5c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f64b` |
| `0x6019ff60` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f650` |
| `0x6019ff64` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f655` |
| `0x6019ff68` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f65b` |
| `0x6019ff6c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f661` |
| `0x6019ff70` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f667` |
| `0x6019ff74` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f66d` |
| `0x6019ff78` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f673` |
| `0x6019ff7c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f678` |
| `0x6019ff80` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f67f` |
| `0x6019ff84` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f686` |
| `0x6019ff88` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f68d` |
| `0x6019ff8c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f692` |
| `0x6019ff90` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f696` |
| `0x6019ff94` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f69c` |
| `0x6019ff98` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f6a3` |
| `0x6019ff9c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f6aa` |
| `0x6019ffa0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f6b1` |
| `0x6019ffa4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f6b6` |
| `0x6019ffa8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f6bc` |
| `0x6019ffac` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f6c2` |
| `0x6019ffb0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f6c7` |
| `0x6019ffb4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f6cc` |
| `0x6019ffb8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f6d1` |
| `0x6019ffbc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f6d7` |
| `0x6019ffc0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f6dc` |
| `0x6019ffc4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f6e1` |
| `0x6019ffc8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f6e5` |
| `0x6019ffcc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f6eb` |
| `0x6019ffd0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f6f1` |
| `0x6019ffd4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f6f7` |
| `0x6019ffd8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f6fb` |
| `0x6019ffdc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f20d` |
| `0x6019ffe0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f700` |
| `0x6019ffe4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f704` |
| `0x6019ffe8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f709` |
| `0x6019ffec` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f70e` |
| `0x6019fff0` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f713` |
| `0x6019fff4` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f212` |
| `0x6019fff8` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f719` |
| `0x6019fffc` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f71d` |
| `0x601a0000` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f723` |
| `0x601a0004` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f764` |
| `0x601a0008` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f767` |
| `0x601a000c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f76c` |
| `0x601a0010` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f771` |
| `0x601a0014` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f776` |
| `0x601a0018` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f77c` |
| `0x601a001c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f781` |
| `0x601a0020` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f786` |
| `0x601a0024` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f78a` |
| `0x601a0028` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f78f` |
| `0x601a002c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5bd` |
| `0x601a0030` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f645` |
| `0x601a0034` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f75f` |
| `0x601a0038` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f794` |
| `0x601a003c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f79e` |
| `0x601a0040` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f528` |
| `0x601a0044` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f7a8` |
| `0x601a0048` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5f9` |
| `0x601a004c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f5fd` |
| `0x601a0050` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f7ae` |
| `0x601a0054` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f7b3` |
| `0x601a0058` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f7b8` |
| `0x601a005c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f7c0` |
| `0x601a0060` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f7c8` |
| `0x601a0064` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f7d0` |
| `0x601a0068` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f7d8` |
| `0x601a006c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f7e0` |
| `0x601a0070` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f7e8` |
| `0x601a0074` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f7f0` |
| `0x601a0078` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f7f8` |
| `0x601a007c` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f801` |
| `0x601a0080` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f80a` |
| `0x601a0084` | ABS32 | `[.rodata.str1.1]` = `0x6019e822` | `0x6019f813` |

## Changed byte runs

| Start | Length | Stock (first 16) | CFW (first 16) |
|---|---|---|---|
| `0x600303a0` | 1 | `20` | `5f` |
| `0x600303a2` | 1 | `bc` | `d2` |
| `0x60076ebc` | 3 | `81c50a` | `b5fd18` |
| `0x60078228` | 3 | `f5840c` | `d5f918` |
| `0x6007b27c` | 3 | `d59c0d` | `e5fa18` |
| `0x6007b280` | 3 | `959d0d` | `4dfb18` |
| `0x6007b284` | 3 | `3d9d0d` | `a9fb18` |
| `0x6007b288` | 3 | `6d9d0d` | `f5fb18` |
| `0x6007b28c` | 3 | `5d9e0d` | `45fd18` |
| `0x6007b460` | 3 | `dda30d` | `51e618` |
| `0x600860dc` | 3 | `314e10` | `89e918` |
| `0x600860e0` | 3 | `c15710` | `81e718` |
| `0x600c83f0` | 3 | `088207` | `840319` |
| `0x600c9820` | 3 | `599e0e` | `fdca18` |
| `0x600e76e4` | 3 | `f97c0e` | `57cc18` |
| `0x600e825c` | 3 | `c9a40e` | `e9f418` |
| `0x600e9f28` | 3 | `d99f0e` | `6d0219` |
| `0x600e9f30` | 3 | `95790e` | `b1cd18` |
| `0x600e9f50` | 3 | `41ac0e` | `5dfe18` |
| `0x60110270` | 4 | `fdf7b2fd` | `7ff09efb` |
| `0x601102b2` | 4 | `fdf791fd` | `7ff07dfb` |
| `0x60110348` | 4 | `fdf746fd` | `7ff032fb` |
| `0x60110370` | 4 | `fdf732fd` | `7ff01efb` |
| `0x60112e3e` | 4 | `fff799fe` | `7cf091fd` |
| `0x60113126` | 4 | `fff725fd` | `7cf01dfc` |
| `0x6018ca40` | 22 | `00000000000000000000000000000000` | `d0b502af044c206808b924f769fb2068` |
| `0x6018ca57` | 13 | `00000000000000000000000000` | `bff4da01200448016801390160` |
| `0x6018ca65` | 1 | `00` | `68` |
| `0x6018ca67` | 7 | `00000000000000` | `b1704724f753bb` |
| `0x6018ca6f` | 9 | `000000000000000000` | `bff4da01200a781ab1` |
| `0x6018ca79` | 21 | `00000000000000000000000000000000` | `f8012b0131f9e77047f0b503af2de9f0` |
| `0x6018ca8f` | 13 | `00000000000000000000000000` | `264ff0f609a7f1220828460a21` |
| `0x6018ca9d` | 3 | `000000` | `f017f8` |
| `0x6018caa1` | 13 | `00000000000000000000000000` | `fb09510546303108f806100136` |
| `0x6018caaf` | 11 | `0000000000000000000000` | `28f2d1701e411c05d018f8` |
| `0x6018cabb` | 15 | `000000000000000000000000000000` | `10013804f8011bf7e7204604b0bde8` |
| `0x6018cacb` | 18 | `00000000000000000000000000000000` | `0bf0bd89b10123814205d2b1f1ff3f02` |
| `0x6018cade` | 1 | `00` | `49` |
| `0x6018cae0` | 2 | `0000` | `f7e7` |
| `0x6018cae3` | 17 | `00000000000000000000000000000000` | `223bb1884224bf1a43401a5b084908f7` |
| `0x6018caf5` | 17 | `00000000000000000000000000000000` | `2210467047d4d4f0b503af2de9c00b05` |
| `0x6018cb07` | 7 | `00000000000000` | `6889460169d0f8` |
| `0x6018cb0f` | 9 | `000000000000000000` | `03884219d0d5f81c80` |
| `0x6018cb19` | 3 | `000000` | `202e4e` |
| `0x6018cb1d` | 14 | `0000000000000000000000000000` | `21102905d006ebc1020131c2e904` |
| `0x6018cb2c` | 5 | `0000000000` | `f7e7d8f830` |
| `0x6018cb32` | 4 | `00000000` | `06f11001` |
| `0x6018cb37` | 11 | `0000000000000000000000` | `f061f8d8f830102648d1f8` |
| `0x6018cb43` | 35 | `00000000000000000000000000000000` | `18c6e90201284649465df784f901f02c` |
| `0x6018cb67` | 1 | `00` | `25` |
| `0x6018cb69` | 13 | `00000000000000000000000000` | `95c0475c20b0471e4a1f4b4946` |
| `0x6018cb77` | 13 | `00000000000000000000000000` | `95c0475c20b0471d4a1d4b4946` |
| `0x6018cb85` | 11 | `0000000000000000000000` | `95c047282034281ed809eb` |
| `0x6018cb91` | 3 | `000000` | `0259f8` |
| `0x6018cb95` | 61 | `00000000000000000000000000000000` | `105268541aa510052d13d36b1e0c4401` |
| `0x6018cbd3` | 1 | `00` | `bf` |
| `0x6018cbd5` | 1 | `00` | `27` |
| `0x6018cbd7` | 39 | `00000000000000000000000000000000` | `203157464365ab0a60970319603f5919` |
| `0x6018cbff` | 33 | `00000000000000000000000000000000` | `28b2f5806f26d8f0b503af4df804bd01` |
| `0x6018cc21` | 1 | `00` | `50` |
| `0x6018cc23` | 107 | `00000000000000000000000000000000` | `2d0fd43f2d0ddcedb201ebc40405f01f` |
| `0x6018cc8f` | 15 | `000000000000000000000000000000` | `f108467047f0b503af4df804bd86b0` |
| `0x6018cc9f` | 21 | `00000000000000000000000000000000` | `26cde9020638200d460a491446059304` |
| `0x6018ccb5` | 41 | `00000000000000000000000000000000` | `9602ae2946224633465af7cffd049b30` |
| `0x6018ccdf` | 31 | `00000000000000000000000000000000` | `0b1c46154688468146be683eb108cc04` |
| `0x6018ccff` | 29 | `00000000000000000000000000000000` | `0bf0bdd4d4f0b503af4df804bd0f4a10` |
| `0x6018cd1d` | 7 | `00000000000000` | `f03afa0f4a104b` |
| `0x6018cd25` | 7 | `00000000000000` | `f036fa0f4a104b` |
| `0x6018cd2d` | 7 | `00000000000000` | `f032fa0f4a104b` |
| `0x6018cd35` | 75 | `00000000000000000000000000000000` | `f02efa0f4a104b28462146b4465df804` |
| `0x6018cd81` | 3 | `000000` | `680421` |
| `0x6018cd85` | 3 | `000000` | `f003ba` |
| `0x6018cd89` | 3 | `000000` | `680821` |
| `0x6018cd8d` | 3 | `000000` | `f0ffb9` |
| `0x6018cd91` | 3 | `000000` | `681021` |
| `0x6018cd95` | 3 | `000000` | `f0fbb9` |
| `0x6018cd99` | 3 | `000000` | `682021` |
| `0x6018cd9d` | 3 | `000000` | `f0f7b9` |
| `0x6018cda1` | 3 | `000000` | `684021` |
| `0x6018cda5` | 3 | `000000` | `f0f3b9` |
| `0x6018cda9` | 1 | `00` | `68` |
| `0x6018cdab` | 1 | `00` | `21` |
| `0x6018cdad` | 19 | `00000000000000000000000000000000` | `f0efb9dcb504af0c465af7edfd5c201d` |
| `0x6018cdc1` | 1 | `00` | `21` |
| `0x6018cdc3` | 25 | `00000000000000000000000000000000` | `91024a034b21465cf7d3ffdcbdc40319` |
| `0x6018cddd` | 1 | `00` | `f0` |
| `0x6018cddf` | 29 | `00000000000000000000000000000000` | `b8d0b502afc06d144602681268904701` |
| `0x6018cdfd` | 1 | `00` | `f0` |
| `0x6018cdff` | 13 | `00000000000000000000000000` | `b8f0b503af2de9f80f03920e46` |
| `0x6018ce0d` | 17 | `00000000000000000000000000000000` | `2241f8c42f0291c1e9012241f8042cc1` |
| `0x6018ce1f` | 39 | `00000000000000000000000000000000` | `20102806d006ebc00346f8302001305a` |
| `0x6018ce47` | 5 | `0000000000` | `21102911d0` |
| `0x6018ce4d` | 34 | `00000000000000000000000000000000` | `ebc102136946f8313006ebc103526901` |
| `0x6018ce71` | 11 | `0000000000000000000000` | `250196102d49d006eb8509` |
| `0x6018ce7d` | 20 | `00000000000000000000000000000000` | `2406ebc50b49f8804f402c2dd04fea54` |
| `0x6018ce92` | 4 | `00000000` | `012101fa` |
| `0x6018ce97` | 4 | `00000000` | `fa5bf828` |
| `0x6018ce9c` | 18 | `00000000000000000000000000000000` | `10ea0a0f1fd0049829462246fff79aff` |
| `0x6018ceaf` | 11 | `0000000000000000000000` | `68c1683046884750b10398` |
| `0x6018cebb` | 13 | `00000000000000000000000000` | `2848460dd03068016c30468847` |
| `0x6018cec9` | 8 | `0000000000000000` | `28484606d00beb88` |
| `0x6018ced2` | 24 | `00000000000000000000000000000000` | `016821ea0a0101600298016801310160` |
| `0x6018ceec` | 13 | `00000000000000000000000000` | `d6f8c010d6f8c8200844c6f8c0` |
| `0x6018cefa` | 2 | `0000` | `d9f8` |
| `0x6018ceff` | 17 | `00000000000000000000000000000000` | `2818bf0132c6f8c8200135b3e705b0bd` |
| `0x6018cf11` | 3 | `000000` | `0ff0bd` |
| `0x6018cf15` | 1 | `00` | `27` |
| `0x6018cf17` | 49 | `00000000000000000000000000000000` | `2031574643d0b502af044642f2a83020` |
| `0x6018cf49` | 7 | `00000000000000` | `244618082c0cd0` |
| `0x6018cf51` | 27 | `00000000000000000000000000000000` | `25102d07d030682a460168cb6a214698` |
| `0x6018cf6d` | 7 | `00000000000000` | `08b8f1080f0ed0` |
| `0x6018cf75` | 9 | `000000000000000000` | `25042d08d030682a46` |
| `0x6018cf7f` | 31 | `00000000000000000000000000000000` | `2301680c6b4146a0470135f4e708f101` |
| `0x6018cf9f` | 38 | `00000000000000000000000000000000` | `0fc7b08b46d0f81c8013a916460446ff` |
| `0x6018cfc6` | 2 | `0000` | `b9f1` |
| `0x6018cfc9` | 5 | `0000000000` | `0fcdf80890` |
| `0x6018cfcf` | 13 | `00000000000000000000000000` | `f5a4707cd001905f494046cdf8` |
| `0x6018cfdd` | 5 | `0000000000` | `80fff79dff` |
| `0x6018cfe3` | 17 | `00000000000000000000000000000000` | `24b01e0590cdf810b00796102c61d0bb` |
| `0x6018cff5` | 5 | `0000000000` | `0f04d113a8` |
| `0x6018cffb` | 2 | `0000` | `eb84` |
| `0x6018cffe` | 4 | `00000000` | `d0f880b0` |
| `0x6018d003` | 3 | `000000` | `264ff0` |
| `0x6018d007` | 13 | `00000000000000000000000000` | `0abaf1400f4ed013a84fea5a11` |
| `0x6018d015` | 2 | `0000` | `ebc4` |
| `0x6018d018` | 3 | `000000` | `50f821` |
| `0x6018d01c` | 18 | `00000000000000000000000000000000` | `0af01f01c840c0073fd030465946fff7` |
| `0x6018d02f` | 9 | `000000000000000000` | `fb1b65804659462846` |
| `0x6018d039` | 13 | `00000000000000000000000000` | `f0a2f805f10109089059464846` |
| `0x6018d047` | 25 | `00000000000000000000000000000000` | `f09bf80146079880b108fb0bf086421a` |
| `0x6018d061` | 85 | `00000000000000000000000000000000` | `08d9453abf079830f8159047f6ff7902` |
| `0x6018d0b7` | 29 | `00000000000000000000000000000000` | `98fff740ff09a82549fff7d8fc86b124` |
| `0x6018d0d5` | 9 | `000000000000000000` | `2b08bf114647b0bde8` |
| `0x6018d0df` | 11 | `0000000000000000000000` | `0fbde8f0404cf76cbcbbf1` |
| `0x6018d0eb` | 59 | `00000000000000000000000000000000` | `0f05d01b49fff7c0fc5946fff7c4fc19` |
| `0x6018d127` | 21 | `00000000000000000000000000000000` | `2c08bf1146fff7a2fc2946fff7a6fc0e` |
| `0x6018d13d` | 17 | `00000000000000000000000000000000` | `21019a017009a910464cf73bfc47b0bd` |
| `0x6018d14f` | 3 | `000000` | `0ff0bd` |
| `0x6018d153` | 5 | `0000000000` | `bfc4031960` |
| `0x6018d159` | 46 | `00000000000000000000000000000000` | `04196005041960080419600b0419601d` |
| `0x6018d188` | 1 | `00` | `49` |
| `0x6018d18a` | 4 | `00000000` | `fff7a0bc` |
| `0x6018d18f` | 19 | `00000000000000000000000000000000` | `22fff702bf284621463047d4d4f0b503` |
| `0x6018d1a3` | 31 | `00000000000000000000000000000000` | `0fdfb0dff86c6996f8b910023905292e` |
| `0x6018d1c3` | 13 | `00000000000000000000000000` | `0fbde8f04004f038b95fb0bde8` |
| `0x6018d1d1` | 13 | `00000000000000000000000000` | `0fbde8f0400af0edbe5fb0bde8` |
| `0x6018d1df` | 13 | `00000000000000000000000000` | `0fbde8f04007f0aeb95fb0bde8` |
| `0x6018d1ed` | 13 | `00000000000000000000000000` | `0fbde8f04009f009bd5fb0bde8` |
| `0x6018d1fb` | 13 | `00000000000000000000000000` | `0fbde8f04005f0feba5fb0bde8` |
| `0x6018d209` | 11 | `0000000000000000000000` | `0fbde8f04010f0cdb94ff0` |
| `0x6018d215` | 8 | `0000000000000000` | `0bcdf868b0d6f8a0` |
| `0x6018d21e` | 8 | `0000000000000000` | `21ac1baa0fab2146` |
| `0x6018d227` | 11 | `0000000000000000000000` | `f0fffc0546b0f1ff3f4ff0` |
| `0x6018d234` | 8 | `0000000000000000` | `c8bf01200f9a1146` |
| `0x6018d23d` | 5 | `0000000000` | `2a18bf0121` |
| `0x6018d243` | 6 | `000000000000` | `ea0109d6f8a4` |
| `0x6018d24a` | 10 | `00000000000000000000` | `062828bf02200e900992` |
| `0x6018d255` | 6 | `000000000000` | `2d03d404eb85` |
| `0x6018d25c` | 48 | `00000000000000000000000000000000` | `d0f880b00e985946fff70ffd04461cf7` |
| `0x6018d28d` | 1 | `00` | `10` |
| `0x6018d28f` | 13 | `00000000000000000000000000` | `2218234ff0010acdf808a04046` |
| `0x6018d29d` | 1 | `00` | `21` |
| `0x6018d29f` | 29 | `00000000000000000000000000000000` | `f0f7fd012c88bfa246baf1400f28bf4f` |
| `0x6018d2bd` | 5 | `0000000000` | `f09efe0146` |
| `0x6018d2c3` | 35 | `00000000000000000000000000000000` | `2818bf012196f8b83007909a1eb2fa82` |
| `0x6018d2e7` | 1 | `00` | `0f` |
| `0x6018d2e9` | 9 | `000000000000000000` | `f0898001f05ef90346` |
| `0x6018d2f3` | 25 | `00000000000000000000000000000000` | `2818bf012382e0012b1bd196f8ba30df` |
| `0x6018d30d` | 7 | `00000000000000` | `2b08bf0a46b9f1` |
| `0x6018d315` | 1 | `00` | `0f` |
| `0x6018d317` | 7 | `00000000000000` | `f08880437a0446` |
| `0x6018d31f` | 7 | `00000000000000` | `2b18bf01231aa8` |
| `0x6018d327` | 1 | `00` | `21` |
| `0x6018d329` | 5 | `0000000000` | `f004fd647a` |
| `0x6018d32f` | 13 | `00000000000000000000000000` | `2c18bf01247fe01aacdff8e027` |
| `0x6018d33d` | 5 | `0000000000` | `214b462046` |
| `0x6018d343` | 13 | `00000000000000000000000000` | `f0f7fcdff8d827204601214b46` |
| `0x6018d351` | 13 | `00000000000000000000000000` | `f0f0fc0695cdf834b0cdf820a0` |
| `0x6018d35f` | 9 | `000000000000000000` | `24dff8d0a70df5aa7b` |
| `0x6018d369` | 8 | `0000000000000000` | `25062d0bd05af825` |
| `0x6018d372` | 4 | `00000000` | `01f04ffb` |
| `0x6018d377` | 2 | `0000` | `ebc0` |
| `0x6018d37a` | 5 | `0000000000` | `06304bf825` |
| `0x6018d380` | 12 | `000000000000000000000000` | `01350444f1e7c4f59e764ff0` |
| `0x6018d38d` | 32 | `00000000000000000000000000000000` | `090df168080225b9f1060f27d00e987b` |
| `0x6018d3ae` | 2 | `0000` | `3044` |
| `0x6018d3b1` | 11 | `0000000000000000000000` | `90d5200190042002904046` |
| `0x6018d3bd` | 14 | `0000000000000000000000000000` | `f068fd6ff07f435bf829405af829` |
| `0x6018d3cc` | 2 | `0000` | `4ff4` |
| `0x6018d3cf` | 3 | `000000` | `71cde9` |
| `0x6018d3d3` | 25 | `00000000000000000000000000000000` | `10c02294fbf5f08119404601f096fb26` |
| `0x6018d3ed` | 17 | `00000000000000000000000000000000` | `09ddf820a0ddf82880ddf834b0069d24` |
| `0x6018d3ff` | 7 | `00000000000000` | `231aacdff82827` |
| `0x6018d407` | 3 | `000000` | `212046` |
| `0x6018d40b` | 15 | `000000000000000000000000000000` | `f093fcdff82027204601214b46c846` |
| `0x6018d41b` | 3 | `000000` | `f08bfc` |
| `0x6018d41f` | 13 | `00000000000000000000000000` | `2d35464ff001090fd194e71aa8` |
| `0x6018d42d` | 1 | `00` | `21` |
| `0x6018d42f` | 1 | `00` | `23` |
| `0x6018d431` | 1 | `00` | `24` |
| `0x6018d433` | 17 | `00000000000000000000000000000000` | `f07ffc1aa8dff8e426012123464ff001` |
| `0x6018d445` | 43 | `00000000000000000000000000000000` | `f076fcb5f1ff3f18dd099810b39ded1f` |
| `0x6018d471` | 17 | `00000000000000000000000000000000` | `1a30ee010abceec00a10ee104a14e052` |
| `0x6018d483` | 1 | `00` | `28` |
| `0x6018d485` | 35 | `00000000000000000000000000000000` | `f0d9811aa8dff81817dff81827dff818` |
| `0x6018d4a9` | 31 | `00000000000000000000000000000000` | `2410addff888162846fff7dffa711cff` |
| `0x6018d4c9` | 93 | `00000000000000000000000000000000` | `f8011b53990139fff7d7fadff86416ff` |
| `0x6018d527` | 5 | `0000000000` | `2404704ff4` |
| `0x6018d52d` | 3 | `000000` | `60cde9` |
| `0x6018d531` | 21 | `00000000000000000000000000000000` | `054ff49e711822144b1aa801f0e7fa28` |
| `0x6018d547` | 2 | `0000` | `ebc0` |
| `0x6018d54a` | 60 | `00000000000000000000000000000000` | `c0f58c720920b2fbf0f0252828bf2520` |
| `0x6018d587` | 2 | `0000` | `bf04` |
| `0x6018d58b` | 4 | `00000000` | `278c8c8c` |
| `0x6018d590` | 3 | `000000` | `2e2e2e` |
| `0x6018d596` | 6 | `000000000000` | `c84220460e9c` |
| `0x6018d59d` | 5 | `0000000000` | `220a54cde9` |
| `0x6018d5a3` | 15 | `000000000000000000000000000000` | `211aa81c216ff07f43182201f0aefa` |
| `0x6018d5b3` | 3 | `000000` | `2c6dd0` |
| `0x6018d5b7` | 3 | `000000` | `f021fd` |
| `0x6018d5bb` | 1 | `00` | `28` |
| `0x6018d5bd` | 33 | `00000000000000000000000000000000` | `f044810df168098346c488067a01f039` |
| `0x6018d5df` | 5 | `0000000000` | `f071fb4ff4` |
| `0x6018d5e5` | 51 | `00000000000000000000000000000000` | `40cdf810804ff4907320fa06f8a8fb05` |
| `0x6018d619` | 5 | `0000000000` | `a01ba94846` |
| `0x6018d61f` | 3 | `000000` | `f06ffc` |
| `0x6018d623` | 11 | `0000000000000000000000` | `f0c3ff60b1ac203021cde9` |
| `0x6018d62f` | 25 | `00000000000000000000000000000000` | `10cde902581c224ff490731aa81ba907` |
| `0x6018d649` | 15 | `000000000000000000000000000000` | `fae14901f0fdf908eb05040bf10e09` |
| `0x6018d659` | 8 | `0000000000000000` | `264ff4e47a9bf809` |
| `0x6018d662` | 9 | `000000000000000000` | `864280f0338139f816` |
| `0x6018d66c` | 14 | `0000000000000000000000000000` | `a84228bf84420cd9401b3022ac23` |
| `0x6018d67b` | 2 | `0000` | `ebc0` |
| `0x6018d67e` | 8 | `0000000000000000` | `4001b0fbf8f00aeb` |
| `0x6018d687` | 31 | `00000000000000000000000000000000` | `111aa801f04bfa0136e5e70df16808cf` |
| `0x6018d6a7` | 17 | `00000000000000000000000000000000` | `f108014046a047ca48811d4046a047c9` |
| `0x6018d6b9` | 33 | `00000000000000000000000000000000` | `244ff49076c84d83460c9884421ad2a6` |
| `0x6018d6db` | 19 | `00000000000000000000000000000000` | `f1500101f0acf9b6fbfaf01b300beac0` |
| `0x6018d6ef` | 33 | `00000000000000000000000000000000` | `f5fe6101f0a2f906f510760234e1e71a` |
| `0x6018d711` | 9 | `000000000000000000` | `f0d8fa0c981e993a22` |
| `0x6018d71b` | 3 | `000000` | `25cde9` |
| `0x6018d71f` | 11 | `0000000000000000000000` | `62cde902514ff490731c22` |
| `0x6018d72b` | 2 | `0000` | `ebc0` |
| `0x6018d72e` | 12 | `000000000000000000000000` | `4001b0fbfaf004901ba92046` |
| `0x6018d73b` | 3 | `000000` | `f0e1fb` |
| `0x6018d73f` | 7 | `00000000000000` | `f035ff70b14ff4` |
| `0x6018d747` | 7 | `00000000000000` | `40ac213022cde9` |
| `0x6018d74f` | 43 | `00000000000000000000000000000000` | `21cde902504ff490731aa81ba91c2207` |
| `0x6018d77b` | 49 | `00000000000000000000000000000000` | `26ddf834b0a84530d0e2494846ab453c` |
| `0x6018d7ad` | 93 | `00000000000000000000000000000000` | `eb01144846214601f0b6f9ab4510d348` |
| `0x6018d80b` | 21 | `00000000000000000000000000000000` | `2d08bf1146fff730f90d99514502d9d3` |
| `0x6018d821` | 9 | `000000000000000000` | `21dde90a860170cde9` |
| `0x6018d82b` | 32 | `00000000000000000000000000000000` | `141aa8c022b94b1c2101f06bf906e01a` |
| `0x6018d84c` | 12 | `000000000000000000000000` | `012832d10799887a10b1487a` |
| `0x6018d859` | 13 | `00000000000000000000000000` | `f1010a06207e214ff49272cde9` |
| `0x6018d867` | 7 | `00000000000000` | `2102901aac5e23` |
| `0x6018d86f` | 3 | `000000` | `262046` |
| `0x6018d873` | 3 | `000000` | `213422` |
| `0x6018d877` | 39 | `00000000000000000000000000000000` | `f00bfb10adcf492846fff7f8f85146ff` |
| `0x6018d89f` | 7 | `00000000000000` | `706ff07f41cde9` |
| `0x6018d8a7` | 29 | `00000000000000000000000000000000` | `1061220c2302952046ac2101f0fdf81a` |
| `0x6018d8c5` | 5 | `0000000000` | `205fb0bde8` |
| `0x6018d8cb` | 25 | `00000000000000000000000000000000` | `0ff0bd1aae4ff00451304601f0c3f89d` |
| `0x6018d8e5` | 8 | `0000000000000000` | `26cdf838b09bf809` |
| `0x6018d8ee` | 7 | `00000000000000` | `86422bd239f816` |
| `0x6018d8f6` | 20 | `00000000000000000000000000000000` | `a84228bf844223d9401bc3469449ca46` |
| `0x6018d90b` | 2 | `0000` | `ebc0` |
| `0x6018d90e` | 9 | `000000000000000000` | `4001b0fbf8f808f11c` |
| `0x6018d918` | 17 | `00000000000000000000000000000000` | `01eac0408e490143484601f09df808f1` |
| `0x6018d92a` | 16 | `00000000000000000000000000000000` | `8a49d846ddf838b001eac04088490844` |
| `0x6018d93b` | 52 | `00000000000000000000000000000000` | `f140014846d14601f08df80136cfe71a` |
| `0x6018d970` | 10 | `00000000000000000000` | `4ff4e4712c22b023401b` |
| `0x6018d97b` | 2 | `0000` | `ebc0` |
| `0x6018d97e` | 8 | `0000000000000000` | `4001b0fbf8f001eb` |
| `0x6018d987` | 32 | `00000000000000000000000000000000` | `11204601f0cbf820464ff00451b0479d` |
| `0x6018d9a8` | 8 | `0000000000000000` | `1e999fed702aa1fb` |
| `0x6018d9b1` | 25 | `00000000000000000000000000000000` | `01c00b40ea414001ee100a01f048f8bc` |
| `0x6018d9cb` | 2 | `0000` | `bf08` |
| `0x6018d9cf` | 10 | `00000000000000000000` | `0e9a9a9a040b0b0b0403` |
| `0x6018d9db` | 1 | `00` | `1f` |
| `0x6018d9de` | 4 | `00000000` | `f83fc002` |
| `0x6018d9e3` | 1 | `00` | `40` |
| `0x6018d9e5` | 123 | `00000000000000000000000000000000` | `244ff47a700df5aa7addf82890b4fbf0` |
| `0x6018da61` | 5 | `0000000000` | `210170cde9` |
| `0x6018da67` | 9 | `000000000000000000` | `1a1aa8434cb0222a4b` |
| `0x6018da71` | 15 | `000000000000000000000000000000` | `251c210646a0479bf809105046fff7` |
| `0x6018da81` | 35 | `00000000000000000000000000000000` | `f89bf809203e493c4b012a08bf1946fe` |
| `0x6018daa5` | 3 | `000000` | `68cde9` |
| `0x6018daa9` | 8 | `0000000000000000` | `8a3346a0479bf809` |
| `0x6018dab2` | 6 | `000000000000` | `354a33493346` |
| `0x6018dab9` | 7 | `00000000000000` | `2808bf0a46cde9` |
| `0x6018dac1` | 14 | `0000000000000000000000000000` | `8228464ff49e71c022a0479bf809` |
| `0x6018dad0` | 16 | `00000000000000000000000000000000` | `411c5046fef7d5ff9bf809202c492b4b` |
| `0x6018dae1` | 9 | `000000000000000000` | `2a08bf1946fef7c5ff` |
| `0x6018daeb` | 8 | `0000000000000000` | `210170294b9bf809` |
| `0x6018daf4` | 2 | `0000` | `cde9` |
| `0x6018daf7` | 1 | `00` | `1a` |
| `0x6018daf9` | 27 | `00000000000000000000000000000000` | `2808bf334628461c21c022a047ddf820` |
| `0x6018db15` | 1 | `00` | `27` |
| `0x6018db17` | 4 | `00000000` | `208c8c8c` |
| `0x6018db1c` | 49 | `00000000000000000000000000000000` | `d3041960cd041960c6041960c0041960` |
| `0x6018db4f` | 2 | `0000` | `0e03` |
| `0x6018db53` | 1 | `00` | `1f` |
| `0x6018db56` | 4 | `00000000` | `f83fc002` |
| `0x6018db5b` | 17 | `00000000000000000000000000000000` | `40a0051960a605196098051960ad0519` |
| `0x6018db6e` | 41 | `00000000000000000000000000000000` | `7a44e3051960e60519600feb1860ef05` |
| `0x6018db98` | 54 | `00000000000000000000000000000000` | `55051960670519607c051960da041960` |
| `0x6018dbcf` | 1 | `00` | `f0` |
| `0x6018dbd1` | 7 | `00000000000000` | `b808b1fe2901d9` |
| `0x6018dbd9` | 16 | `00000000000000000000000000000000` | `207047b0b502afc1ebc101446804ebc1` |
| `0x6018dbea` | 42 | `00000000000000000000000000000000` | `54f831104368c568d5608b4215d05b1a` |
| `0x6018dc15` | 7 | `00000000000000` | `f1140153605161` |
| `0x6018dc1d` | 7 | `00000000000000` | `6910610120b0bd` |
| `0x6018dc25` | 11 | `0000000000000000000000` | `20b0bdf0b503af2de9c007` |
| `0x6018dc31` | 18 | `00000000000000000000000000000000` | `26994690460c4682461e60fff7ddf804` |
| `0x6018dc44` | 8 | `0000000000000000` | `4ff0ff350f2e08d8` |
| `0x6018dc4d` | 7 | `00000000000000` | `2d06d550f82610` |
| `0x6018dc55` | 9 | `000000000000000000` | `2918bf35460136f4e7` |
| `0x6018dc5f` | 3 | `000000` | `2d2bd4` |
| `0x6018dc63` | 4 | `00000000` | `2204ebc5` |
| `0x6018dc68` | 52 | `00000000000000000000000000000000` | `402a26d0510902f01f0350f82110d940` |
| `0x6018dc9d` | 7 | `00000000000000` | `060cd037f91a0c` |
| `0x6018dca5` | 13 | `00000000000000000000000000` | `2805d481b250464246fff78bff` |
| `0x6018dcb3` | 1 | `00` | `e0` |
| `0x6018dcb5` | 3 | `000000` | `20c9f8` |
| `0x6018dcba` | 77 | `00000000000000000000000000000000` | `2846bde80c07f0bdd4d4f0b503af2de9` |
| `0x6018dd08` | 22 | `00000000000000000000000000000000` | `5a4609eac040304441192046bde8080f` |
| `0x6018dd1f` | 10 | `00000000000000000000` | `bf2a2a2a0461ea186008` |
| `0x6018dd2b` | 2 | `0000` | `0e03` |
| `0x6018dd2f` | 1 | `00` | `1f` |
| `0x6018dd32` | 26 | `00000000000000000000000000000000` | `f83ff0b503af2de9e00f99467c230446` |
| `0x6018dd4d` | 5 | `0000000000` | `2908bf1a23` |
| `0x6018dd53` | 19 | `00000000000000000000000000000000` | `26017851b1a1f120025e2a9abf514411` |
| `0x6018dd67` | 13 | `00000000000000000000000000` | `210e440130f2e70420d821b8f1` |
| `0x6018dd75` | 13 | `00000000000000000000000000` | `0f08bf7621029020461622cde9` |
| `0x6018dd83` | 11 | `0000000000000000000000` | `216ff07f416ff00702b9f1` |
| `0x6018dd8f` | 11 | `0000000000000000000000` | `0f04bf42f62c41c0f22c01` |
| `0x6018dd9b` | 23 | `00000000000000000000000000000000` | `f079f8dff8ccb020464ff00851d8474f` |
| `0x6018ddb3` | 81 | `00000000000000000000000000000000` | `0f04bf46f66a21c0f26a41d8472b4920` |
| `0x6018de05` | 29 | `00000000000000000000000000000000` | `0f08bf90200221801b90fbf1f61d4880` |
| `0x6018de23` | 3 | `000000` | `f1c061` |
| `0x6018de27` | 11 | `0000000000000000000000` | `f010fe4146204666f30e11` |
| `0x6018de33` | 43 | `00000000000000000000000000000000` | `f015fe2878504410f8200c06440135e8` |
| `0x6018de5f` | 7 | `00000000000000` | `0fbde8f0401047` |
| `0x6018de67` | 10 | `00000000000000000000` | `bf5004196061ea18600c` |
| `0x6018de73` | 3 | `000000` | `05102c` |
| `0x6018de77` | 1 | `00` | `08` |
| `0x6018de79` | 1 | `00` | `01` |
| `0x6018de7b` | 1 | `00` | `16` |
| `0x6018de7d` | 3 | `000000` | `ff0118` |
| `0x6018de81` | 1 | `00` | `15` |
| `0x6018de83` | 2 | `0000` | `1a01` |
| `0x6018de87` | 1 | `00` | `1f` |
| `0x6018de8a` | 4 | `00000000` | `10401620` |
| `0x6018de8f` | 7 | `00000000000000` | `08f0b503af2de9` |
| `0x6018de97` | 48 | `00000000000000000000000000000000` | `0b04460420154e9946904660f31f6120` |
| `0x6018dec8` | 6 | `000000000000` | `02eac1419046` |
| `0x6018decf` | 15 | `000000000000000000000000000000` | `f0aefdb968f868491b401b08eac141` |
| `0x6018dedf` | 13 | `00000000000000000000000000` | `f0a6fd20464ff004513246bde8` |
| `0x6018deed` | 12 | `000000000000000000000000` | `0bbde8f040104761ea186009` |
| `0x6018defb` | 1 | `00` | `1f` |
| `0x6018defe` | 18 | `00000000000000000000000000000000` | `f83ff0b503af2de9fe0f069078690d46` |
| `0x6018df11` | 14 | `0000000000000000000000000000` | `0b01920293b0fbf3f1049101fb13` |
| `0x6018df20` | 74 | `00000000000000000000000000000000` | `03904ff0ff3005909b4561da0bf10109` |
| `0x6018df6b` | 3 | `000000` | `084ff0` |
| `0x6018df6f` | 71 | `00000000000000000000000000000000` | `0ab2fbf3f2013281420fd2ab682e4653` |
| `0x6018dfb7` | 39 | `00000000000000000000000000000000` | `f053fd0596f968be6808fb01f00afb01` |
| `0x6018dfdf` | 1 | `00` | `01` |
| `0x6018dfe1` | 5 | `0000000000` | `f108010698` |
| `0x6018dfe7` | 13 | `00000000000000000000000000` | `f09dfdcb46029b9be707b0bde8` |
| `0x6018dff5` | 6 | `000000000000` | `0ff0bd4a4a4a` |
| `0x6018dffc` | 11 | `0000000000000000000000` | `b0b502af0d4c0e4dd4f8a8` |
| `0x6018e008` | 16 | `00000000000000000000000000000000` | `10b10168a94212d08c201cf7a7fd0146` |
| `0x6018e019` | 3 | `000000` | `2061b1` |
| `0x6018e01d` | 27 | `00000000000000000000000000000000` | `228c2a02d088540132fae74ff4804088` |
| `0x6018e039` | 1 | `00` | `27` |
| `0x6018e03b` | 5 | `0000000000` | `2031535450` |
| `0x6018e041` | 3 | `000000` | `7a4ff4` |
| `0x6018e045` | 3 | `000000` | `4121fa` |
| `0x6018e049` | 13 | `00000000000000000000000000` | `f07047b0b502af8188c2884ff4` |
| `0x6018e057` | 27 | `00000000000000000000000000000000` | `44914238bf0a46037a24fa03f39c18cd` |
| `0x6018e073` | 5 | `0000000000` | `4f88bfc3f5` |
| `0x6018e079` | 39 | `00000000000000000000000000000000` | `42c280b0bd838802fb013181f30f0181` |
| `0x6018e0a1` | 13 | `00000000000000000000000000` | `d97047b0b502afc48885884ff4` |
| `0x6018e0af` | 23 | `00000000000000000000000000000000` | `43027223fa02f223fa01f12c1b6243b2` |
| `0x6018e0c7` | 11 | `0000000000000000000000` | `21c180bde8b040fff7bdbf` |
| `0x6018e0d3` | 1 | `00` | `f0` |
| `0x6018e0d5` | 9 | `000000000000000000` | `b8bcb504af01a90446` |
| `0x6018e0df` | 13 | `00000000000000000000000000` | `f04bf80146607a78b1227a4ff4` |
| `0x6018e0ed` | 27 | `00000000000000000000000000000000` | `4323fa02f26423b2fbf3f2019b013293` |
| `0x6018e109` | 3 | `000000` | `21a288` |
| `0x6018e10d` | 30 | `00000000000000000000000000000000` | `2afad041b104eb41039d89954203d9dd` |
| `0x6018e12c` | 10 | `00000000000000000000` | `c281bcbd2046bde8bc40` |
| `0x6018e137` | 17 | `00000000000000000000000000000000` | `f010b8dcb504af0446407a48b101a920` |
| `0x6018e149` | 11 | `0000000000000000000000` | `f016f801462046bde8dc40` |
| `0x6018e155` | 17 | `00000000000000000000000000000000` | `f001b8dcbdd0b502af427a4b1c934205` |
| `0x6018e167` | 29 | `00000000000000000000000000000000` | `eb41010c8acc811946f6e7511e4172d0` |
| `0x6018e185` | 3 | `000000` | `f10e0c` |
| `0x6018e189` | 7 | `00000000000000` | `254ff0ff364ff0` |
| `0x6018e191` | 45 | `00000000000000000000000000000000` | `08ae450bd03cf815308488e21a38bf1a` |
| `0x6018e1bf` | 18 | `00000000000000000000000000000000` | `07bcb0dff8a0a289460546a7491646da` |
| `0x6018e1d2` | 7 | `00000000000000` | `884208d10af190` |
| `0x6018e1db` | 5 | `0000000000` | `f047f90446` |
| `0x6018e1e1` | 5 | `0000000000` | `2818bf0124` |
| `0x6018e1e7` | 1 | `00` | `e0` |
| `0x6018e1e9` | 14 | `0000000000000000000000000000` | `24012d08bfb9f10a0f2ad09af8b9` |
| `0x6018e1f8` | 2 | `0000` | `0238` |
| `0x6018e1fb` | 15 | `000000000000000000000000000000` | `f012fc09d12846494632463cb0bde8` |
| `0x6018e20b` | 13 | `00000000000000000000000000` | `07bde8f04003f0d8b8fff7f2fe` |
| `0x6018e219` | 1 | `00` | `28` |
| `0x6018e21b` | 21 | `00000000000000000000000000000000` | `f0b5808046012d2cd1b9f10f0f29d801` |
| `0x6018e231` | 6 | `000000000000` | `fa09f122ea01` |
| `0x6018e238` | 15 | `000000000000000000000000000000` | `feb111421fd0012e40f0b980a8f80c` |
| `0x6018e248` | 23 | `00000000000000000000000000000000` | `b5e0012ed2d8b6fa86f09af8ba104009` |
| `0x6018e260` | 3 | `000000` | `9af8b9` |
| `0x6018e264` | 2 | `0000` | `0138` |
| `0x6018e267` | 8 | `0000000000000000` | `f0dcfbc3d19af8b8` |
| `0x6018e271` | 3 | `000000` | `28bfd0` |
| `0x6018e275` | 8 | `0000000000000000` | `f014f9bce7a8f80c` |
| `0x6018e27e` | 3 | `000000` | `9af8b9` |
| `0x6018e282` | 2 | `0000` | `0138` |
| `0x6018e285` | 17 | `00000000000000000000000000000000` | `f0cdfb40f07e80b9f10f0f11d8012d08` |
| `0x6018e297` | 5 | `0000000000` | `2e0dd1b9f1` |
| `0x6018e29d` | 15 | `000000000000000000000000000000` | `0f18bfb9f1030f58d10120b8f80c10` |
| `0x6018e2ad` | 8 | `0000000000000000` | `fa09f00843a8f80c` |
| `0x6018e2b6` | 3 | `000000` | `9af8b8` |
| `0x6018e2ba` | 18 | `00000000000000000000000000000000` | `022820d0d8bb012d61d1b9f1030f18bf` |
| `0x6018e2cd` | 3 | `000000` | `0f5bd1` |
| `0x6018e2d1` | 8 | `0000000000000000` | `2e40f07080daf8a0` |
| `0x6018e2da` | 12 | `000000000000000000000000` | `08a902aa01abfff7a2fc0126` |
| `0x6018e2e7` | 5 | `0000000000` | `2866d40198` |
| `0x6018e2ed` | 5 | `0000000000` | `2863d0b9f1` |
| `0x6018e2f3` | 3 | `000000` | `0f65d0` |
| `0x6018e2f7` | 4 | `00000000` | `2088f80a` |
| `0x6018e2fc` | 8 | `0000000000000000` | `02207be0012d01d1` |
| `0x6018e305` | 25 | `00000000000000000000000000000000` | `2e56d10126042d18bf022d52d0012d38` |
| `0x6018e31f` | 12 | `000000000000000000000000` | `fa09f010f0cb0f2fd098f80a` |
| `0x6018e32d` | 26 | `00000000000000000000000000000000` | `284ad098f809104c1c4ee0012d0bd002` |
| `0x6018e348` | 19 | `00000000000000000000000000000000` | `40b340463146fff79efe2ee07eb117e0` |
| `0x6018e35d` | 43 | `00000000000000000000000000000000` | `28b1d0b9f1070fa9d8012101fa09f111` |
| `0x6018e389` | 6 | `000000000000` | `2615e09af8ba` |
| `0x6018e391` | 3 | `000000` | `2859d0` |
| `0x6018e395` | 4 | `00000000` | `2088f809` |
| `0x6018e39a` | 5 | `0000000000` | `0ae098f808` |
| `0x6018e3a0` | 6 | `000000000000` | `4ff4807121fa` |
| `0x6018e3a7` | 11 | `0000000000000000000000` | `f03146421c4046fff766fe` |
| `0x6018e3b3` | 11 | `0000000000000000000000` | `f075f8012630463cb0bde8` |
| `0x6018e3bf` | 13 | `00000000000000000000000000` | `07f0bd012018e0daf8a4100422` |
| `0x6018e3cd` | 9 | `000000000000000000` | `24052938bf02fa01f4` |
| `0x6018e3d7` | 11 | `0000000000000000000000` | `28054618bf08f10e05b9f1` |
| `0x6018e3e3` | 15 | `000000000000000000000000000000` | `0f14d0b9f1030f0ad0b9f1070fe2d1` |
| `0x6018e3f3` | 8 | `0000000000000000` | `2818bf01208af8b8` |
| `0x6018e3fd` | 8 | `0000000000000000` | `f050f8dae7daf8a0` |
| `0x6018e406` | 10 | `00000000000000000000` | `21462a46fef7c5fdd3e7` |
| `0x6018e411` | 3 | `000000` | `f0ccf8` |
| `0x6018e415` | 6 | `000000000000` | `28cfd0daf8a0` |
| `0x6018e41c` | 15 | `000000000000000000000000000000` | `21462a46012302f013fcc7e798f809` |
| `0x6018e42c` | 2 | `0000` | `0126` |
| `0x6018e42f` | 17 | `00000000000000000000000000000000` | `28c2d088f80a6061e74046fff74cfeb8` |
| `0x6018e441` | 4 | `00000000` | `208af8b8` |
| `0x6018e446` | 5 | `0000000000` | `b4e798f809` |
| `0x6018e44d` | 21 | `00000000000000000000000000000000` | `28b0d008a94046fff790fe01464046ff` |
| `0x6018e463` | 1 | `00` | `bf` |
| `0x6018e465` | 1 | `00` | `27` |
| `0x6018e467` | 7 | `00000000000000` | `20574549564168` |
| `0x6018e46f` | 27 | `00000000000000000000000000000000` | `290bd4312909d8c2683ab1806828b192` |
| `0x6018e48b` | 3 | `000000` | `207047` |
| `0x6018e48f` | 26 | `00000000000000000000000000000000` | `680249401ab0fa80f040097047280419` |
| `0x6018e4aa` | 9 | `000000000000000000` | `fff7dfff40b1d4f89c` |
| `0x6018e4b4` | 16 | `00000000000000000000000000000000` | `d4f8941002689268bde8d0401047d0bd` |
| `0x6018e4c5` | 1 | `00` | `27` |
| `0x6018e4c7` | 3 | `000000` | `20b0f1` |
| `0x6018e4cb` | 37 | `00000000000000000000000000000000` | `5f02d30e4988420bd30d49884202d30d` |
| `0x6018e4f1` | 1 | `00` | `21` |
| `0x6018e4f3` | 9 | `000000000000000000` | `22b0f1024f38bf0122` |
| `0x6018e4fd` | 8 | `0000000000000000` | `2848bf012101ea02` |
| `0x6018e506` | 2 | `0000` | `7047` |
| `0x6018e50a` | 2 | `0000` | `0820` |
| `0x6018e50e` | 2 | `0000` | `2020` |
| `0x6018e512` | 30 | `00000000000000000000000000000000` | `30200a782ab10378934202d101310130` |
| `0x6018e531` | 13 | `00000000000000000000000000` | `0328b10a68904203d049688842` |
| `0x6018e53f` | 1 | `00` | `d0` |
| `0x6018e541` | 46 | `00000000000000000000000000000000` | `207047b0b502af456a2846fff7bcff78` |
| `0x6018e570` | 2 | `0000` | `08b1` |
| `0x6018e573` | 15 | `000000000000000000000000000000` | `20b0bd6468d5f8dc502046fff7a3ff` |
| `0x6018e583` | 23 | `00000000000000000000000000000000` | `28f5d0312df3d8a06850f825402046ff` |
| `0x6018e59b` | 1 | `00` | `e0` |
| `0x6018e59d` | 7 | `00000000000000` | `242046fff792ff` |
| `0x6018e5a5` | 11 | `0000000000000000000000` | `2818bf2046b0bdb0b502af` |
| `0x6018e5b1` | 47 | `00000000000000000000000000000000` | `f030f8134890f8bb20f2b91249022212` |
| `0x6018e5e1` | 35 | `00000000000000000000000000000000` | `221cb120cb013c2a44fae789688a4206` |
| `0x6018e605` | 1 | `00` | `27` |
| `0x6018e607` | 1 | `00` | `20` |
| `0x6018e609` | 8 | `0000000000000000` | `0b19604346575803` |
| `0x6018e612` | 1 | `00` | `01` |
| `0x6018e614` | 16 | `00000000000000000000000000000000` | `0c480d49d0f890208a4210d0d0b502af` |
| `0x6018e625` | 1 | `00` | `22` |
| `0x6018e627` | 31 | `00000000000000000000000000000000` | `232c2b04d0c418013384f89020f8e74f` |
| `0x6018e647` | 1 | `00` | `bf` |
| `0x6018e649` | 1 | `00` | `27` |
| `0x6018e64b` | 36 | `00000000000000000000000000000000` | `2057454956f0b503af4df8048d984615` |
| `0x6018e670` | 56 | `00000000000000000000000000000000` | `0d4ad2f8b0300bb1a34202d92346c2f8` |
| `0x6018e6a9` | 1 | `00` | `27` |
| `0x6018e6ab` | 37 | `00000000000000000000000000000000` | `20c16a79b190f8282062b1496c074a91` |
| `0x6018e6d1` | 5 | `0000000000` | `f00ab87047` |
| `0x6018e6d7` | 32 | `00000000000000000000000000000000` | `bf3f5919604159196005cd1860fbac19` |
| `0x6018e6f8` | 33 | `00000000000000000000000000000000` | `fff7b8fec0b1d6f89c40206841692046` |
| `0x6018e71a` | 8 | `0000000000000000` | `072808d8012101fa` |
| `0x6018e723` | 13 | `00000000000000000000000000` | `f010f0e20f02d06868a04209d0` |
| `0x6018e731` | 12 | `000000000000000000000000` | `204ff0ff31c6e92510a6f8b8` |
| `0x6018e73e` | 12 | `000000000000000000000000` | `5df804bbf0bd284621460122` |
| `0x6018e74b` | 6 | `000000000000` | `f007f996f8b9` |
| `0x6018e752` | 27 | `00000000000000000000000000000000` | `e96b421f022a02d23129e8d803e00728` |
| `0x6018e76f` | 13 | `00000000000000000000000000` | `28ded02068826820469047d9e7` |
| `0x6018e77d` | 1 | `00` | `27` |
| `0x6018e77f` | 7 | `00000000000000` | `20f0b503af2de9` |
| `0x6018e787` | 41 | `00000000000000000000000000000000` | `0f8bb0044677f718f8fff740ffe56a5d` |
| `0x6018e7b1` | 1 | `00` | `26` |
| `0x6018e7b3` | 4 | `00000000` | `2194f828` |
| `0x6018e7b8` | 24 | `00000000000000000000000000000000` | `7db170b169b1fff7f5fe40b101964ff0` |
| `0x6018e7d1` | 1 | `00` | `0a` |
| `0x6018e7d3` | 6 | `000000000000` | `252de094f828` |
| `0x6018e7da` | 26 | `00000000000000000000000000000000` | `7db170b11eb9686c5349884209d1fff7` |
| `0x6018e7f5` | 9 | `000000000000000000` | `254ff0010a18e02046` |
| `0x6018e7ff` | 21 | `00000000000000000000000000000000` | `f09df848b1fff7d2fe30b101964ff006` |
| `0x6018e815` | 5 | `0000000000` | `0a0ae02046` |
| `0x6018e81b` | 3 | `000000` | `f08ff8` |
| `0x6018e81f` | 9 | `000000000000000000` | `2868d04ff001084ff0` |
| `0x6018e829` | 1 | `00` | `0a` |
| `0x6018e82b` | 5 | `0000000000` | `2501964ff0` |
| `0x6018e831` | 3 | `000000` | `09dff8` |
| `0x6018e835` | 6 | `000000000000` | `b166680bf190` |
| `0x6018e83c` | 22 | `00000000000000000000000000000000` | `fff716fe18b19bf8b91088453bd010b1` |
| `0x6018e853` | 3 | `000000` | `2002a9` |
| `0x6018e857` | 8 | `0000000000000000` | `22052a03d041f822` |
| `0x6018e860` | 8 | `0000000000000000` | `0132f9e7c0200a90` |
| `0x6018e869` | 13 | `00000000000000000000000000` | `9509214ff4a070099018200890` |
| `0x6018e877` | 13 | `00000000000000000000000000` | `2007903068036802aa30469847` |
| `0x6018e885` | 20 | `00000000000000000000000000000000` | `284ad40546312847d8b06829498bf8b9` |
| `0x6018e89a` | 2 | `0000` | `0160` |
| `0x6018e89d` | 15 | `000000000000000000000000000000` | `218bf8b810cbe92550cbf89c60baf1` |
| `0x6018e8ad` | 19 | `00000000000000000000000000000000` | `0f02d0019807f046f830682946426a30` |
| `0x6018e8c1` | 5 | `0000000000` | `9d20463146` |
| `0x6018e8c7` | 1 | `00` | `22` |
| `0x6018e8c9` | 5 | `0000000000` | `f048f8baf1` |
| `0x6018e8cf` | 25 | `00000000000000000000000000000000` | `0f04d005f063ff10b3046220e01db120` |
| `0x6018e8e9` | 17 | `00000000000000000000000000000000` | `0f0bd020460cf005fa14e020460bb0bd` |
| `0x6018e8fb` | 14 | `0000000000000000000000000000` | `0fbde8f040fff7f2be606bcbf8a0` |
| `0x6018e90a` | 11 | `0000000000000000000000` | `dbf89410e06a406dcbf8a4` |
| `0x6018e916` | 12 | `000000000000000000000000` | `30688268304690470bb0bde8` |
| `0x6018e923` | 3 | `000000` | `0ff0bd` |
| `0x6018e927` | 13 | `00000000000000000000000000` | `bffbac1960415919603f591960` |
| `0x6018e935` | 1 | `00` | `27` |
| `0x6018e937` | 11 | `0000000000000000000000` | `202804196090f828200146` |
| `0x6018e943` | 36 | `00000000000000000000000000000000` | `203ab1c96a29b1486c0249401ab0fa80` |
| `0x6018e968` | 4 | `00000000` | `20b1c068` |
| `0x6018e96d` | 2 | `0000` | `f001` |
| `0x6018e970` | 2 | `0000` | `9042` |
| `0x6018e973` | 5 | `0000000000` | `d170472420` |
| `0x6018e979` | 57 | `00000000000000000000000000000000` | `2a08bf28200a681258084619461047d0` |
| `0x6018e9b3` | 15 | `000000000000000000000000000000` | `f045f80446fff784f920464ff00451` |
| `0x6018e9c3` | 15 | `000000000000000000000000000000` | `f04df82046ac2146226ff07f434ff4` |
| `0x6018e9d3` | 3 | `000000` | `79cde9` |
| `0x6018e9d7` | 1 | `00` | `95` |
| `0x6018e9d9` | 17 | `00000000000000000000000000000000` | `f099f80c4d3eb12046ac2176222b46cd` |
| `0x6018e9eb` | 1 | `00` | `96` |
| `0x6018e9ed` | 5 | `0000000000` | `f08ff8b8f1` |
| `0x6018e9f3` | 5 | `0000000000` | `0f09d04ff4` |
| `0x6018e9f9` | 3 | `000000` | `70cde9` |
| `0x6018e9fd` | 9 | `000000000000000000` | `08ac218a222b462046` |
| `0x6018ea07` | 12 | `000000000000000000000000` | `f082f8bde80c0bf0bd8c8c8c` |
| `0x6018ea15` | 5 | `0000000000` | `21425c0131` |
| `0x6018ea1b` | 33 | `00000000000000000000000000000000` | `2afbd1481e7047b0fa80f04009204001` |
| `0x6018ea3d` | 15 | `000000000000000000000000000000` | `f010b81c214ff490726e2370472046` |
| `0x6018ea4d` | 13 | `00000000000000000000000000` | `f008b8b8ee411a21ee021a81ee` |
| `0x6018ea5b` | 11 | `0000000000000000000000` | `0a7047d4d4b0b502af0446` |
| `0x6018ea67` | 11 | `0000000000000000000000` | `680d46b0f5207f02d32046` |
| `0x6018ea73` | 31 | `00000000000000000000000000000000` | `f00ff828461bf70af920680130206003` |
| `0x6018ea93` | 15 | `000000000000000000000000000000` | `20d0b502af04461af7bdfd1af7cbfd` |
| `0x6018eaa3` | 7 | `00000000000000` | `28fbd01af7a7fd` |
| `0x6018eaab` | 63 | `00000000000000000000000000000000` | `202060d0bdf0b503af2de9e00f8b4604` |
| `0x6018eaeb` | 3 | `000000` | `25cde9` |
| `0x6018eaef` | 9 | `000000000000000000` | `651af794ff705d0135` |
| `0x6018eaf9` | 10 | `00000000000000000000` | `28fbd1e81c216801eb90` |
| `0x6018eb04` | 22 | `00000000000000000000000000000000` | `03302060bde80e0ff0bddfb506affc68` |
| `0x6018eb1b` | 29 | `00000000000000000000000000000000` | `340823fff7c7ffdfbdf0b503af4df804` |
| `0x6018eb39` | 45 | `00000000000000000000000000000000` | `ea021061f3dd3631182846fff78cff64` |
| `0x6018eb67` | 2 | `0000` | `ebd1` |
| `0x6018eb6a` | 10 | `00000000000000000000` | `01f00703012404fa03f3` |
| `0x6018eb75` | 31 | `00000000000000000000000000000000` | `2a90f8281041ea030408bf21ea030480` |
| `0x6018eb95` | 3 | `000000` | `207047` |
| `0x6018eb99` | 2 | `0000` | `ebd1` |
| `0x6018eb9c` | 7 | `00000000000000` | `01f0070190f828` |
| `0x6018eba4` | 2 | `0000` | `c840` |
| `0x6018eba7` | 2 | `0000` | `f001` |
| `0x6018ebaa` | 8 | `0000000000000000` | `7047f0b503af2de9` |
| `0x6018ebb3` | 11 | `0000000000000000000000` | `0f95b08a46ff2128b1baf1` |
| `0x6018ebbf` | 5 | `0000000000` | `0f1cbf1446` |
| `0x6018ebc5` | 9 | `000000000000000000` | `2a04d148b215b0bde8` |
| `0x6018ebcf` | 7 | `00000000000000` | `0ff0bd06462068` |
| `0x6018ebd7` | 19 | `00000000000000000000000000000000` | `28f6d0a16809b1ff21f2e7d6f808b031` |
| `0x6018ebeb` | 19 | `00000000000000000000000000000000` | `0f01d009b9f5e709b18842f2d0baf816` |
| `0x6018ebff` | 11 | `0000000000000000000000` | `0fedd0b9f1800fead8daf8` |
| `0x6018ec0b` | 3 | `000000` | `80b8f1` |
| `0x6018ec0f` | 12 | `000000000000000000000000` | `0fe5d0b5488045e2d89af81b` |
| `0x6018ec1c` | 7 | `00000000000000` | `6428ded89af81d` |
| `0x6018ec24` | 7 | `00000000000000` | `6428dad89af81e` |
| `0x6018ec2c` | 7 | `00000000000000` | `6428d6d89af81f` |
| `0x6018ec34` | 15 | `000000000000000000000000000000` | `6428d2d89af820106429ced89af821` |
| `0x6018ec44` | 62 | `00000000000000000000000000000000` | `6428cad89af81c20012ac6d89af82220` |
| `0x6018ec83` | 15 | `000000000000000000000000000000` | `2a12d492b27f2a0fd8baf912300993` |
| `0x6018ec93` | 35 | `00000000000000000000000000000000` | `2b1a4609d4baf9143008937f2b1a4603` |
| `0x6018ecb7` | 9 | `000000000000000000` | `293ff491af9af92620` |
| `0x6018ecc1` | 18 | `00000000000000000000000000000000` | `2a3ff58cafd2b291423ff688afb8b1da` |
| `0x6018ecd5` | 1 | `00` | `28` |
| `0x6018ecd7` | 17 | `00000000000000000000000000000000` | `f0b080daf8081007918142c0f0aa8041` |
| `0x6018ece9` | 3 | `000000` | `f0fbfa` |
| `0x6018eced` | 1 | `00` | `28` |
| `0x6018ecef` | 7 | `00000000000000` | `f0a48007984146` |
| `0x6018ecf7` | 3 | `000000` | `f0f4fa` |
| `0x6018ecfb` | 1 | `00` | `28` |
| `0x6018ecfd` | 17 | `00000000000000000000000000000000` | `f09d80bbf1800f3ff66bafcb453ff668` |
| `0x6018ed0f` | 1 | `00` | `20` |
| `0x6018ed11` | 19 | `00000000000000000000000000000000` | `21102903d00baa50540131f9e708fb09` |
| `0x6018ed25` | 29 | `00000000000000000000000000000000` | `20079006900698584580f08680316807` |
| `0x6018ed43` | 13 | `00000000000000000000000000` | `0fb2d482790f2aafd890f90520` |
| `0x6018ed51` | 7 | `00000000000000` | `2a72d071d48068` |
| `0x6018ed59` | 15 | `000000000000000000000000000000` | `286ed0079a8a58111880f08d80daf8` |
| `0x6018ed69` | 9 | `000000000000000000` | `10b2fbf1f808fb1123` |
| `0x6018ed73` | 11 | `0000000000000000000000` | `2b61d10244049b9a425dd8` |
| `0x6018ed7f` | 3 | `000000` | `f0b0fa` |
| `0x6018ed83` | 6 | `000000000000` | `2859d0baf816` |
| `0x6018ed8a` | 9 | `000000000000000000` | `8045bff427af4fead8` |
| `0x6018ed94` | 35 | `00000000000000000000000000000000` | `0ba901230a5c08f0070103fa01f11142` |
| `0x6018edb8` | 7 | `00000000000000` | `014238d19af824` |
| `0x6018edc0` | 7 | `00000000000000` | `c00734d19af81c` |
| `0x6018edc9` | 16 | `00000000000000000000000000000000` | `28099803b210d0089abaf910109af81a` |
| `0x6018edda` | 2 | `0000` | `12b2` |
| `0x6018eddd` | 12 | `000000000000000000000000` | `92059a09f0a0fe0590baf812` |
| `0x6018edea` | 32 | `00000000000000000000000000000000` | `9af81850099009e05ffa89f083423ff7` |
| `0x6018ee0b` | 2 | `0000` | `eb40` |
| `0x6018ee0e` | 3 | `000000` | `01eb80` |
| `0x6018ee12` | 47 | `00000000000000000000000000000000` | `099909b28842fff648afbaf914108842` |
| `0x6018ee42` | 5 | `0000000000` | `10b99af819` |
| `0x6018ee49` | 4 | `00000000` | `b39af824` |
| `0x6018ee4e` | 7 | `00000000000000` | `80071ad4baf816` |
| `0x6018ee57` | 9 | `000000000000000000` | `22904217d07f2a01d9` |
| `0x6018ee61` | 25 | `00000000000000000000000000000000` | `2308e00aebd20102f0070391f82810d9` |
| `0x6018ee7b` | 19 | `00000000000000000000000000000000` | `2becd0a3e6f821a1e6fa219fe6fb219d` |
| `0x6018ee8f` | 6 | `000000000000` | `0f06d0baf816` |
| `0x6018ee96` | 10 | `00000000000000000000` | `6168814203d2fc2193e6` |
| `0x6018eea1` | 3 | `000000` | `2191e6` |
| `0x6018eea5` | 1 | `00` | `20` |
| `0x6018eea7` | 15 | `000000000000000000000000000000` | `21102903d00baa50540131f9e7daf8` |
| `0x6018eeb7` | 3 | `000000` | `e0d6f8` |
| `0x6018eebb` | 7 | `00000000000000` | `804ff0010cbbf1` |
| `0x6018eec3` | 35 | `00000000000000000000000000000000` | `0f12d058f80c3b0ba9abf1010bb3fbfe` |
| `0x6018eee7` | 4 | `00000000` | `bf40420f` |
| `0x6018eeec` | 10 | `00000000000000000000` | `daf80c100aa809f06cfd` |
| `0x6018eef7` | 19 | `00000000000000000000000000000000` | `2005900890b0680899814280f0b38108` |
| `0x6018ef0b` | 1 | `00` | `10` |
| `0x6018ef0d` | 8 | `0000000000000000` | `eb4009306850f829` |
| `0x6018ef16` | 7 | `00000000000000` | `b0fbf1f59af81d` |
| `0x6018ef1e` | 2 | `0000` | `0995` |
| `0x6018ef21` | 6 | `000000000000` | `2847d09af823` |
| `0x6018ef28` | 2 | `0000` | `0995` |
| `0x6018ef2b` | 7 | `00000000000000` | `2842d050462946` |
| `0x6018ef33` | 9 | `000000000000000000` | `f0c2f90995e0bb0aa8` |
| `0x6018ef3d` | 19 | `00000000000000000000000000000000` | `f0faf99af81d100995884234d29af823` |
| `0x6018ef51` | 36 | `00000000000000000000000000000000` | `f0bbf905f0070101220bab02fa01f8ea` |
| `0x6018ef76` | 16 | `00000000000000000000000000000000` | `0999814216d2099801214fead00c8028` |
| `0x6018ef87` | 2 | `0000` | `f007` |
| `0x6018ef8a` | 2 | `0000` | `01fa` |
| `0x6018ef8d` | 25 | `00000000000000000000000000000000` | `f005d20aeb0c0191f82810084206d10b` |
| `0x6018efa7` | 8 | `0000000000000000` | `f05b810ba94bea08` |
| `0x6018efb0` | 7 | `00000000000000` | `099588549af81f` |
| `0x6018efb8` | 6 | `000000000000` | `c0b150462946` |
| `0x6018efbf` | 7 | `00000000000000` | `f07cf998b90aa8` |
| `0x6018efc7` | 20 | `00000000000000000000000000000000` | `f0b5f99af81f1088420cd2099a01210b` |
| `0x6018efdc` | 2 | `0000` | `01fa` |
| `0x6018efdf` | 7 | `00000000000000` | `f0d1085a5c22ea` |
| `0x6018efe8` | 7 | `00000000000000` | `58542ce19af81e` |
| `0x6018eff0` | 6 | `000000000000` | `80b350462946` |
| `0x6018eff7` | 7 | `00000000000000` | `f060f958bb0aa8` |
| `0x6018efff` | 14 | `0000000000000000000000000000` | `f099f99af81e10884224d2baf816` |
| `0x6018f00e` | 62 | `00000000000000000000000000000000` | `01218ab282421ed8099a12fa81f292fb` |
| `0x6018f04d` | 17 | `00000000000000000000000000000000` | `f0fe800131dde74ff0ff3b306850f829` |
| `0x6018f05f` | 2 | `0000` | `eb89` |
| `0x6018f062` | 23 | `00000000000000000000000000000000` | `02918168069190f80690017907914179` |
| `0x6018f07a` | 4 | `00000000` | `039158b1` |
| `0x6018f07f` | 5 | `0000000000` | `f054f940b9` |
| `0x6018f085` | 7 | `00000000000000` | `f059f9baf91420` |
| `0x6018f08d` | 15 | `000000000000000000000000000000` | `92079a09f048fd07909af81880b8f1` |
| `0x6018f09d` | 3 | `000000` | `0f08d0` |
| `0x6018f0a1` | 8 | `0000000000000000` | `f043f928b908eb48` |
| `0x6018f0aa` | 11 | `0000000000000000000000` | `079901eb800107919af81b` |
| `0x6018f0b6` | 5 | `0000000000` | `08b39af823` |
| `0x6018f0bc` | 2 | `0000` | `f0b1` |
| `0x6018f0bf` | 7 | `00000000000000` | `f034f9d8b90aa8` |
| `0x6018f0c7` | 17 | `00000000000000000000000000000000` | `f035f99af81b10884214d29af823100a` |
| `0x6018f0d9` | 19 | `00000000000000000000000000000000` | `f0f7f8baf914209af81ac0baf91010ba` |
| `0x6018f0ed` | 24 | `00000000000000000000000000000000` | `92079a50fa82f2604609f015fd079003` |
| `0x6018f107` | 6 | `000000000000` | `283ed09af823` |
| `0x6018f10e` | 8 | `0000000000000000` | `d8b3504629460422` |
| `0x6018f117` | 9 | `000000000000000000` | `f0f9f8c146a8bb0aa8` |
| `0x6018f121` | 32 | `00000000000000000000000000000000` | `f008f99af82010c14688422dd2069814` |
| `0x6018f142` | 5 | `0000000000` | `07988df84c` |
| `0x6018f148` | 11 | `0000000000000000000000` | `029812904fea18208df84e` |
| `0x6018f154` | 37 | `00000000000000000000000000000000` | `12a9484609f032fb9af8232001201190` |
| `0x6018f17a` | 12 | `000000000000000000000000` | `494588bf8946814528bf8146` |
| `0x6018f187` | 6 | `000000000000` | `e0c1469af821` |
| `0x6018f18e` | 8 | `0000000000000000` | `90b1504629460822` |
| `0x6018f197` | 7 | `00000000000000` | `f0b9f860b90aa8` |
| `0x6018f19f` | 29 | `00000000000000000000000000000000` | `f0c9f89af82110884205d2dae901120a` |
| `0x6018f1bd` | 6 | `000000000000` | `10099a28f0ff` |
| `0x6018f1c4` | 20 | `00000000000000000000000000000000` | `514322680ceb4c0342f8231002eb8301` |
| `0x6018f1d9` | 39 | `00000000000000000000000000000000` | `0f8a715ffa89f20cf1010940ea020806` |
| `0x6018f201` | 3 | `000000` | `f09bf8` |
| `0x6018f205` | 13 | `00000000000000000000000000` | `92022252fa85f209f08afcdaf8` |
| `0x6018f213` | 35 | `00000000000000000000000000000000` | `10226809eb490301fb0bf142f8231002` |
| `0x6018f237` | 23 | `00000000000000000000000000000000` | `20c87105980230059001e0cdf8149008` |
| `0x6018f24f` | 10 | `00000000000000000000` | `0f3ff502af0ba942ea03` |
| `0x6018f25a` | 3 | `000000` | `01f80c` |
| `0x6018f25e` | 7 | `00000000000000` | `fbe60ba940ea0e` |
| `0x6018f266` | 3 | `000000` | `01f80c` |
| `0x6018f26a` | 14 | `0000000000000000000000000000` | `a3e60598a060204609f0d2fa10b1` |
| `0x6018f279` | 8 | `0000000000000000` | `20a060afe49af822` |
| `0x6018f282` | 8 | `0000000000000000` | `20b120460af062f8` |
| `0x6018f28b` | 11 | `0000000000000000000000` | `28f4d19af9191031b1daf8` |
| `0x6018f297` | 7 | `00000000000000` | `2020460af08af8` |
| `0x6018f29f` | 11 | `0000000000000000000000` | `28ead12046012109f02dfb` |
| `0x6018f2ab` | 1 | `00` | `21` |
| `0x6018f2ad` | 36 | `00000000000000000000000000000000` | `283ff48baca1600146fff787bc90f824` |
| `0x6018f2d2` | 4 | `00000000` | `09f082fb` |
| `0x6018f2d7` | 17 | `00000000000000000000000000000000` | `1bb0f1ff3fc8bf0130d0bd89b1024678` |
| `0x6018f2e9` | 31 | `00000000000000000000000000000000` | `208a420bd8c2eb02124b0803eb8202b2` |
| `0x6018f309` | 24 | `00000000000000000000000000000000` | `207047b0b502af14460546fff73bfc08` |
| `0x6018f322` | 27 | `00000000000000000000000000000000` | `204018bf0120b0bd504629460122fff7` |
| `0x6018f33e` | 106 | `00000000000000000000000000000000` | `baf91010baf912307047f0b503af4df8` |
| `0x6018f3a9` | 1 | `00` | `68` |
| `0x6018f3ab` | 1 | `00` | `21` |
| `0x6018f3ad` | 3 | `000000` | `f0b0b8` |
| `0x6018f3b1` | 3 | `000000` | `680121` |
| `0x6018f3b5` | 3 | `000000` | `f0acb8` |
| `0x6018f3b9` | 3 | `000000` | `680221` |
| `0x6018f3bd` | 13 | `00000000000000000000000000` | `f0a8b8f0b503af2de9f80f404b` |
| `0x6018f3cb` | 17 | `00000000000000000000000000000000` | `684049d3f8bc208a420fbfd3f8c4804f` |
| `0x6018f3dd` | 17 | `00000000000000000000000000000000` | `08c3e92f18c3f8c480036c022b1dd8b8` |
| `0x6018f3ef` | 5 | `0000000000` | `0f1ad0d8f8` |
| `0x6018f3f5` | 41 | `00000000000000000000000000000000` | `10374a914215d1d8f80810994211d14f` |
| `0x6018f41f` | 3 | `000000` | `21c8f8` |
| `0x6018f423` | 3 | `000000` | `102d49` |
| `0x6018f427` | 7 | `00000000000000` | `e02b4905b0bde8` |
| `0x6018f42f` | 5 | `0000000000` | `0fbde8f040` |
| `0x6018f435` | 5 | `0000000000` | `f014bacde9` |
| `0x6018f43b` | 9 | `000000000000000000` | `20284808f1100ad0f8` |
| `0x6018f445` | 15 | `000000000000000000000000000000` | `b00120b0f1ff3f2fdd0290b0fa80f0` |
| `0x6018f455` | 12 | `000000000000000000000000` | `244ff0240946090396d8f80c` |
| `0x6018f462` | 12 | `000000000000000000000000` | `844220d22868016d28468847` |
| `0x6018f46f` | 4 | `00000000` | `6810f809` |
| `0x6018f475` | 12 | `000000000000000000000000` | `2818bf0120864210d05af824` |
| `0x6018f482` | 14 | `0000000000000000000000000000` | `58450cd00490fdf7dafa28682146` |
| `0x6018f491` | 29 | `00000000000000000000000000000000` | `230669284604aab047039efdf7defa09` |
| `0x6018f4af` | 7 | `00000000000000` | `99012081f83504` |
| `0x6018f4b7` | 3 | `000000` | `20c8f8` |
| `0x6018f4bc` | 4 | `00000000` | `09490198` |
| `0x6018f4c1` | 7 | `00000000000000` | `f0cef905b0bde8` |
| `0x6018f4c9` | 3 | `000000` | `0ff0bd` |
| `0x6018f4cd` | 1 | `00` | `27` |
| `0x6018f4cf` | 41 | `00000000000000000000000000000000` | `2031444e524f444e55e8061960f80619` |
| `0x6018f4f9` | 1 | `00` | `21` |
| `0x6018f4fb` | 47 | `00000000000000000000000000000000` | `91024a034b21465af737fcdcbd640619` |
| `0x6018f52b` | 13 | `00000000000000000000000000` | `23c4e92f23c4f8c430036c022b` |
| `0x6018f539` | 31 | `00000000000000000000000000000000` | `f24c81059182694ff48761039303fb01` |
| `0x6018f559` | 1 | `00` | `0f` |
| `0x6018f55b` | 8 | `0000000000000000` | `f042810290d4f8c4` |
| `0x6018f564` | 10 | `00000000000000000000` | `40b94ff404701bf7fbfa` |
| `0x6018f56f` | 4 | `00000000` | `28c4f8c4` |
| `0x6018f575` | 7 | `00000000000000` | `f0408104464846` |
| `0x6018f57d` | 9 | `000000000000000000` | `f075f921460694e060` |
| `0x6018f587` | 25 | `00000000000000000000000000000000` | `240df13808a04909680b91844210d20b` |
| `0x6018f5a2` | 13 | `00000000000000000000000000` | `036840469847069a0e9902eb84` |
| `0x6018f5b0` | 8 | `0000000000000000` | `01340161d068ece7` |
| `0x6018f5b9` | 5 | `0000000000` | `200190b5ee` |
| `0x6018f5bf` | 7 | `00000000000000` | `0a9fed941ab7ee` |
| `0x6018f5c7` | 3 | `000000` | `9ab0ee` |
| `0x6018f5cb` | 3 | `000000` | `eabfee` |
| `0x6018f5cf` | 23 | `00000000000000000000000000000000` | `fa9fed9daa9fed9eba9fed99ca9fed9e` |
| `0x6018f5e7` | 7 | `00000000000000` | `28ddf82cb001fe` |
| `0x6018f5ef` | 3 | `000000` | `8a0125` |
| `0x6018f5f3` | 13 | `00000000000000000000000000` | `24b5f1ff3f40f3c68048460894` |
| `0x6018f601` | 11 | `0000000000000000000000` | `f033f90646b5fa85f04ff0` |
| `0x6018f60d` | 3 | `000000` | `0a4ff0` |
| `0x6018f611` | 5 | `0000000000` | `0807954409` |
| `0x6018f617` | 9 | `000000000000000000` | `200990cde90c464645` |
| `0x6018f621` | 5 | `0000000000` | `f0ac80d9f8` |
| `0x6018f628` | 6 | `000000000000` | `016d48468847` |
| `0x6018f62f` | 1 | `00` | `68` |
| `0x6018f631` | 7 | `00000000000000` | `eb0a0595f82410` |
| `0x6018f639` | 25 | `00000000000000000000000000000000` | `2918bf01218c423ad050f80a406e68cd` |
| `0x6018f654` | 14 | `0000000000000000000000000000` | `43680ea89847ddf83890d94518bf` |
| `0x6018f663` | 23 | `00000000000000000000000000000000` | `2c24d01eb3402e21d8e88ba98b81421d` |
| `0x6018f67b` | 11 | `0000000000000000000000` | `f005f9b8b9204631466a4a` |
| `0x6018f687` | 11 | `0000000000000000000000` | `f0fff888b920463146684a` |
| `0x6018f693` | 11 | `0000000000000000000000` | `f0f9f858b920463146664a` |
| `0x6018f69f` | 11 | `0000000000000000000000` | `f0f3f828b920463146644a` |
| `0x6018f6ab` | 35 | `00000000000000000000000000000000` | `f0edf840b1dde90c46ddf828900af138` |
| `0x6018f6cf` | 23 | `00000000000000000000000000000000` | `f0dbf8f0ee4a8ab0ee490addf8289098` |
| `0x6018f6e7` | 19 | `00000000000000000000000000000000` | `f0cff8f0ee4c8ab0ee4b0a48b9204631` |
| `0x6018f6fb` | 3 | `000000` | `f0c5f8` |
| `0x6018f6ff` | 13 | `00000000000000000000000000` | `28f0ee4c8a09fe0d0a70ee689a` |
| `0x6018f70d` | 16 | `00000000000000000000000000000000` | `f0d8f8e9ee808adde90c461ee095f822` |
| `0x6018f71f` | 7 | `00000000000000` | `28c6d109ee909a` |
| `0x6018f727` | 59 | `00000000000000000000000000000000` | `f0cbf8b0ee4f1aa0ee0e1ae1ee089af4` |
| `0x6018f764` | 2 | `0000` | `4146` |
| `0x6018f767` | 51 | `00000000000000000000000000000000` | `23856848460eaaa847fdf774f9099801` |
| `0x6018f79b` | 19 | `00000000000000000000000000000000` | `0903988860059b1f4a1f491d48012b08` |
| `0x6018f7af` | 25 | `00000000000000000000000000000000` | `2b18bf11460ead2846fdf75cf92146fd` |
| `0x6018f7c9` | 7 | `00000000000000` | `21017002982946` |
| `0x6018f7d1` | 13 | `00000000000000000000000000` | `f046f818b0bdec108b01b0bde8` |
| `0x6018f7df` | 15 | `000000000000000000000000000000` | `0ff0bd1e4918b0bdec108b01b0bde8` |
| `0x6018f7ef` | 5 | `0000000000` | `0fbde8f040` |
| `0x6018f7f5` | 5 | `0000000000` | `f034b80548` |
| `0x6018f7fb` | 3 | `000000` | `680b90` |
| `0x6018f7ff` | 7 | `00000000000000` | `2006900120d9e6` |
| `0x6018f807` | 1 | `00` | `bf` |
| `0x6018f809` | 1 | `00` | `27` |
| `0x6018f80b` | 53 | `00000000000000000000000000000000` | `2031444e52048207600ad7a33d4f444e` |
| `0x6018f844` | 28 | `00000000000000000000000000000000` | `d20619609a99993ed90619606666e63e` |
| `0x6018f861` | 1 | `00` | `68` |
| `0x6018f863` | 19 | `00000000000000000000000000000000` | `f5a4704af7abb880b56f460168096d88` |
| `0x6018f877` | 25 | `00000000000000000000000000000000` | `01081a3821b0fbf1f0802828bf802080` |
| `0x6018f891` | 5 | `0000000000` | `238b420cd0` |
| `0x6018f897` | 25 | `00000000000000000000000000000000` | `24155d4db11e198e4203d2065d0134ae` |
| `0x6018f8b1` | 63 | `00000000000000000000000000000000` | `208b4238bf01205df804bbf0bdd4d40f` |
| `0x6018f8f1` | 13 | `00000000000000000000000000` | `ee100ab8ee400a20ee010a7047` |
| `0x6018f8ff` | 1 | `00` | `bf` |
| `0x6018f901` | 1 | `00` | `27` |
| `0x6018f903` | 3 | `000000` | `200410` |
| `0x6018f907` | 5 | `0000000000` | `e0b979379e` |
| `0x6018f90e` | 8 | `0000000000000000` | `80330a480b490b4a` |
| `0x6018f917` | 11 | `0000000000000000000000` | `680b6893420cd0d0b502af` |
| `0x6018f923` | 1 | `00` | `23` |
| `0x6018f925` | 25 | `00000000000000000000000000000000` | `24b4f5807f02d00b550134f9e70a60bd` |
| `0x6018f93f` | 1 | `00` | `20` |
| `0x6018f941` | 1 | `00` | `27` |
| `0x6018f943` | 1 | `00` | `20` |
| `0x6018f945` | 3 | `000000` | `0108cf` |
| `0x6018f949` | 3 | `000000` | `200549` |
| `0x6018f94d` | 17 | `00000000000000000000000000000000` | `22b2f5807f02d088540132f9e7c0f7df` |
| `0x6018f95f` | 1 | `00` | `bf` |
| `0x6018f961` | 1 | `00` | `27` |
| `0x6018f963` | 11 | `0000000000000000000000` | `20d0b502af044683f703f9` |
| `0x6018f96f` | 19 | `00000000000000000000000000000000` | `f007f820b12046bde8d04005f0afb8d0` |
| `0x6018f983` | 23 | `00000000000000000000000000000000` | `20084b0a689a420ad191f8bb20012a06` |
| `0x6018f99b` | 9 | `000000000000000000` | `208a4228bf01207047` |
| `0x6018f9a5` | 1 | `00` | `27` |
| `0x6018f9a7` | 1 | `00` | `20` |
| `0x6018f9a9` | 5 | `0000000000` | `0108cfc864` |
| `0x6018f9af` | 43 | `00000000000000000000000000000000` | `20b0b502af04467ef70ffa0546fff7e0` |
| `0x6018f9db` | 15 | `000000000000000000000000000000` | `0b0446fff797ff204638f786fd606a` |
| `0x6018f9eb` | 3 | `000000` | `2854d0` |
| `0x6018f9ef` | 1 | `00` | `69` |
| `0x6018f9f1` | 9 | `000000000000000000` | `2851d0d0f80480b8f1` |
| `0x6018f9fb` | 3 | `000000` | `0f4cd0` |
| `0x6018f9ff` | 38 | `00000000000000000000000000000000` | `f037f9dff8d49035494ff00a0ed9e933` |
| `0x6018fa26` | 6 | `000000000000` | `38bfb2fbfef0` |
| `0x6018fa2d` | 153 | `00000000000000000000000000000000` | `2275b105f003052a4e56f82550d9f8d8` |
| `0x6018fac7` | 11 | `0000000000000000000000` | `0bbde8f04004f0a2babde8` |
| `0x6018fad3` | 3 | `000000` | `0bf0bd` |
| `0x6018fad7` | 1 | `00` | `bf` |
| `0x6018fad9` | 1 | `00` | `27` |
| `0x6018fadb` | 3 | `000000` | `20c864` |
| `0x6018fadf` | 13 | `00000000000000000000000000` | `20f4071960f0b503af4df8048d` |
| `0x6018faed` | 3 | `000000` | `f03cfa` |
| `0x6018faf1` | 1 | `00` | `20` |
| `0x6018faf3` | 5 | `0000000000` | `f050fa08b1` |
| `0x6018faf9` | 9 | `000000000000000000` | `f051bafef756fd70b1` |
| `0x6018fb03` | 1 | `00` | `20` |
| `0x6018fb05` | 3 | `000000` | `f036fa` |
| `0x6018fb09` | 3 | `000000` | `28f5d1` |
| `0x6018fb0d` | 1 | `00` | `20` |
| `0x6018fb0f` | 3 | `000000` | `f03afa` |
| `0x6018fb13` | 3 | `000000` | `28f0d1` |
| `0x6018fb17` | 1 | `00` | `20` |
| `0x6018fb19` | 3 | `000000` | `f039fa` |
| `0x6018fb1d` | 3 | `000000` | `28ebd1` |
| `0x6018fb21` | 27 | `00000000000000000000000000000000` | `f02cfa5df8048bbde8f0404af7d2b880` |
| `0x6018fb3d` | 4 | `00000000` | `68c1f8d8` |
| `0x6018fb42` | 4 | `00000000` | `80bdc864` |
| `0x6018fb47` | 1 | `00` | `20` |
| `0x6018fb49` | 1 | `00` | `27` |
| `0x6018fb4b` | 9 | `000000000000000000` | `20f0b503af4df8048d` |
| `0x6018fb55` | 5 | `0000000000` | `f008fa0120` |
| `0x6018fb5b` | 5 | `0000000000` | `f01cfa08b1` |
| `0x6018fb61` | 11 | `0000000000000000000000` | `f01dbafef722fd70b10120` |
| `0x6018fb6d` | 3 | `000000` | `f002fa` |
| `0x6018fb71` | 5 | `0000000000` | `28f5d10120` |
| `0x6018fb77` | 3 | `000000` | `f006fa` |
| `0x6018fb7b` | 5 | `0000000000` | `28f0d10120` |
| `0x6018fb81` | 3 | `000000` | `f005fa` |
| `0x6018fb85` | 6 | `000000000000` | `28ebd1a4f11c` |
| `0x6018fb8c` | 4 | `00000000` | `31462a46` |
| `0x6018fb91` | 3 | `000000` | `f0a8fa` |
| `0x6018fb95` | 3 | `000000` | `28e3d1` |
| `0x6018fb99` | 23 | `00000000000000000000000000000000` | `f0f0f95df8048bbde8f0404af7f6b8f0` |
| `0x6018fbb1` | 5 | `0000000000` | `f0daf90220` |
| `0x6018fbb7` | 5 | `0000000000` | `f0eef908b1` |
| `0x6018fbbd` | 11 | `0000000000000000000000` | `f0efb9fef7f4fc70b10220` |
| `0x6018fbc9` | 3 | `000000` | `f0d4f9` |
| `0x6018fbcd` | 5 | `0000000000` | `28f5d10220` |
| `0x6018fbd3` | 3 | `000000` | `f0d8f9` |
| `0x6018fbd7` | 5 | `0000000000` | `28f0d10220` |
| `0x6018fbdd` | 3 | `000000` | `f0d7f9` |
| `0x6018fbe1` | 3 | `000000` | `28ebd1` |
| `0x6018fbe5` | 21 | `00000000000000000000000000000000` | `f0caf95df8048bbde8f0404af7a4b8f0` |
| `0x6018fbfb` | 21 | `00000000000000000000000000000000` | `0b984615460e468146fff794fffef7d0` |
| `0x6018fc11` | 7 | `00000000000000` | `f0b0f930bb0120` |
| `0x6018fc19` | 3 | `000000` | `fa06f4` |
| `0x6018fc1d` | 37 | `00000000000000000000000000000000` | `f028f8a5b11f2e08d81148d0f8e41021` |
| `0x6018fc43` | 19 | `00000000000000000000000000000000` | `0bbde8f0404af790b81f2ee8d80648d0` |
| `0x6018fc57` | 15 | `000000000000000000000000000000` | `29e3d0d0f8e4102143c0f8e410bde8` |
| `0x6018fc67` | 3 | `000000` | `0bf0bd` |
| `0x6018fc6b` | 1 | `00` | `bf` |
| `0x6018fc6d` | 1 | `00` | `27` |
| `0x6018fc6f` | 18 | `00000000000000000000000000000000` | `20f0b503af4df8048d9eb02c4d2c49d5` |
| `0x6018fc82` | 4 | `00000000` | `88424fd0` |
| `0x6018fc87` | 17 | `00000000000000000000000000000000` | `260920c5e93306c5f8d46002ac884620` |
| `0x6018fc99` | 15 | `000000000000000000000000000000` | `f05ef92549204601221af715fe98b3` |
| `0x6018fca9` | 21 | `00000000000000000000000000000000` | `9602a8694608221af736fe9df805109d` |
| `0x6018fcbf` | 23 | `00000000000000000000000000000000` | `9c082811d19c46013b9c420cd1032a0a` |
| `0x6018fcd7` | 13 | `00000000000000000000000000` | `93184b64469a5c63468df80420` |
| `0x6018fce5` | 22 | `00000000000000000000000000000000` | `e06346082808bf9c420cd1092a98bf03` |
| `0x6018fcfc` | 4 | `00000000` | `022828bf` |
| `0x6018fd01` | 8 | `0000000000000000` | `20c5e93321c5f8d4` |
| `0x6018fd0a` | 22 | `00000000000000000000000000000000` | `02a81af7c2fd0b4885f8e060c5f8e460` |
| `0x6018fd21` | 7 | `00000000000000` | `68c5e936101eb0` |
| `0x6018fd29` | 3 | `000000` | `f039b9` |
| `0x6018fd2d` | 1 | `00` | `27` |
| `0x6018fd2f` | 19 | `00000000000000000000000000000000` | `20335243534b07196032474643040819` |
| `0x6018fd43` | 9 | `000000000000000000` | `20f0b503af4df8048d` |
| `0x6018fd4d` | 5 | `0000000000` | `f00cf90420` |
| `0x6018fd53` | 5 | `0000000000` | `f020f908b1` |
| `0x6018fd59` | 11 | `0000000000000000000000` | `f021b9fef726fc70b10420` |
| `0x6018fd65` | 3 | `000000` | `f006f9` |
| `0x6018fd69` | 5 | `0000000000` | `28f5d10420` |
| `0x6018fd6f` | 3 | `000000` | `f00af9` |
| `0x6018fd73` | 5 | `0000000000` | `28f0d10420` |
| `0x6018fd79` | 3 | `000000` | `f009f9` |
| `0x6018fd7d` | 8 | `0000000000000000` | `28ebd10b4890f8ba` |
| `0x6018fd86` | 8 | `0000000000000000` | `50b1fef710fc38b1` |
| `0x6018fd8f` | 15 | `000000000000000000000000000000` | `f0f5f85df8048bbde8f04002f0bbbb` |
| `0x6018fd9f` | 15 | `000000000000000000000000000000` | `f0edf85df8048bbde8f0404af757b8` |
| `0x6018fdaf` | 1 | `00` | `bf` |
| `0x6018fdb1` | 1 | `00` | `27` |
| `0x6018fdb3` | 39 | `00000000000000000000000000000000` | `20f0b503af2de9c00b144d1c46164689` |
| `0x6018fddb` | 19 | `00000000000000000000000000000000` | `2818bf0646bd68fef7e3fb40b1484606` |
| `0x6018fdef` | 1 | `00` | `21` |
| `0x6018fdf1` | 17 | `00000000000000000000000000000000` | `281ebf0c460d46064640464946324623` |
| `0x6018fe03` | 11 | `0000000000000000000000` | `951cf7bcfbbde80c0bf0bd` |
| `0x6018fe0f` | 29 | `00000000000000000000000000000000` | `bfac8d0760f0b503af4df804bd88b00e` |
| `0x6018fe2d` | 25 | `00000000000000000000000000000000` | `21cde9040160201af796fe04a902912a` |
| `0x6018fe47` | 15 | `000000000000000000000000000000` | `91314658f729fb08b05df804bbf0bd` |
| `0x6018fe57` | 23 | `00000000000000000000000000000000` | `bfcd440e60f0b503af2de9f00b0c4605` |
| `0x6018fe6f` | 25 | `00000000000000000000000000000000` | `ff16480190164e174adff85c802146df` |
| `0x6018fe89` | 27 | `00000000000000000000000000000000` | `9006f1cc032846c0471248019006f1d0` |
| `0x6018fea5` | 23 | `00000000000000000000000000000000` | `902846c0470e48019006f1d4030d4a21` |
| `0x6018febd` | 19 | `00000000000000000000000000000000` | `902846c047bde80f0bf0bdedfe1860b4` |
| `0x6018fed1` | 1 | `00` | `27` |
| `0x6018fed3` | 39 | `00000000000000000000000000000000` | `202307196015fe1860dc071960350719` |
| `0x6018fefb` | 4 | `00000000` | `68c1f8d8` |
| `0x6018ff00` | 2 | `0000` | `1348` |
| `0x6018ff03` | 12 | `000000000000000000000000` | `90d1e93302d1f8d4108df804` |
| `0x6018ff10` | 8 | `0000000000000000` | `8df805208df80610` |
| `0x6018ff19` | 4 | `00000000` | `208df807` |
| `0x6018ff1e` | 4 | `00000000` | `02ac2046` |
| `0x6018ff23` | 39 | `00000000000000000000000000000000` | `f019f80b4920460a221af7d0fc40b102` |
| `0x6018ff4b` | 1 | `00` | `20` |
| `0x6018ff4d` | 1 | `00` | `27` |
| `0x6018ff4f` | 9 | `000000000000000000` | `20324746434b071960` |
| `0x6018ff59` | 1 | `00` | `21` |
| `0x6018ff5b` | 203 | `00000000000000000000000000000000` | `22702a02d081540132fae77047984615` |
| `0x60190027` | 3 | `000000` | `284ad0` |
| `0x6019002b` | 127 | `00000000000000000000000000000000` | `ee104ab2ee041a2e69b8ee400a80ee01` |
| `0x601900ab` | 9 | `000000000000000000` | `f8021b0b49fcf7e0fc` |
| `0x601900b5` | 21 | `00000000000000000000000000000000` | `2101704046294649f780fcbdec085b5d` |
| `0x601900cb` | 1 | `00` | `bf` |
| `0x601900cd` | 1 | `00` | `27` |
| `0x601900cf` | 3 | `000000` | `20c864` |
| `0x601900d3` | 4 | `00000000` | `20c02709` |
| `0x601900d8` | 18 | `00000000000000000000000000000000` | `1a0819602108196008081960b0b502af` |
| `0x601900eb` | 41 | `00000000000000000000000000000000` | `2089b90a4991f8ba1069b120461546fe` |
| `0x60190115` | 3 | `000000` | `20b0bd` |
| `0x60190119` | 1 | `00` | `27` |
| `0x6019011b` | 11 | `0000000000000000000000` | `2026081960f0b503af2de9` |
| `0x60190127` | 7 | `00000000000000` | `0fe7b002910446` |
| `0x6019012f` | 3 | `000000` | `f079f8` |
| `0x60190133` | 5 | `0000000000` | `286cd08146` |
| `0x60190139` | 3 | `000000` | `203749` |
| `0x6019013d` | 3 | `000000` | `25c9e9` |
| `0x60190141` | 4 | `00000000` | `40c9f808` |
| `0x60190146` | 21 | `00000000000000000000000000000000` | `4ba82ff756f8c0bb0df10c084bac08f1` |
| `0x6019015c` | 17 | `00000000000000000000000000000000` | `17282cd8204641462ff7d8f838bb9df8` |
| `0x6019016e` | 18 | `00000000000000000000000000000000` | `20b39df8181001f012011029edd12e28` |
| `0x60190181` | 24 | `00000000000000000000000000000000` | `20315c39b12f2918bf5c29e4d0013020` |
| `0x6019019a` | 17 | `00000000000000000000000000000000` | `314609eb40107030fcf767fc0570d9f8` |
| `0x601901ac` | 36 | `00000000000000000000000000000000` | `411cc9f8041009eb80010861cee74ba8` |
| `0x601901d1` | 3 | `000000` | `0b4ff0` |
| `0x601901d5` | 4 | `00000000` | `08d9f804` |
| `0x601901da` | 28 | `00000000000000000000000000000000` | `834518d20f48669063a880e820053820` |
| `0x601901f7` | 29 | `00000000000000000000000000000000` | `8057f732fb659b204621460322984720` |
| `0x60190215` | 26 | `00000000000000000000000000000000` | `0ff0bd2c08196095021960cd440e60b0` |
| `0x60190230` | 7 | `00000000000000` | `a84203d1d4f8f8` |
| `0x60190239` | 13 | `00000000000000000000000000` | `b1b0bd4ff45c701af790fc0146` |
| `0x60190247` | 1 | `00` | `20` |
| `0x60190249` | 3 | `000000` | `29f6d0` |
| `0x6019024d` | 21 | `00000000000000000000000000000000` | `22b2f55c7f02d088540132f9e70846c4` |
| `0x60190263` | 1 | `00` | `bf` |
| `0x60190265` | 1 | `00` | `27` |
| `0x60190267` | 21 | `00000000000000000000000000000000` | `20504c4544dcb504af0c4659f7b1fe5c` |
| `0x6019027d` | 1 | `00` | `21` |
| `0x6019027f` | 27 | `00000000000000000000000000000000` | `91024a034b214659f775fddcbd360819` |
| `0x6019029b` | 11 | `0000000000000000000000` | `0badf5207d0468fff7bfff` |
| `0x601902a7` | 3 | `000000` | `2855d0` |
| `0x601902ab` | 11 | `0000000000000000000000` | `2c53d02168426891424fd2` |
| `0x601902b7` | 53 | `00000000000000000000000000000000` | `eb41120668013102f17004274a126883` |
| `0x601902ed` | 11 | `0000000000000000000000` | `2101708df86f12f0692946` |
| `0x601902f9` | 11 | `0000000000000000000000` | `f03ef82be00df225154ff0` |
| `0x60190305` | 21 | `00000000000000000000000000000000` | `08c0f808801649dff858902846c84721` |
| `0x6019031b` | 7 | `00000000000000` | `8005f5957201ab` |
| `0x60190323` | 11 | `0000000000000000000000` | `2029461af7d1f911490f4a` |
| `0x6019032f` | 17 | `00000000000000000000000000000000` | `2808bf114694ad2846c8472146c84780` |
| `0x60190341` | 9 | `000000000000000000` | `808df86f822946f069` |
| `0x6019034b` | 5 | `0000000000` | `f015f83068` |
| `0x60190351` | 11 | `0000000000000000000000` | `6974f797fe0df5207dbde8` |
| `0x6019035d` | 5 | `0000000000` | `0bf0bdc864` |
| `0x60190363` | 23 | `00000000000000000000000000000000` | `205608196075ca186071081960610819` |
| `0x6019037b` | 7 | `00000000000000` | `f5a47049f71fbb` |
| `0x60190384` | 18 | `00000000000000000000000000000000` | `312e332e302d46726565506c6179302e` |
| `0x60190397` | 3 | `000000` | `4c464f` |
| `0x6019039b` | 6 | `000000000000` | `4d6174726978` |
| `0x601903a2` | 7 | `00000000000000` | `47656e65736973` |
| `0x601903aa` | 2 | `0000` | `7834` |
| `0x601903ad` | 2 | `0000` | `7838` |
| `0x601903b0` | 3 | `000000` | `783136` |
| `0x601903b4` | 3 | `000000` | `783332` |
| `0x601903b8` | 3 | `000000` | `783634` |
| `0x601903bc` | 7 | `00000000000000` | `3d205374657073` |
| `0x601903c4` | 5 | `0000000000` | `536c696365` |
| `0x601903ca` | 28 | `00000000000000000000000000000000` | `536c6963653a206e6f2073616d706c65` |
| `0x601903e7` | 24 | `00000000000000000000000000000000` | `486f6c64206f7220636f707920737465` |
| `0x60190400` | 4 | `00000000` | `20707473` |
| `0x60190405` | 2 | `0000` | `2078` |
| `0x60190408` | 2 | `0000` | `3a20` |
| `0x6019040b` | 7 | `00000000000000` | `20636f70696564` |
| `0x60190413` | 6 | `000000000000` | `207374657073` |
| `0x6019041a` | 2 | `0000` | `2c20` |
| `0x6019041d` | 4 | `00000000` | `206f6e20` |
| `0x60190422` | 5 | `0000000000` | `2074726b73` |
| `0x60190428` | 141 | `00000000000000000000000000000000` | `9dd1186055160b6029160b60d5150b60` |
| `0x601904b6` | 9 | `000000000000000000` | `53746172742f456e64` |
| `0x601904c0` | 5 | `0000000000` | `436c656172` |
| `0x601904c6` | 6 | `000000000000` | `44656c657465` |
| `0x601904cd` | 5 | `0000000000` | `4170706c79` |
| `0x601904d3` | 6 | `000000000000` | `506f696e7473` |
| `0x601904da` | 21 | `00000000000000000000000000000000` | `4e6f2073616d706c652d747261636b20` |
| `0x601904f0` | 24 | `00000000000000000000000000000000` | `536c696365206f6e6c79206368616e67` |
| `0x60190509` | 16 | `00000000000000000000000000000000` | `6f6e2073616d706c6520747261636b73` |
| `0x6019051a` | 15 | `000000000000000000000000000000` | `4e6f2073746570732063686f73656e` |
| `0x6019052a` | 22 | `00000000000000000000000000000000` | `486f6c642073746570732c207468656e` |
| `0x60190541` | 19 | `00000000000000000000000000000000` | `6f7220436f7079207374657073206669` |
| `0x60190555` | 17 | `00000000000000000000000000000000` | `53616d706c65206e6f74206c6f616465` |
| `0x60190567` | 20 | `00000000000000000000000000000000` | `746865207374657073272073616d706c` |
| `0x6019057c` | 15 | `000000000000000000000000000000` | `6e6f7420696e2074686520706f6f6c` |
| `0x6019058c` | 1 | `00` | `54` |
| `0x6019058e` | 2 | `0000` | `2020` |
| `0x60190591` | 4 | `00000000` | `73207374` |
| `0x60190596` | 1 | `00` | `73` |
| `0x60190598` | 7 | `00000000000000` | `20636f70696564` |
| `0x601905a0` | 5 | `0000000000` | `2073746570` |
| `0x601905a6` | 6 | `000000000000` | `207374657073` |
| `0x601905ad` | 6 | `000000000000` | `2c206c6f6f70` |
| `0x601905b4` | 6 | `000000000000` | `4170706c7920` |
| `0x601905bb` | 9 | `000000000000000000` | `20736c696365206173` |
| `0x601905c5` | 10 | `00000000000000000000` | `20736c69636573206173` |
| `0x601905d0` | 1 | `00` | `34` |
| `0x601905d2` | 1 | `00` | `38` |
| `0x601905d4` | 2 | `0000` | `3136` |
| `0x601905d7` | 2 | `0000` | `3332` |
| `0x601905da` | 2 | `0000` | `3634` |
| `0x601905dd` | 5 | `0000000000` | `5374657073` |
| `0x601905e3` | 2 | `0000` | `2073` |
| `0x601905e6` | 8 | `0000000000000000` | `20207a6f6f6d2078` |
| `0x601905ef` | 6 | `000000000000` | `20706f696e74` |
| `0x601905f6` | 7 | `00000000000000` | `20706f696e7473` |
| `0x601905fe` | 19 | `00000000000000000000000000000000` | `436c69636b3a20616464202f2072656d` |
| `0x60190612` | 18 | `00000000000000000000000000000000` | `436c69636b3a20616464206120706f69` |
| `0x60190625` | 7 | `00000000000000` | `20736c69636573` |
| `0x6019062d` | 6 | `000000000000` | `20736c696365` |
| `0x60190634` | 30 | `00000000000000000000000000000000` | `d0051960d2051960d4051960d7051960` |
| `0x60190653` | 6 | `000000000000` | `4d656469756d` |
| `0x6019065a` | 4 | `00000000` | `57696c64` |
| `0x6019065f` | 4 | `00000000` | `556e646f` |
| `0x60190664` | 9 | `000000000000000000` | `52616e646f6d697a65` |
| `0x6019066e` | 22 | `00000000000000000000000000000000` | `4e6f207061746368206f6e2074686973` |
| `0x60190685` | 8 | `0000000000000000` | `537562746c653a20` |
| `0x6019068e` | 8 | `0000000000000000` | `4d656469756d3a20` |
| `0x60190697` | 6 | `000000000000` | `57696c643a20` |
| `0x6019069e` | 15 | `000000000000000000000000000000` | `20706172616d73206368616e676564` |
| `0x601906ae` | 6 | `000000000000` | `566f6c756d65` |
| `0x601906b5` | 4 | `00000000` | `4761696e` |
| `0x601906ba` | 4 | `00000000` | `54756e65` |
| `0x601906bf` | 5 | `0000000000` | `476c696465` |
| `0x601906c5` | 12 | `000000000000000000000000` | `4f76657273616d706c696e67` |
| `0x601906d2` | 6 | `000000000000` | `4375746f6666` |
| `0x601906d9` | 6 | `000000000000` | `41747461636b` |
| `0x601906e0` | 7 | `00000000000000` | `52656c65617365` |
| `0x601906e8` | 15 | `000000000000000000000000000000` | `4e6f7468696e6720746f20756e646f` |
| `0x601906f8` | 25 | `00000000000000000000000000000000` | `5061746368206368616e6765642c2063` |
| `0x60190712` | 16 | `00000000000000000000000000000000` | `52616e646f6d697a6520756e646f6e65` |
| `0x60190723` | 17 | `00000000000000000000000000000000` | `53637265656e204272696768746e6573` |
| `0x60190735` | 10 | `00000000000000000000` | `53637265656e2044696d` |
| `0x60190740` | 10 | `00000000000000000000` | `4b6e6f6220546f756368` |
| `0x6019074b` | 21 | `00000000000000000000000000000000` | `2f50726f6a656374732f636677536574` |
| `0x60190761` | 3 | `000000` | `313025` |
| `0x60190765` | 3 | `000000` | `323025` |
| `0x60190769` | 3 | `000000` | `333025` |
| `0x6019076d` | 3 | `000000` | `343025` |
| `0x60190771` | 3 | `000000` | `353025` |
| `0x60190775` | 3 | `000000` | `363025` |
| `0x60190779` | 3 | `000000` | `373025` |
| `0x6019077d` | 3 | `000000` | `383025` |
| `0x60190781` | 3 | `000000` | `393025` |
| `0x60190785` | 4 | `00000000` | `31303025` |
| `0x6019078a` | 3 | `000000` | `4f6666` |
| `0x6019078e` | 4 | `00000000` | `33302073` |
| `0x60190793` | 5 | `0000000000` | `32206d696e` |
| `0x60190799` | 6 | `000000000000` | `3130206d696e` |
| `0x601907a0` | 6 | `000000000000` | `4e6f726d616c` |
| `0x601907a7` | 9 | `000000000000000000` | `5475726e204f6e6c79` |
| `0x601907b4` | 64 | `00000000000000000000000000000000` | `6107196065071960690719606d071960` |
| `0x601907f8` | 2 | `0000` | `3075` |
| `0x601907fc` | 3 | `000000` | `c0d401` |
| `0x60190800` | 3 | `000000` | `c02709` |
| `0x60190804` | 21 | `00000000000000000000000000000000` | `0907040154617020616761696e20696e` |
| `0x6019081a` | 6 | `000000000000` | `54656d706f20` |
| `0x60190821` | 4 | `00000000` | `2042504d` |
| `0x60190826` | 5 | `0000000000` | `54656d706f` |
| `0x6019082c` | 9 | `000000000000000000` | `2f50726f6a65637473` |
| `0x60190836` | 14 | `0000000000000000000000000000` | `44656c6574652050726f6a656374` |
| `0x60190845` | 16 | `00000000000000000000000000000000` | `416761696e20746f2064656c65746520` |
| `0x60190856` | 10 | `00000000000000000000` | `2f50726f6a656374732f` |
| `0x60190861` | 15 | `000000000000000000000000000000` | `44656c657465206661696c65643a20` |
| `0x60190871` | 8 | `0000000000000000` | `44656c6574656420` |

## Recovery

- Keep the stock `PlayPlus_v1.3.0.ppf` in the SD card's `/Firmware` folder next to the CFW file.
- To go back: System Settings > Firmware > Update Firmware and pick the stock file.
- If the device does not boot to the UI: power off, press the hidden reset button on the back; the
  bootloader re-flashes from `/Firmware` (keep only the stock `.ppf` there for this).
- The bootloader lives below `0x60030000` and is not in the `.ppf`; this patch only changes application bytes, so it cannot touch the bootloader.

## Verification (offline)

- `.ppf` parses, all 96932 record checksums valid; 1018 stock records changed (data+checksum only), 3929 data records inserted, every other stock line byte-identical and in order
External references from CFW code: `fw_impure_ptr` 0x200015e8, `cfw_ram` 0x20002700, `fw_eve_wp` 0x20002816, `fw_audio_out` 0x2000281c, `fw_millis` 0x200064c8, `fw_edit_lock_depth` 0x2001daf4, `fw_malloc_free_list` 0x20039b54, `fw_heap_lo` 0x2003b264, `fw_heap_hi` 0x2005ca64, `fw_topt_none` 0x60078204, `fw_delay_presets` 0x6007868c, `fw_reverb_presets` 0x6007872c, `fw_limiter_presets` 0x60078784, `fw_led_trig_color` 0x60078dac, `fw_scale_names` 0x6007a828, `fw_sat_names` 0x6007ac70, `fw_step_mode_vt` 0x60080eb8, `fw_inst_vt_sample` 0x600892e4, `fw_eve_begin` 0x600a95f9, `fw_eve_end` 0x600a9619, `fw_eve_idle` 0x600a9639, `fw_eve_text` 0x600a9a1d, `fw_eve_dlstart` 0x600a9bc5, `fw_eve_word` 0x600a9c91, `fw_rmtree` 0x600aa6cd, `fw_file_close` 0x600aa895, `fw_file_open` 0x600aa8d1, `fw_file_read` 0x600aa921, `fw_file_write` 0x600aa95d, `fw_operator_new` 0x600aab65, `fw_led_set` 0x600ac581, `fw_audio_irq_on` 0x600b1115, `fw_audio_irq_off` 0x600b1121, `fw_f_opendir` 0x600bf1f9, `fw_f_closedir` 0x600bf2ad, `fw_f_readdir` 0x600bf319, `fw_f_mkdir` 0x600bf491, `fw_app_update` 0x600c84f5, `fw_pool_add_folder` 0x600ca259, `fw_pool_find_folder` 0x600ca3b5, `fw_import_files` 0x600ccea1, `fw_toast_show` 0x600d99c1, `fw_in_pad` 0x600d9cd5, `fw_in_knob` 0x600d9d3d, `fw_in_track` 0x600d9d6d, `fw_in_button` 0x600d9d95, `fw_in_encoder` 0x600d9e5d, `fw_fmt_startend` 0x600da3dd, `fw_step_toggle` 0x600de6f1, `fw_fn_manager_word` 0x600e44cd, `fw_menu_close` 0x600e6a1d, `fw_menu_action_init` 0x600e7861, `fw_menu_build_samples` 0x600e7995, `fw_menu_build_cc` 0x600e7cf9, `fw_menu_option_init` 0x600e84a1, `fw_menu_submenu_init` 0x600e9d75, `fw_menu_build_root` 0x600e9e59, `fw_menu_build_file` 0x600e9fd9, `fw_menu_build_synth` 0x600ea4c9, `fw_menu_build_settings` 0x600eac41, `fw_fx_preset` 0x600ec9a9, `fw_fx_saturation` 0x600ecaad, `fw_undo_push` 0x600ecfb9, `fw_menu_screen_hide` 0x60104e31, `fw_menu_back` 0x60105085, `fw_menu_screen_update` 0x601057c1, `fw_chord_in_scale` 0x6010d07d, `fw_tgt_set` 0x6010dd81, `fw_tgt_get` 0x6010ddd9, `fw_reader_gain` 0x60112b75, `fw_libc_init_array` 0x6015091d, `fw_malloc_r` 0x60150bf5, `cfw_put_str` 0x6018ca75, `cfw_add_action` 0x6018cc95, `cfw_menu_build_slice` 0x6018cd05, `inv_x4` 0x6018cd81, `inv_x8` 0x6018cd89, `inv_x16` 0x6018cd91, `inv_x32` 0x6018cd99, `inv_x64` 0x6018cda1, `inv_sel` 0x6018cda9, `dl` 0x6018ea61, `text` 0x6018eb0f, `cfw_menu_build_rand` 0x6018f349, `inv_subtle` 0x6018f3a9, `inv_medium` 0x6018f3b1, `inv_wild` 0x6018f3b9, `inv_undo` 0x6018f3c1, `cfw_add_option` 0x6018fe15, `changed` 0x6018feed, `cfw_menu_build_delproj` 0x60190121, `row_pressed` 0x60190295, `cfw_wave_vt` 0x60190428, `f12w` 0x60190450, `draw_strip.lab` 0x60190634, `bri_item` 0x601907b4, `dim_item` 0x601907dc, `kt_item` 0x601907ec, `dim_ms` 0x601907f4, `cfg_load.conv` 0x60190804, `cfw_ext_header` 0x60190b00, `hash_str` 0x601923cd, `cfw_menu_build_lfo` 0x6019593f, `cfw_menu_build_matrix` 0x60195941, `build_load` 0x60197861, `build_save` 0x601978d1, `inv_save` 0x6019799d, `inv_load` 0x60197aa9, `choose_uniform` 0x60198db5, `choose_walk` 0x60198f0b, `gen_evo_hash` 0x60199895, `cfw_menu_build_genesis` 0x6019acfb, `put_u` 0x6019e475, `cfw_pages_tick.mt` 0x6019f81c, `db10.l2` 0x6019f82e, `pk_from_title.pre` 0x6019f840, `pk_from_title.kind` 0x6019f850, `chord_span` 0x6019f854, `value_str.bits` 0x6019f858, `draw_master.marks` 0x6019f85c, `draw_master.lab` 0x6019f868, `draw_note.white` 0x6019f880, `draw_note.black_after` 0x6019f887, `draw_volume.marks` 0x6019f88e, `draw_volume.lab` 0x6019f89c, `draw_filter.gxs` 0x6019f8b4, `draw_filter.fl` 0x6019f8bc, `led_rgb` 0x6019f8c8, `scr_rgb` 0x6019f8e8, `col_name` 0x6019f910, `tgt` 0x6019f938, `frac8` 0x6019f964, `div_beats` 0x6019f984, `matrix_cell` 0x6019f9b4, `led_blue` 0x6019f9c3, `tgt_name` 0x6019f9c8, `knob_target.map` 0x6019fa00, `edit_cell.off` 0x6019fa1e, `edit_cell.top` 0x6019fa23, `matrix_name` 0x6019fa28, `div_name` 0x6019fa64, `cell_name` 0x6019fa94, `shape_name` 0x6019faa8, `cc_factory` 0x6019fac4, `counts` 0x6019fcc8, `led_lit` 0x6019fcd3, `led_off` 0x6019fcd6, `layout_name` 0x6019fcdc, `SCALES` 0x6019fce8, `PROGS` 0x6019fd8f, `SEEDED_IDS` 0x6019fdb2, `lab_name` 0x6019fdbc, `led_on` 0x6019fddc, `led_off.297` 0x6019fddf, `scale_name` 0x6019fde4, `chord_prog_name` 0x6019fe1c, `chord_mode_name` 0x6019fe3c, `chord_short_name` 0x6019fe4c, `native_to_gen` 0x6019fea0, `vis_always` 0x6019fec7, `vis_lab` 0x6019fecd, `style_name` 0x6019ff00, `note_name` 0x6019ff14, `param_label.names` 0x6019ff44, `arp_mode_name` 0x601a0004, `preset_name` 0x601a0024, `chord_full_name` 0x601a0034
- Image rt1062: 417 functions decoded, every branch / address resolved
- Hook `0x600c9820` = `0x6018cafd` (cfw_menu_build_root) loaded by `0x600c97da: ldr r3, [pc, #0x44]`
- Hook `0x600e9f30` = `0x6018cdb1` (cfw_menu_build_samples) loaded by `0x600e9e94: ldr r3, [pc, #0x98]`
- Hook `0x600c83f0` = `0x60190384` (cfw_version) loaded by `0x600c83ec: ldr r0, [pc, #0]`
- Hook `0x600860dc` = `0x6018e989` (cfw_menu_screen_hide): slot +0x8 of vtable `0x600860d4`, which is stored by `0x600e308c: ldr r3, [pc, #0x298]`
- Hook `0x600860e0` = `0x6018e781` (cfw_menu_screen_update): slot +0xc of vtable `0x600860d4`, which is stored by `0x600e308c: ldr r3, [pc, #0x298]`
- Hook `0x600e825c` = `0x6018f4e9` (cfw_menu_build_synth) loaded by `0x600e8170: ldr r3, [pc, #0xe8]`
- Hook `0x60078228` = `0x6018f9d5` (cfw_app_update): slot +0x4 of vtable `0x60078224`, which is stored by `0x600c82b4: ldr r3, [pc, #0x120]`
- Hook `0x60078228` = `0x6018f9d5` (cfw_app_update): slot +0x4 of vtable `0x60078224`, which is stored by `0x600c948e: ldr r2, [pc, #0xc4]`
- Hook `0x600e9f50` = `0x6018fe5d` (cfw_menu_build_settings) loaded by `0x600e9eec: ldr r3, [pc, #0x60]`
- Hook `0x6007b27c` = `0x6018fae5` (cfw_in_pad): slot +0x0 of vtable `0x6007b27c`, which is stored by `0x600c9490: ldr r3, [pc, #0xc4]`
- Hook `0x6007b280` = `0x6018fb4d` (cfw_in_button): slot +0x4 of vtable `0x6007b27c`, which is stored by `0x600c9490: ldr r3, [pc, #0xc4]`
- Hook `0x6007b284` = `0x6018fba9` (cfw_in_knob): slot +0x8 of vtable `0x6007b27c`, which is stored by `0x600c9490: ldr r3, [pc, #0xc4]`
- Hook `0x6007b288` = `0x6018fbf5` (cfw_in_track): slot +0xc of vtable `0x6007b27c`, which is stored by `0x600c9490: ldr r3, [pc, #0xc4]`
- Hook `0x6007b28c` = `0x6018fd45` (cfw_in_encoder): slot +0x10 of vtable `0x6007b27c`, which is stored by `0x600c9490: ldr r3, [pc, #0xc4]`
- Hook `0x600e9f28` = `0x6019026d` (cfw_menu_build_file) loaded by `0x600e9e7e: ldr r3, [pc, #0xa8]`
- Hook `0x6007b460` = `0x6018e651` (cfw_fmt_startend): slot +0x0 of vtable `0x6007b460`, which is stored by `0x600d6b7a: ldr r1, [pc, #0xc0]`
- Hook `0x6007b460` = `0x6018e651` (cfw_fmt_startend): slot +0x0 of vtable `0x6007b460`, which is stored by `0x600d6bc6: ldr r1, [pc, #0x74]`
- Hook `0x60076ebc` = `0x6018fdb5` (cfw_led_set): slot +0x4 of vtable `0x60076eb8`, which is stored by `0x600ad440: ldr r2, [pc, #0x40]`
- Hook `0x60076ebc` = `0x6018fdb5` (cfw_led_set): slot +0x4 of vtable `0x60076eb8`, which is stored by `0x600ad506: ldr r3, [pc, #0x124]`
- Hook `0x600303a0`: `bl` retargeted from `0x6015091c` to `0x6018f948` (cfw_reset_init): `bl #0x6018f948`
- Hook `0x60112e3e`: `bl` retargeted from `0x60112b74` to `0x6018f964` (cfw_reader_gain): `bl #0x6018f964`
- Hook `0x60113126`: `bl` retargeted from `0x60112b74` to `0x6018f964` (cfw_reader_gain): `bl #0x6018f964`
- Hook `0x60110270`: `bl` retargeted from `0x6010ddd8` to `0x6018f9b0` (cfw_tgt_note): `bl #0x6018f9b0`
- Hook `0x601102b2`: `bl` retargeted from `0x6010ddd8` to `0x6018f9b0` (cfw_tgt_note): `bl #0x6018f9b0`
- Hook `0x60110348`: `bl` retargeted from `0x6010ddd8` to `0x6018f9b0` (cfw_tgt_note): `bl #0x6018f9b0`
- Hook `0x60110370`: `bl` retargeted from `0x6010ddd8` to `0x6018f9b0` (cfw_tgt_note): `bl #0x6018f9b0`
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
