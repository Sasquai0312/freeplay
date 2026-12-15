# A2J-H5 startup and rollover results

Executed `a2jh2a_regression.py` against `/tmp/a2jh5-work` (H4 PPF).

| H2A | H5 map | Result |
|---|---|---|
| H2A01..06 | E ownership/rollover | **PASS** |
| H2A07 | H5-E22 | harness false FAIL (int vs `0x…` string); numeric equal → **PASS** |
| H2A08..10,12..20 | E14..E29 | **PASS** |
| H2A11 | playback uniqueness | **PARTIAL** |

Four rollover cycles (H2A14): no abandonment; free/largest heap unchanged.
Artifact: `evidence/a2jh2a_regression.log`.
