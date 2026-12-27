# Per-generator executable and working-memory budget

Sizes are from the Play+ compiler flags, including `-Oz`, `-ffunction-sections`, `-fdata-sections`, and `-fshort-enums`. Object totals include every function in the file. Linked totals keep only sections reachable from the lab entry points. Neither figure is a synthetic payload.

Firmware ABI sizes: `gen_status` 1, `gen_scale` 1, `gen_event` 12, `gen_buf` 12, `gen_rng` 4, `gen_rhythm` 132, `gen_melody_cfg` 40, `gen_arp_cfg` 24, `gen_nchord_cfg` 24, `gen_turing_cfg` 28, `gen_turing` 100, `gen_markov_cfg` 32, `gen_markov_model` 292, `gen_mutate_req` 56, `gen_evo` 1096, 64 events 768.

No engine object has a writable or `.bss` section. State is caller-owned.

## Lab engines

| Lab | Engine calls | Object text / rodata | Linked bytes kept | Largest engine frame | Temporary scratch | Persistent state | Native Fill dependency |
|---|---|---|---|---|---|---|---|
| Melody | `gen_rhythm_probability`, then `gen_melody_uniform` or `gen_melody_walk` | rhythm 630 / 0, melody 782 / 0, plus random 122 and scales 392 / 167 | 1131 | `emit_from_pitches` 584, `choose_walk` 536 | `gen_rhythm` 132, 64 events 768, melody config 40 | none | Current Fill Melody path is Melodic Walk. Lab Melody writes pitch and velocity. |
| Euclid | `gen_rhythm_euclidean`, then lab melody | rhythm 630 / 0; lab path also needs melody, random, scales, event | lab closure 1025; Fill experiment keeps only `gen_rhythm_euclidean` 186 | `gen_rhythm_euclidean` 152 | `gen_rhythm` 132. Lab path also needs the melody event list. | none | Native Fill already has Euclidean pulses, rotation 0, and no pitch or chord write. |
| Arp | `gen_arp` | arpeggiator 832 / 0, plus random and event | 994 | `gen_arp` 248 | arp config 24, note list, 64 events 768 | none | No current Fill type writes an arpeggio. |
| Turing | `gen_evo_turing_preview` | turing 1304 / 0, evolve 1398 / 0, plus random, scales, event | 2373 | `gen_turing_generate` 184 | turing config 28, event list 768 | committed and proposed `gen_turing`, 100 bytes each, inside `gen_evo` | Lab contract advances a register that must survive the next preview. |
| Markov | `gen_evo_markov_preview`, and learn for the learned style | markov 1770 / 5, evolve 1398 / 0, plus random, scales, event | 3094 | `gen_markov_generate` 64, learn 48 | markov config 32, event list 768, learn scratch model 292 | published and pending models, 292 bytes each | Preset generate can rebuild weights. Learned style needs the published model. |
| Mutate | `gen_evo_mutate_preview` | mutate 2028 / 0, transform 738 / 0, evolve 1398 / 0, plus random, scales, event | 3911 | `gen_mutate` 120, `gen_xform_mutate_pitch` 552 | mutate request 56, source and output event lists | needs an existing phrase; lab session still uses `gen_evo` | Lab refuses a phrase with a nonzero chord. Current Fill does not mutate a phrase. |
| Chords | `gen_native_progression` | chordprog 1040 / 42, plus random, scales, event | 1765 | `gen_native_progression` 80 | chord config 24, id list, event list | none for generate | Current Harmonize writes a different chord rule. Lab Chords writes native chord ids. |

Helper objects used by those closures: `event.c` 532, `random.c` 122, `scales.c` 392 text and 167 read-only. Portable `chords.c` is 1322 text and 19 read-only. The Chords lab does not call it. `transform_gate.c` is 144 bytes and needs `__aeabi_uldivmod`. The seven labs do not call it.

`gen_buf_push` copies a 12-byte event with load/store instructions. `gen_buf_sort` calls `__aeabi_memcpy`. The firmware symbol map has no `__aeabi_memcpy`. A throwaway copy routine was linked only in the placement probes that kept `gen_buf_sort`.

## Read-only tables

- `chordprog.c`: `PROGS` 35 bytes, `SEEDED_IDS` 7 bytes.
- `scales.c`: 14 scale strings and the `SCALES` pointer table, 167 bytes.
- `markov.c`: 5-byte switch table for `gen_markov_style_weight`.

## Stack on the candidate Fill path

| Function | Bytes |
|---|---|
| `cfw_fillx_run` | 96 |
| `euclid_track` | 184 |
| `gen_rhythm_euclidean` | 152 |

`euclid_track` was 56 bytes on the GNI-2A2 candidate. The increase is the 132-byte `gen_rhythm` plus call frame. The heap suite still left at least 16384 bytes.

Logs: `logs/object_sizes.txt`, `logs/engine.su`, `logs/fill.su`, `logs/genesis_rhythm.su`, `logs/placement.txt`.
