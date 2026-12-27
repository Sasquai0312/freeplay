# Actual font-pool placement map

The existing placer was reused. Pool objects cannot contain writable data. Text padding is `0xd4`. A section that fits no region fails the link. Throwaway images added the real engine objects and named their lab entry points so the linker kept those functions. Those images are not the candidate.

`fill_to` stayed `0x23000`. Font metric headers stayed in place.

## Baseline pool tails

GNI-2A2 candidate, before this phase:

| Region | Tail free |
|---|---|
| Pool 0 | 13232 |
| Pool 1 | 5403 |
| Pool 2 | 47135 |
| Pool 3 | 92232 |
| Pool 4 | 16612 |

## One lab at a time

Each row is a throwaway link of that lab's real closure, including the helpers it calls. Every case left more than 8 KiB free in pool 0. `cfw_font_z` stayed at `0x60043d7c`. `cfw_inter_z` stayed at `0x6004c4c8`.

| Lab | Linked engine bytes | Pool 0 free | Alignment pad |
|---|---|---|---|
| Melody | 1131 | 12100 | 7 |
| Euclid lab closure | 1025 | 12204 | 9 |
| Arp | 994 | 12236 | 8 |
| Turing | 2373 | 10856 | 9 |
| Markov | 3094 | 10128 | 16 |
| Mutate | 3911 | 9308 | 19 |
| Chords | 1765 | 11464 | 9 |

The Euclid lab closure includes melody, because the lab calls `gen_melody_uniform` after the rhythm function. The candidate Fill experiment does not.

## All seven together

The combined throwaway image kept 10218 bytes of engine and helper sections. Largest-first placement put them in pool 0.

| Region | Section bytes | Alignment pad | Tail free |
|---|---|---|---|
| Pool 0 | 13592 | 20 | 3000 |
| Pool 1 | 28974 | 0 | 5403 |
| Pool 2 | 16882 | 0 | 47135 |
| Pool 3 | 0 | 0 | 92232 |
| Pool 4 | 0 | 0 | 16612 |

Pool 0's tail fell below the 8 KiB margin recommended by GNI-2A2. Pools 3 and 4 stayed empty because pool 0 still had room. Seventeen existing pool sections moved, including `cfw_logo_rle` from `0x6003fb98` to `0x600402a6` and `cfw_euclid_hit` from `0x600407ba` to `0x60042b64`. `cfw_font_z` and `cfw_inter_z` did not move. Font bodies, character widths, and the boot logo still reconstructed. `logs/font_check_all7.txt`.

Every Thumb call from the extension or the pool to a placed generator was inside the ±16 MiB `BL` range. Combined-image relocations that name a Genesis symbol or the throwaway copy routine: 74 `THM_CALL`, 7 `THM_JUMP24`.

## Candidate

The candidate places only `.text.gen_rhythm_euclidean`, 186 bytes, at `0x60040644`. The other rhythm functions were dropped. `cfw_euclid_hit` is not in the Play+ image.

| Measure | GNI-2A2 candidate | This candidate |
|---|---|---|
| Cave | 13397, ends `0x6018fe95` | 13397, ends `0x6018fe95` |
| Linked extension end | `0x601b3a70` | `0x601b3a80` |
| Margin under `fill_to` | 144 | 128 |
| Pool 0 tail free | 13232 | 13120 |
| Pool 0 alignment pad | 6 | 8 |

`euclid_track` grew from 234 bytes to 250 bytes. The only extension call into the new pool function is `THM_CALL` at `0x601a8b70`, displacement `-0x168530`, inside the `BL` range. Extension calls into the pool remain `cfw_inflate` and this Euclidean call. Relocation counts match the GNI-2A2 candidate: `THM_CALL` 3525, `ABS32` 1415, `THM_JUMP24` 292, `THM_MOVW_ABS_NC` 1, `THM_MOVT_ABS` 1.

`cfw_logo_rle` stayed at `0x6003fb98`. `cfw_font_z` and `cfw_inter_z` stayed at their GNI-2A2 addresses. Font reconstruction passed. `logs/font_check.txt`.

Maps: `maps/baseline.link.map`, `maps/candidate.link.map`, `maps/all7.link.map`.
