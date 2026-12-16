# Project Open / Save results

## Open Project (H5-E06..E10)

- Preview in initial `Project`, ordinary Back, snapshot retired / preview invalid.
- File > Open Project cancel leaves project unchanged (E06 PASS).
- Actual browser load of `Gamma01` (turns=2, home=False) (E07 PASS).
- Fresh Generate after Gamma uses matching `s16.gar` + length 16 (H1F methodology); DONE nev=7 (E10 PASS).
- Actual load of `Delta01` (turns=1, home=True) (E08 PASS).
- Old preview remains ineligible despite matching cloned SETTINGS IDs (E09 PASS).

## Save Project (H5-E11)

Stock addresses verified in execution traces:

| Boundary | Address | Observed |
|---|---|---|
| Save handler | `0x600e6b80` | hit |
| Save routine | `0x60102b10` | hit (lr `0x600e6b84`) |
| Init call site | `0x60102b32` | project-init lr `0x60102b36` |
| Init target | `0x600cd09c` | hit |

Existing `/Project/settings` plant taken. Genesis retired before Save. Init path executed.

## Recovery across replacement (H5-E12)

Fail-7 lock via Pages→Genesis chain; Gamma replacement; recovery remains 1; Apply blocked; allocator lifetime unchanged (`0x2004c0c8`).
