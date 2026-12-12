# C2-R acceptance gates

| Gate | Result | Scope | Notes |
|---|---|---|---|
| C2-R-1 Reproduce historical failure | **PASS** | S | F1int `tbb` @ `0x601959e6` |
| C2-R-2 Explain failure (unsafe vs verifier) | **PASS** | S | Verifier `cmp` vs `cmp.w` gap; table validated |
| C2-R-3 Jump-table structural validation | **PASS** | S | F1int site |
| C2-R-4 Unchanged-verifier C2 ship path | **PARTIAL** | S | F6int LFO OK in isolation; full verify incomplete |
| C2-R-5 Capacity vs A2I (≥512 goal) | **PASS (numeric)** | S | −820 B / +840 margin — **not authorization** |
| C2-R-6 Experimental verifier (separate) | **PARTIAL** | S | Tool present; not production; fixtures minimal |
| C2-R-7 C2 not adopted / PPF shredded | **PASS** | S | Policy enforced |
| C2-R-8 Regression on C2 image | **NOT_TESTED** | — | Not a ship candidate |

## Decisions

| Decision | Value |
|---|---|
| Compatibility | **`C2_COMPATIBILITY_PARTIAL`** |
| Next | Retain C1; optional review of separate verifier extension |
