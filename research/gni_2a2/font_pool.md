# Font-pool ownership and region map

The pool is the existing FreePlay mechanism. `build.py` compiles `fonts.sources` as pool objects. `link.py` places pool text and read-only data largest first into the font-body regions. Text padding is `0xd4`. Read-only padding is zero. A section that fits no region fails the link. No linker or verifier check was bypassed.

Each stock font keeps its first 256 bytes. The pool ranges start after that header.

## Stock fonts

Font table at `0x60076a18`. Table hash `62bbaf50d2f3eadcbfe096a59c911db17e856d9734421ed8adeef6a63843e62a`. Logo hash `c0315ffa9a57ae28ea941dc11df878b7571de14e06b4ec807ac347e642b2e9aa`.

| Font | Source | Length | Pool body | Header preserved |
|---|---|---|---|---|
| 0 | `0x6003fa98` | 16868 | `0x6003fb98..0x60043c7c` | yes |
| 1 | `0x60043c7c` | 34633 | `0x60043d7c..0x6004c3c5` | yes |
| 2 | `0x6004c3c8` | 64273 | `0x6004c4c8..0x6005bed9` | yes |
| 3 | `0x6005bedc` | 92488 | `0x6005bfdc..0x60072824` | yes |
| 4 | `0x60072824` | 16868 | `0x60072924..0x60076a08` | yes |

The first width bytes of each header, starting at byte 32, match stock. The compressed bodies inflate back to the stock font bodies. The boot logo reconstructs from the 1067-byte pool copy. See `logs/font_check.txt` and `logs/font_check_baseline.txt`.

Bitmap upload hooks remain `cfw_bmp_upload` at `0x600ab3f4`, `0x600ab3c4`, and `0x600ab3d4`. That function stays in the pool and runs with or without the appended block.

## Candidate occupancy

| Region | Span | Occupied end | Tail free |
|---|---|---|---|
| Pool 0 | 16612 | `0x600408cc` | 13232 |
| Pool 1 | 34377 | `0x6004aeaa` | 5403 |
| Pool 2 | 64017 | `0x600506ba` | 47135 |
| Pool 3 | 92232 | `0x6005bfdc` | 92232 |
| Pool 4 | 16612 | `0x60072924` | 16612 |

Unused tails are `0xff`. Pool 0 holds the existing font, inflate, and logo code and constants, plus `.text.cfw_euclid_hit` at `0x600407ba` (76 bytes). Pools 1 and 2 hold `cfw_font_z` and `cfw_inter_z`. Pools 3 and 4 remain empty.

## Mapped unused capacity and allocatable capacity

Before relocation, the unused tails totalled 174690 bytes: 13308 + 5403 + 47135 + 92232 + 16612. That figure is mapped unused capacity.

After relocation, mapped unused capacity is 174614 bytes. The 76-byte function reduced pool 0's tail from 13308 to 13232.

Mapped unused capacity is not the same as verified allocatable capacity. The regions are separate, and placement is largest-first. Link-only results are in `capacity.md`.

## Dependencies

Display start-up uploads the logo and fonts through the existing hooks. Those hooks target pool code, which is inside the stock image and does not depend on the appended block. The relocated Euclidean function has no hook. Fill reaches it only from the extension, and only after `cfw_ext_ok()`.
