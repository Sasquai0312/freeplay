# Target architecture report

## Play+ 1.3.0 (primary)

| Item | Value | Evidence |
|---|---|---|
| Device | Polyend Play+ | `cfw/targets/playplus-1.3.0/target.json` |
| Image | rt1062 app `0x60030000`–`0x60190a64` | `target.json` |
| ISA | Thumb-2 | `-mthumb` |
| Triple | `thumbv7em-none-eabihf` | `cpu` flags |
| CPU | Cortex-M7 | `-mcpu=cortex-m7` |
| Float ABI | **hard** | `-mfloat-abi=hard` |
| Compiler (CFW) | clang freestanding `-Oz` | `cfw/tools/build.py` / A0 |
| Compiler (this host) | Ubuntu clang 18.1.3 | `results/a2b_env.txt` |
| Calling convention | AAPCS / Thumb bit on symbols | `symbols.ld` header; vdev HLE |
| Alignment | 4-byte File objects; natural ARM | CFW sources |

## Play vs Play+

Play 1.6.0 RT1062 uses the same Thumb hard-float triple with different base/cave/RAM/symbol addresses (`cfw/targets/play-1.6.0/rt1062/`). K66 is Cortex-M4 — **out of scope** for Play+ Audio Lab claims.

## Runtime helpers expected

From A2A undef list: `fabsf`, `log2f`, `powf`, `sqrtf`, `lrintf`, `memset`/`memmove`, `abs`, possibly `__aeabi_*` depending on compile. Device already uses float in CFW (`mod.c`, tempo, rates).

## Linker regions (Play+)

| Region | Range | Role |
|---|---|---|
| App image | `0x60030000`–`0x60190a64` | Stock + cave hooks |
| Cave | `0x6018ca40`–`0x60190a40` (16 384 B) | CFW cave code |
| Ext | `0x60190b00`–`0x601a0b00` (65 536 B) | CFW extension (`CFW_EXT_*`) |
| CFW RAM | `0x20002700`–`0x20002800` (256 B) | `cfw_ram` |
| Audio out | `0x2000281c` | Forbidden PCM source |
