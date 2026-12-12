# C2-S linked sizes (reproduced)

Limit **63 488 B**; reserve **2 048 B**; Clang 18.1.3; verify.py `30019d8d…` unchanged.

| Mode | Ext B | Margin | PPF sha256 (prefix) | Notes |
|---|---|---|---|---|
| c1 | **63 468** | +20 | `6caa65a6…` | Byte-identical to A2I F6i |
| c2 | 62 648 | +840 | `f3316347…` | C2-R match; 18 tbb |
| **c2noj** | **62 984** | **+504** | `85611cd2…` | **Primary candidate**; 0 tbb |
| c2noj_keep | 63 056 | +432 | `4485aa14…` | +72 for Apply hook symbols |
| c1noj | 63 824 | −336 | `27ead644…` | Rejected (over budget) |
| c2noj_lfo / _bc | 62 664 | +824 | `9dd7feb1…` | Identical pair; not zero-tbb path |

All research `.ppf` shredded after hashing.
