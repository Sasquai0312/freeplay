# Executable capacity comparison

`fill_to` stayed `0x23000`. `CFW_EXT_MAX` stayed `0x40000`. Synthetic sections were linked only in throwaway builds under `/tmp`. They are not in the qualified candidate.

## Baseline and candidate

| Measure | Baseline | Candidate |
|---|---|---|
| Cave occupied | 13397, ends `0x6018fe95` | 13397, ends `0x6018fe95` |
| Cave free | 2987 | 2987 |
| Linked extension | 143296, ends `0x601b3ac0` | 143216, ends `0x601b3a70` |
| Margin under `fill_to` | 64 | 144 |
| Pool mapped unused | 174690 | 174614 |
| Extension header length | 143360 | 143360 |

Moving the 76-byte function out of the extension shortened the linked extension by 80 bytes, including alignment. Cave occupancy did not change.

## Pool regions on the candidate

| Region | Section bytes | Alignment pad | Tail free |
|---|---|---|---|
| Pool 0 | 3374 | 6 | 13232 |
| Pool 1 | 28974 | 0 | 5403 |
| Pool 2 | 16882 | 0 | 47135 |
| Pool 3 | 0 | 0 | 92232 |
| Pool 4 | 0 | 0 | 16612 |

## Relocation and reach

Candidate relocation counts match the baseline: `THM_CALL` 3525, `ABS32` 1415, `THM_JUMP24` 292, `THM_MOVW_ABS_NC` 1, `THM_MOVT_ABS` 1.

The extension now has two calls into the pool: `cfw_inflate` and `cfw_euclid_hit`. Both displacements are inside the Thumb `BL` range of ±16 MiB. Extension absolute references into the pool remain 9 `ABS32` relocations. `cfw_euclid_hit` itself has no literal pool.

Stack frames are unchanged: `cfw_euclid_hit` 16, `euclid_track` 56, `cfw_fillx_run` 96. `logs/euclid.su`, `logs/fill.su`.

## Link-only capacity

Throwaway links added entry-point text sections to the relocated candidate. A failed link is the existing pool error. No check was bypassed.

| Case | Requested | Placed | Result |
|---|---|---|---|
| One 49152-byte section | 49152 | 49152 | linked |
| 52 representative sections | 50196 | 50184 | linked |
| 96 sections of 1024 bytes | 98304 | 98304 | linked |
| 320 sections of 512 bytes | 163840 | 163840 | linked |
| 340 sections of 512 bytes | 174080 | 174080 | linked |
| 341 sections of 512 bytes | 174592 | 0 | rejected |
| One section filling pool 3 | 92232 | 92232 | linked |
| One section of 92236 bytes | 92236 | 0 | rejected |

The 48 KiB budget links, both as one section and as representative generator-sized sections. After the 174080-byte link, 533 bytes remained across the five tails, and the next 512-byte section fit none of them. Verified allocatable capacity for 512-byte sections is therefore at least 174080 bytes and less than 174592 bytes. The largest verified single section is 92232 bytes, the whole of pool 3.

Largest-first placement can move existing pool constants when a new section is larger than those constants. The qualified candidate did not move `cfw_font_z` or `cfw_inter_z`. A later Genesis placement still has to rebuild and recheck font reconstruction.

Logs: `logs/capacity.txt`, `logs/capacity/`.
