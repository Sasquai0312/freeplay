# C2-S WP3: production verifier results

Production `cfw/tools/verify.py` SHA-256 `30019d8d…` — **not modified**. Experimental `cmp.w` recognition **not** used.

| Check | C1 | c2noj | c2noj_keep |
|---|---|---|---|
| `check_code` (production sweep, all text+rodata) | **0 errors** (635s) | **0 errors** (631s) | **0 errors** (627s) |
| tbb/tbh unsized failures | 0 | 0 (0 tables) | 0 |
| `emu_slice.py` (Unicorn) | **43/43 PASS** | **43/43 PASS** | **43/43 PASS** |
| Full `verify.py` CLI (check_code+emu as one process) | NOT_RUN as single process (prior env hang risk); components above cover the same checks | same | same |

Logs: `results/check_code_full.log` (copied per image under results/), `results/emu_slice.log`.
