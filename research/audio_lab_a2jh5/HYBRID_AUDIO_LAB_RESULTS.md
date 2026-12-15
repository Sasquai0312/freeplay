# A2J-H5 hybrid Audio Lab results

Frozen image `6042e062…`. Reference Generate on `s64.gar`: hash `882377695`, `nev=7`, phase `DONE`.

| ID | Result | Notes |
|---|---|---|
| H5-B01..B09 | **PASS** | entry, acquire, EOF, reference generate, reuse, edits |
| H5-B10 | **NOT_TESTED** | sample-slot not required for hybrid GAR path |
| H5-B11 | **PASS** | phrase mismatch → `ERR_CHANGED` |
| H5-B12 | **PARTIAL** | sens poke did not change record fields |
| H5-B13 | **PASS** | tempo mismatch → `ERR_CHANGED` |
| H5-B14 | **PASS** | `s16` replacement record |
| H5-B15..B17 | **PASS** | Apply 16/32/64 `applied=1` (see `H5-B1*_steps.json`) |
| H5-B18 | **PASS** | Generate does not write notes |
| H5-B19..B20 | **PASS** | miss invalidates; fresh acquire OK |

Same-visit reuse: `new_opens=0` on Generate and Regenerate.
