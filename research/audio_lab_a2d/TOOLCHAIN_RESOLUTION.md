# Toolchain resolution

## Prior blocker

A2B/A2C reported ARM-capable `ld.lld` missing; linked ELF measurement blocked.

## Resolution (this environment)

| Component | Source | Version / hash |
|---|---|---|
| clang | Ubuntu package (preinstalled) | 18.1.3 (1ubuntu1) |
| `ld.lld` | `apt install lld` → `llvm-defaults` / `lld-18` | Ubuntu LLD **18.1.3**; `/usr/bin/ld.lld` SHA-256 `7ad9a0e8fe6d0e79b71172d731e33872c0274e49fceb7b516d774876d5a58ade` |
| `llvm-objcopy` / `llvm-size` | same LLVM 18 apt set | 18.1.3 |
| `python3-pyelftools` | apt | 0.30-1 (required by `link.py`) |
| Primary CFW linker | repo `cfw/tools/link.py` | production path; `ld.lld` optional cross-check |
| Target ABI | unchanged | `thumbv7em-none-eabihf`, `-mcpu=cortex-m7`, `-mfloat-abi=hard` |

## Policy

- ABI/architecture **not** changed to force a link.
- Production builds historically use `CFW_SKIP_LLD=1`; measurements here use **`link.py`** as the authoritative CFW linker (matches G5E/G6D practice).
- Compiler runtime extras for rhythm: `__aeabi_uldivmod`, `__aeabi_ul2f` via experimental `a2d_aeabi.c` (memcpy/memset already in `genesis_aeabi.c`).

## Stock firmware

`PlayPlus_v1.3.0.ppf` still **absent** — full `build.py` PPF packaging / verify not run. Dry-link measures cave+extension blobs only (not owner-flashable packages).
