# C2-A production verifier results

Production `verify.py` **unchanged** (sha `30019d8d…`). No experimental `cmp.w`.

| Image | check_code | tbb-related | emu_slice |
|---|---|---|---|
| c2noj | **0 errors** | 0 | **43/43** |
| c2noj_keep | **0 errors** | 0 | **43/43** |
| C1 (reference rebuild) | inherited clean / size identity | 19 tables present | inherited A2I |

Logs: `results/check_code/`, `results/emu/`.
