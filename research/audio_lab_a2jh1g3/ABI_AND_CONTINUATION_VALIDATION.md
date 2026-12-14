# ABI_AND_CONTINUATION_VALIDATION — A2J-H1G3

From `STARTUP_EXECUTION_TRACE.tsv` / `evidence/validation.json`:

| Step | PC | Notes |
|---|---|---|
| Reset | `0x6003032c` | retained CFW seed present |
| `.bss` store | `0x60030392` | CFW still retained |
| Patched BL | `0x600303a0` | enters stub |
| Stub | `0x6018f950` | |
| CRT | `0x6015091c` | **exactly once**; CFW already zero |
| `cpsie` | `0x600303a4` | original continuation |
| `main` | `0x600303a6` | |

No recursive stub; no duplicate CRT; LR contract preserved via tail.

## Gates

| Gate | Result |
|---|---|
| HG3-A07 ABI | **PASS** |
| HG3-A08 CRT once | **PASS** |
| HG3-A09 continuation | **PASS** |
