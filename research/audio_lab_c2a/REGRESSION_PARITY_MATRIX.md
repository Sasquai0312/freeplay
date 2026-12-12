# C2-A WP2: regression parity matrix

| Suite | c2noj | c2noj_keep | Notes |
|---|---|---|---|
| Clean rebuild (size/hash) | **PASS** 62984/`85611cd2…` | **PASS** 63056/`4485aa14…` | Matches C2-S; newly executed |
| Production `check_code` | **0 errors** | **0 errors** | Newly executed; verify.py `30019d8d…` |
| emu_slice (43) | **43/43** | **43/43** | Newly executed on C2-A clean builds |
| Apply hard (49 checks) | **49/49** (450s) | **49/49** (360s) | Newly executed both |
| Native Apply full (263) | **261/263** (2 FAIL) | **263/263** (2027s) | Newly executed both |
| Allocation safety (Apply audits) | Covered in Apply cases | Covered | Via Apply write/alloc audits |
| Failure atomicity | Partial (`failed_analysis` FAIL) | **PASS** in Apply matrix | |
| Bounds / malformed input | Covered in Apply | Covered | invalid_destination, etc. |
| Pattern readback | Covered in Apply | Covered | native step getters |
| Genesis behaviour (Apply path) | Mostly PASS | **PASS** | |
| F-series / production static | check_code + emu | same | No verifier weakening |

## Executed vs inherited

| Item | Status |
|---|---|
| All rows above | **Newly executed in C2-A** (not merely inherited) |
| Physical MIDI / device | NOT_TESTED (offline) |
| Firmware-backed diagnostic UI | NOT_TESTED (P1A-R residual; see safety register) |
| Full host G5C/G6D suites beyond Apply+emu | NOT_RE-RUN; inherited A2I C1 PASS where applicable |

## c2noj Apply failures (detail)

See `CANDIDATE_SELECTION.md`. Failures are `failed_analysis` mid-run checks without `genesis_audio_step` pacer (symbol internalized).
