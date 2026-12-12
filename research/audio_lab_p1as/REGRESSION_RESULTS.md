# P1A-S regression results (official diag image 63 484 B)

| Suite | Result | Notes |
|---|---|---|
| Host probe model | **PASS** | `tests/test_heap_probe_host.py` |
| Production `check_code` | **0 errors** | verify.py `30019d8d…`; `fw_sbrk_end` symbol |
| emu_slice | **43/43** | Newly executed |
| Apply hard | **49/49** | Newly executed |
| Native Apply full | **263/263** | Newly executed |
| TBB | **0** | |

## Distinctions

| Item | Status |
|---|---|
| Suites above | **Newly executed** on P1A-S diag |
| Firmware-backed Shift+Top capture under malloc hooks | **NOT_TESTED** |
| On-panel diagnostic presentation | **Not implemented** |
| Physical / hardware | **NOT_TESTED** |
| Pre-fix diag image Apply (hardcoded sbrk literal) | Supplementary 49/49 + 263/263 before symbol fix |
