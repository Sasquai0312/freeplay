# Correction diff

## Files

1. `cfw/targets/playplus-1.3.0/target.h` — `#define CFW_STARTUP_OWNERSHIP 1`
2. `cfw/src/screen.c` — `cfw_ram_check` zeros only on layout mismatch when `CFW_STARTUP_OWNERSHIP`; always stamps `alive_ms = now`

## Not changed

- `cfw_reset_init` body / hook site `0x600303a0`
- Allocator, Apply, GAR, Genesis leave policy, interrupt masking
- No new persistent marker / wrap-window heuristic

## Linked size

| Symbol | Baseline H1G3 | Corrected H2A |
|---|---|---|
| `cfw_ram_check` | `0x6018f910` size `0x40` | `0x6018f910` size `0x38` (−8) |
| `cfw_reset_init` | `0x6018f950` size `0x1c` | `0x6018f948` size `0x1c` (shifted −8) |
| Cave used | 15 938 | 15 930 |
| Ext span | 62 856 | 62 856 |

Hook still: `0x600303a0` → `cfw_reset_init` → stock `__libc_init_array` `0x6015091c`.
