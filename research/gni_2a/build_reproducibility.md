# Build reproducibility

The published FreePlay 1.0.2 Play+ patch was not reproduced from source on this machine. The local source builds verify. The published image and the local images are different linked layouts.

## Documented release environment

`docs/DEVELOPING.md` says to build with `CC=clang` and `cfw/build_all.py`. It also says Apple clang and other clang versions may differ in their bytes, and that a published local build must regenerate `patches/`.

`cfw/build_all.py` sets `CFW_RELEASE=1` before importing the builder. That define changes the build id stored at `0x6007d098`. It does not change the compiler flags otherwise.

The Play+ compile flags in `cfw/tools/build.py` are:

`-target thumbv7em-none-eabihf -mcpu=cortex-m7 -mfloat-abi=hard -mthumb -Oz -ffreestanding -fno-builtin -fno-pic -fno-exceptions -fno-unwind-tables -fno-asynchronous-unwind-tables -ffunction-sections -fdata-sections -fno-common -fshort-enums -std=c11 -Wall -Wextra -Werror`

Drawing files also receive `-mllvm -inline-threshold=-20`. The custom linker `cfw/tools/link.py` places sections. `ld.lld` is only a cross-check, and that cross-check is skipped when strings are merged.

The published patch metadata records the stock input hash and the output hash `50003bdbc3dfaf15a76bab56121beee5f7c0ae2fa2fac092a333d2c96d40b842`. It does not record a compiler version. Apple clang was not available here.

## Compilers tried

Unmodified FreePlay 1.0.2 source at `217be18dfb44949393e92af7273e9fbc5234ea43`.

| Compiler | Result | Image SHA-256 |
|---|---|---|
| clang 18.1.3, ordinary build | verify PASS | `b312b5a8dd1b41bae3e771cf8355a97b9590d344179b1fc20405a27a0e9f2edf` |
| clang 18.1.3, `CFW_RELEASE=1` | built | `a7bc21fbc08a30f41d8b711f9b34e81c22cce892149f667769f9ff600b877471` |
| clang 17.0.6 | verify PASS | `4b0477e609af0a08d768f0e86e09df443f4f51bc9a299d2f900a40330b62bacd` |
| clang 16.0.6 | compile failed | `reverb.c` needs `__builtin_elementwise_fma` |
| clang 15.0.7 | compile failed | same missing builtin |
| published patch | applied to stock | `50003bdbc3dfaf15a76bab56121beee5f7c0ae2fa2fac092a333d2c96d40b842` |

`ld.lld` on this machine is 18.1.3. The published release linker version is not recorded.

The clang 18 ordinary build and the `CFW_RELEASE=1` build differ by the 4 build-id bytes only. Release mode does not explain the published hash.

## Decoded regions

Every FreePlay image here is one segment from `0x60030000` through `0x601b3b00`. The extension header is `CFWX` with length 143360 in every one of them, because `fill_to` pads the block.

| Image | Cave used | Linked extension | Margin under `fill_to` |
|---|---|---|---|
| Published 1.0.2 | 12741, ends `0x6018fc05` | 139032, ends `0x601b2a18` | 4328 |
| clang 18 local | 13397, ends `0x6018fe95` | 142712, ends `0x601b3878` | 648 |
| clang 17 local | 13405, ends `0x6018fe9d` | 142792, ends `0x601b38c8` | 568 |
| GNI-1 candidate, clang 18 | 13397 | 143296, ends `0x601b3ac0` | 64 |

Published versus clang 18 differs by 23039 bytes before the cave, 13007 cave bytes, and 140182 bytes in the `fill_to` block. The stock tail `0x60190a40..0x60190a64` is identical. The version string `1.3.0-FreePlay1.0.2` is present in both, at `0x6018fa9c` in the published image and at `0x6018fd2c` in the clang 18 image. Of 107 hook sites, 96 differ.

clang 17 versus clang 18 differs by 13192 bytes before the cave and 5523 cave bytes. Compiler version changes both size and placement.

## What the difference is

The published image is smaller in both the cave and the extension. Hook targets moved, and the version string moved. Those are layout differences, not a four-byte build-id difference and not a padding-only difference.

Both local compilers that can build 1.0.2 produce images that pass `verify.py`. The published patch has no matching `link.map`, so `verify.py` cannot be run on the published image. Offline functional equivalence between the published image and the local rebuild is therefore not established. The published margin of 4328 bytes cannot be claimed for the local GNI-1 candidate.

The GNI-1 baseline was not modified.
