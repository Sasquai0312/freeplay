# Baseline provenance and reproducibility

## Commits

| Item | Value |
|---|---|
| FreePlay 1.0.2 | `217be18dfb44949393e92af7273e9fbc5234ea43` |
| GNI-1 implementation | `c88877ebb45628052943fa775201d7c78f4c8e15` |
| GNI-2A research | `b86f428da9c26a4850de6973fe44cfd7abfa1df4` |
| This branch start | `b86f428da9c26a4850de6973fe44cfd7abfa1df4` |
| Target | Polyend Play+ 1.3.0 |

`git diff c88877ebb45628052943fa775201d7c78f4c8e15 b86f428da9c26a4850de6973fe44cfd7abfa1df4 -- cfw patches` was empty. Production firmware sources on the GNI-2A commit match the GNI-1 baseline.

Stock `PlayPlus_v1.3.0.ppf` SHA-256 is `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`, matching `target.json`.

## Toolchain

Ubuntu clang 18.1.3. The Play+ flags are:

`-target thumbv7em-none-eabihf -mcpu=cortex-m7 -mfloat-abi=hard -mthumb -Oz -ffreestanding -fno-builtin -fno-pic -fno-exceptions -fno-unwind-tables -fno-asynchronous-unwind-tables -ffunction-sections -fdata-sections -fno-common -fshort-enums -std=c11 -Wall -Wextra -Werror`

Drawing files also receive `-mllvm -inline-threshold=-20`. The custom linker is `cfw/tools/link.py`. `-fno-jump-tables` was not used.

`fill_to` remains `0x23000` (143360 bytes) from `0x60190b00`. `CFW_EXT_MAX` remains `0x40000`.

## Local baseline

The unmodified GNI-1 candidate was rebuilt with `CC=clang cfw/tools/build.py` before any source change.

| Item | Value |
|---|---|
| Image SHA-256 | `afe1276a3f330bb5c073cbaf99a2cb16ae604e97ff77ad9efa9e4b0b4073e5be` |
| `verify.py` | PASS, 7/7 end-to-end. `logs/baseline_verify.txt` |
| Link map | `maps/baseline.link.map` |
| Cave | 13397 bytes, ends `0x6018fe95`, 2987 free |
| Linked extension | 143296 bytes, ends `0x601b3ac0`, 64 under `fill_to` |
| `cfw_euclid_hit` | `0x601a8d7b`, in the extension |

The baseline link map is byte-identical to `research/gni_2a/maps/candidate.link.map`. The decoded application image differs from the earlier local GNI-1 image `959ad3af4197d47b1e0bd91499b740079a14fa958397f0687d848f0e999ddb3b` only in the 4-byte build id at `0x6007d098`.

## Published build

The published 1.0.2 patch hash `50003bdbc3dfaf15a76bab56121beee5f7c0ae2fa2fac092a333d2c96d40b842` was not reproduced. That discrepancy remains unresolved. Candidate comparisons use this local baseline.
