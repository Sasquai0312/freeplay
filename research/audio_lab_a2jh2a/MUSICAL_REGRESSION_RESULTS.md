# Musical / lifecycle regression

Harness: `a2jh1g3a_regression.py` on corrected matched work `/tmp/a2jh2a-corr-work`.

| ID | Result | Notes |
|---|---|---|
| G3A01 cold Genesis | PASS | |
| G3A02 seven-lab | PASS | depth still limited as H1G3A |
| G3A03 scale/seed | PARTIAL | probe only |
| G3A04–07 Audio Generate/Regen | PASS | hash `882377695` |
| G3A08 Apply 16 | FAIL | missing s16 fixture (H1G3A obligation) |
| G3A09 Apply 64 | PARTIAL | |
| G3A10–12 | PASS / PARTIAL | confirm/staleness |
| G3A13 Fail-4 | PARTIAL | |
| G3A14 Fail-7 | PASS | |
| G3A15 leave retire | PASS | |
| G3A16 heap-preflight | FAIL | wipe-gar path (known obligation) |
| G3A17 reentry | PASS | |
| G3A18 project | PARTIAL | |
| G3A19 ownership | PASS | |

Core Audio Lab Generate/Apply/recovery paths preserved. Outstanding H1G3A gaps **not** claimed resolved.
