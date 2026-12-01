# Linked size against optimized Alpha 1

Alpha 1 production extension is the recorded 56,136 bytes (`research/g5e/09_final_resource_budget.md`). G6B production extension is the recorded 60,784 bytes. This image's extension is measured from the production link map.

| Image | Extension end | Used | Free | Versus Alpha 1 |
|---|---|---:|---:|---:|
| Alpha 1 `0.2e` | recorded | 56,136 | 9,400 | 0 |
| G6B `0.2f` | `0x6019f870` | 60,784 | 4,752 | +4,648 |
| G6B.1 `0.2g` | `0x6019f6f4` | 60,404 | 5,132 | +4,268 |

G6B.1 is 380 bytes under G6B. The Alpha 1 link map is not in this tree, so the per-function rows below are only the functions whose Alpha 1 size was published and whose 0.2g size is in `/tmp` `link.map`. Unpublished Alpha 1 functions are not given an invented delta.

## Functions with both sizes

| Bytes now | Alpha 1 | Delta | Function |
|---:|---:|---:|---|
| 4,928 | 4,928 | 0 | `cfw_pages_render` |
| 3,400 | 2,712 | +688 | `cfw_genesis_render` |
| 2,444 | 2,444 | 0 | `cfw_lfo_render` |
| 2,132 | 2,132 | 0 | `cfw_pages_tick` |
| 2,068 | 1,672 | +396 | `do_generate` |
| 2,000 | 2,000 | 0 | `cfw_slicer_render` |
| 1,652 | 1,572 | +80 | `cfw_genesis_input` |
| 900 | 864 | +36 | `do_apply` |
| 816 | 816 | 0 | `gen_arp` |
| 636 | 636 | 0 | `gen_turing_generate` |
| 564 | 564 | 0 | `gen_markov_generate` |

The page, LFO, slicer, arp, Turing, and Markov generators are the same linked size as Alpha 1. The growth that those rows explain is 1,200 bytes, inside Genesis UI.

## Measured 0.2g sections that Alpha 1 did not list

| Bytes | Section |
|---:|---|
| 1,260 | `genesis_midi_apply_ex` |
| 764 | `gen_native_progression` |
| 464 | `genesis_midi_restore` |
| 88 | `chord_store` |
| 84 | `chord_full_name` |
| 84 | `chord_short_name` |
| 42 | `vis_lab` |
| 32 | `chord_prog_name` |
| 16 | `vis_bit` |
| 16 | `chord_mode_name` |
| 6 | `vis_always` |

Alpha 1's whole MIDI adapter, after garbage collection, was 2,214 bytes. The three adapter functions above are 1,812 bytes by themselves, so this is not a clean subtraction. `gen_native_progression` plus the chord name tables are 980 bytes of chord-lab code and data. Visibility is 64 bytes.

Object files, text plus allocated data: `genesis_ui.c` 11,657 on Alpha 1 and 13,610 now (+1,953). `genesis_adapt.c` 3,387 then and 4,791 now (+1,404). `chordprog.c` is new at 1,122 bytes in the object file; the linked progression function is the 764-byte row.

## Where the 380-byte recovery came from

G6B left `param_visible` as `noinline, optnone` at 874 bytes of comparisons in a throwaway `-Oz` compile of that function. The same function with the attribute removed compiles to 224 bytes and is rejected by the verifier (see `04_optimization_results.md`). The accepted form is the 64-byte table plus a 16-byte bit test, and the tests are inlined into the callers.

The gate and `write_event` added code in the same edit. `genesis_midi_apply_ex` is 1,260 bytes and its stack subtract grew from the G6B `0x254` to `0x26c` (24 bytes). Net linked extension still fell by 380. The renderers at the top of the table were left in place. Cutting `cfw_pages_render` (4,928) would be a new optimization program, which this phase does not start.
