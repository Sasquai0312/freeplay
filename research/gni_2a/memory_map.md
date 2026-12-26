# Executable memory-region map

Addresses are Play+ 1.3.0. Measurements are from the local clang 18 GNI-1 candidate rebuild, whose linked layout matches the GNI-1 candidate. The rebuild differs from the recorded GNI-1 image only in the 4-byte build id.

## Stock image

| Region | Range | State |
|---|---|---|
| Bootloader | below `0x60030000` | Not in the `.ppf`. The patch does not touch it. |
| Stock application | `0x60030000..0x60190a64` | 1444452 bytes. |
| Cave | `0x6018ca40..0x60190a40` | 16384 bytes, all `0x00` in stock. |
| Stock tail after the cave | `0x60190a40..0x60190a64` | 36 bytes. Candidate bytes `00 00 00 00` then eight Thumb pointers. Left unchanged. |

## FreePlay regions in the candidate

| Region | Range | Used | Free | Fill |
|---|---|---|---|---|
| Cave | `0x6018ca40..0x60190a40` | 13397, ends `0x6018fe95` | 2987 | `0x00` |
| Gap before the extension | `0x60190a64..0x60190b00` | 156 bytes of `0xff` | 0 | written so a loader that ignores address jumps does not slide the block |
| Extension, linked | `0x60190b00..0x601b3ac0` | 143296 | 64 under `fill_to` | header, code, constants |
| Extension, `fill_to` pad | `0x601b3ac0..0x601b3b00` | 64 | 0 | LCG pad |
| Theoretical extension remainder | `0x601b3b00..0x601d0b00` | 0 in the `.ppf` | 118784 not written | not qualified |
| Auto Name cave | `0x6007c288..0x6007f51e` | 10824 of 12950 | 2126 | code, then unused tail |
| Logo freed flash | `0x6003b218..0x6003d928` | 8989 of 10000 | 1011 | `0xff` tail |
| Font pool 0 | `0x6003fb98..0x60043c7c` | 3304 of 16612 | 13308 | `0xff` tail |
| Font pool 1 | `0x60043d7c..0x6004c3c5` | 28974 of 34377 | 5403 | `0xff` tail |
| Font pool 2 | `0x6004c4c8..0x6005bed9` | 16882 of 64017 | 47135 | `0xff` tail |
| Font pool 3 | `0x6005bfdc..0x60072824` | 0 of 92232 | 92232 | all `0xff` |
| Font pool 4 | `0x60072924..0x60076a08` | 0 of 16612 | 16612 | all `0xff` |

Each font keeps its first 256 bytes. The pool ranges above start after that header. Font pools 0 through 2 already hold FreePlay code. Pools 3 and 4 are freed and unused.

In-place audio replacements stay inside their stock slots: SVF mode, crush bits, SVF frequency, SVF run, and reverb. Those slots are full or nearly full. They are not spare generator space.

## Alignment

The candidate cave has 35 bytes of internal padding across 18 gaps. The extension has 133 bytes across 70 gaps. Recovering that padding would not change the capacity result.

## Reach

Thumb `BL` and `B.W` reach ±16 MiB. The cave, the font pools, and the extension all sit inside `0x60030000..0x601d0b00`, well inside that range. A call from the cave to a font pool or to the extension is reachable. Hook targets themselves must stay in the cave, because the build checks that every hook lands on cave code.
