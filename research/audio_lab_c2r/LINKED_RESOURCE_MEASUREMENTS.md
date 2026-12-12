# C2-R: linked resource measurements

All sizes are production `link.py` extension spans `0x60190b00..end` from retained `link.map` artifacts. Candidate `.ppf` files were shredded after hashing; not flashable deliverables. Reserve **2 048 B** kept. A2I limit = **63 488 B**.

## Summary

| Image | Codegen | Ext B | vs C1 A2I (63 468) | Margin vs 63 488 | Production tbb sweep |
|---|---|---|---|---|---|
| **F6i C1 (frozen A2I)** | `irmerge` | **63 468** | 0 | **+20** | PASS |
| F6i C2 | `irint` | **62 648** | **−820** | **+840** | PASS (18 sites; no unsized tbb) |
| F6i C2 + `-fno-jump-tables` (CFLAGS) | `irint` | **62 984** | −484 | **+504** | PASS (0 tbb) |
| F1 C1 (A2F) | `irmerge` | 60 840 | — | — | PASS |
| F1 C2 | `irint` | 59 704 | — | — | **FAIL** `0x601959e6` |
| F1 C2 + `-fno-jump-tables` (CFLAGS) | `irint` | 60 112 | — | — | PASS (0 tbb) |

Preferred extra-margin goal ≥512 B: **met by F6i C2 irint (+840)**; F6i C2+nojumps lands at +504 (under goal, still positive vs limit).

## Toolchain (all builds)

| Item | Value |
|---|---|
| Clang / LLVM | Ubuntu **18.1.3** |
| Capstone / Unicorn | 5.0.7 / 2.1.4 |
| `verify.py` | SHA-256 `30019d8d…` **unchanged** |
| G6D | `5fbdddf9…` |
| Research tip | `2e400d5` (A2I frozen hardening reference) |

## Notes

- Applying `-fno-jump-tables` only at **bitcode→object** codegen is a no-op (identical `.o` hashes). It must be on **CFLAGS for C→bitcode** as well.
- F6i C2 saves **820 B** vs frozen C1 without changing production `verify.py` and without removing features or cutting reserve.
- **C2 is not adopted into production.** C1 `irmerge` remains the approved codegen.

Machine-readable copy: `results/measurements.json`.
