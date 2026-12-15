# Production verifier results

```bash
cd /tmp/a2jh2a-corr-wt
python3 cfw/tools/verify.py cfw/targets/playplus-1.3.0/target.json \
  /tmp/a2jh2a-corr/PlayPlus_FreePlay_01.ppf
```

| Check | Result |
|---|---|
| PPF parse / checksums | PASS |
| Unexpected stock bytes | 0 |
| 417 functions decoded | PASS |
| Startup hook `0x600303a0` → `cfw_reset_init` | PASS |
| `emu_slice` | **43/43 passed** |
| Overall | **PASS** |

Log: `/tmp/a2jh2a-corr/verify_static.log` (copied intent: `evidence/`).
