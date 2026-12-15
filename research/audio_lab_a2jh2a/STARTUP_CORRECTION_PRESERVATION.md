# Startup wrapper preservation

| Requirement | Evidence |
|---|---|
| Hook `@0x600303a0` | Build report: BL → `cfw_reset_init` |
| Continues to `0x6015091c` | expect/stock callee unchanged |
| Wrapper size 28 B | `.text.cfw_reset_init` `0x1c` |
| 256 B zero only | Unchanged source; no adjacent edits |
| Layout via ordinary `cfw_ram_check` | Cold entry H2A19 layout `0xCF080100` |
| Wrapper source unmodified | Diff limited to `cfw_ram_check` + define |

H2A16 layout mismatch still re-inits ownership. H2A17/H2A18 synthetic time skew does **not** clear under correction (startup path is the reset contract).
