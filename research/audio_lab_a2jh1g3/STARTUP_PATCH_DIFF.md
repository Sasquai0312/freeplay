# STARTUP_PATCH_DIFF — A2J-H1G3

## Pre-edit verification

| Item | Value |
|---|---|
| Target | PlayPlus 1.3.0 |
| Site | `0x600303a0` |
| Bytes | `20f1bcfa` |
| Instruction | `bl #0x6015091c` |
| Callee | `__libc_init_array` |
| Continuation | `0x600303a4` `cpsie i` |
| Stack | MSP `0x20060000` already set |
| `.data`/`.bss` | Complete before site |
| Consumers | Not yet executed |

Matches A2J-H1G2. **Gate HG3-A03 PASS.**

## Authorized edits

1. `cfw/targets/playplus-1.3.0/target.json` — one hook:

```json
{
  "what": "Reset_Handler: __libc_init_array after .bss clear (CFW scratch ownership init)",
  "kind": "bl",
  "addr": "0x600303a0",
  "expect": "0x6015091c",
  "symbol": "cfw_reset_init"
}
```

2. `cfw/targets/playplus-1.3.0/symbols.ld` — `fw_libc_init_array = 0x6015091d`
3. `cfw/src/screen.c` — `cfw_reset_init` zero loop + call/tail to stock CRT

## Linked result

| Item | Value |
|---|---|
| Patched BL bytes | `5ff1d6fa` → `bl #0x6018f950` |
| `cfw_reset_init` | `0x6018f950` (cave), size `0x1c` |
| Unexpected stock bytes | **0** |
| Ext span | 62,856 (unchanged; stub in cave) |
| Cave | 15,910 → 15,938 (+28) |

Corrected PPF SHA-256: `23637235314dbb9afc3a85c0ed563961c8a69c64fd64abe23f6f7076981f6766`
