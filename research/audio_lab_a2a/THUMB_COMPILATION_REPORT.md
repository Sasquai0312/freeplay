# Thumb compilation spike

## Toolchain / ABI (verified)

From `cfw/targets/playplus-1.3.0/target.json`:

- Target: `thumbv7em-none-eabihf`
- CPU: `cortex-m7`
- Float ABI: **hard**
- Compiler here: Ubuntu clang 18.1.3

Flags: `-mthumb -ffreestanding -fno-builtin -ffunction-sections -fdata-sections` plus minimal `thumb_sys/` decls for `string.h`/`math.h`/`stdlib.h` (not a new ABI).

**Not linked into production firmware.**

## Object sizes (frozen A1 core)

| Object | `-Oz` text | `-O2` text |
|---|---|---|
| al_analyze | 3366 | 4036 |
| al_pitch | 1040 | 2684 |
| al_map | 704 | 1208 |
| al_util | 362 | 364 |
| al_source_mem | 214 | 338 |
| **Sum** | **5686** | **8629** |

`.data`/`.bss` on these objects: 0 in `size` summary. Section detail in `results/thumb_sizes.txt`.

ELF: ARM, ELF32, EABI v5 (`results/thumb_elf_header.txt`).

## Undefined symbols (analyze `-Oz`)

`fabsf`, `log2f`, `powf`, `sqrtf`, `lrintf`, `abs`, `memset`, `memmove`, `__aeabi_memcpy`, plus sibling `al_pitch_*` / `al_scratch_bytes` when objects are separate.

Linked footprint **UNKNOWN** until resolved against device libm/aeabi and CFW link script — expect additional bytes beyond 5686.

## Comparison to A0 budget

A0 tip free extension after reserve ≈ **2212** B. A1 core `-Oz` text alone ≈ **5686** B ⇒ **linked firmware size feasibility BLOCKED** without size recovery, profile cuts, or cave/ext strategy changes (out of A2A implementation scope).

## Reproduce

`cd research/audio_lab_a2a && make thumb`
