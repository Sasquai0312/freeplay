# Extension-region qualification

The verified ceiling for this release build remains `fill_to` 143360 bytes from `0x60190b00`, ending at `0x601b3b00`. The theoretical limit `0x601d0b00` is not qualified usable space.

## Where the limit is defined

| Place | Value | Role |
|---|---|---|
| `cfw/targets/playplus-1.3.0/target.json` `ext.at` | `0x60190b00` | Start of the appended block. |
| `ext.after` | `0x60190a64` | Stock image end. The 156-byte gap is filled with `0xff`. |
| `ext.limit` | `0x601d0b00` | Linker ceiling, 256 KiB from the start. |
| `ext.fill_to` | `0x23000` | Release pad and build failure ceiling, 143360 bytes. |
| `ext.magic` | `0x58574643` | `CFWX` header. |
| Test image `fill_to` | `0x28000` | 160 KiB, used only by the self-test image. |
| `target.h` `CFW_EXT_MAX` | `0x40000` | Runtime header check, 256 KiB. The comment says the space test fills to 140 KB. |
| `target.json` `test_note` | 140 KB proven, 160 KB test | If the updater writes less, safe start falls back to stock. |
| `build.py` | pad to `fill_to` | Build fails if linked extension code is longer than `fill_to`, or if `fill_to` passes `ext.limit`. |
| `sliceview.c` `ext_valid` | length `<= CFW_EXT_MAX` | A missing or short block fails the checksum and FreePlay leaves the extension unused. |

`fill_to` and the 140 KB note entered in FreePlay 1.0, commit `3fd22f3`. They have not moved since.

## What kind of limit this is

`fill_to` is a conservative build-time ceiling tied to a documented proven program size. It is also a packaging choice: the release image writes the pad through `0x601b3b00` and stops.

It is not the physical end of the theoretical 256 KiB window. `ext.limit` and `CFW_EXT_MAX` allow a longer header. The current `.ppf` does not contain bytes past `0x601b3b00`.

The 156-byte gap is a loader constraint observed on the Play RT: a loader that writes page after page and ignores an address jump placed the block 256 bytes low. The gap is filled with erased-flash `0xff`. That note is about the gap, not a proof that Play+ programs every byte through `0x601d0b00`.

Firmware notes say appended records are programmed on the Play+. They also say that has not been tested on a real RT Play or K66. The bootloader below `0x60030000` is outside the file. No hardware run was made in this phase.

## Map of the theoretical 256 KiB window

| Range | Contents |
|---|---|
| `0x60190b00..0x60190b0c` | Header: magic, length, sum. |
| `0x60190b0c..0x601b3ac0` | GNI-1 linked extension. |
| `0x601b3ac0..0x601b3b00` | 64-byte `fill_to` pad. Occupied by the checksum pattern. |
| `0x601b3b00..0x601d0b00` | 118784 bytes. Absent from the patched `.ppf`. Not shown to be programmed, erased, or reserved by a loader dump in this phase. |

The stock image ends at `0x60190a64`. The cave ends at `0x60190a40`. The extension starts at `0x60190b00`. Those boundaries are unchanged.

## Alignment and execution

The extension starts on a 256-byte boundary. The linker aligns each section to its own alignment and pads the block to a multiple of 4 before the header length is written. The runtime check reads the block as flash. Code in the block runs only after `cfw_ext_ok` accepts the header.

## Expansion

No expansion is proposed. Adjacent bytes past `0x601b3b00` are not in the release image, and the 160 KB test note is not a Play+ programming proof. Raising `fill_to` needs loader, layout, and patching evidence that this offline phase does not have.

The published image's 4328-byte margin under the same `fill_to` is a compiler result. It is not extra qualified space for the local candidate.
