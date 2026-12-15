# A2J-H5 native Apply and staleness

| ID | Result | Notes |
|---|---|---|
| H5-C01 | **PASS** | empty Apply |
| H5-C02 | **PARTIAL** | occupied confirm not observed (`confirm=0`) |
| H5-C03 | **PASS** | Back clears confirm |
| H5-C04 | **PARTIAL** | region bounds not separately hashed |
| H5-C05..C08 | **PASS** | note/vel/dur/activation invalidate stale Apply |
| H5-C09..C10 | **PARTIAL** | pattern/track switch UI not fully automated |
| H5-C11..C12 | **PASS** | failed acquire / stale Apply |
| H5-C13 | **PARTIAL** | Fail-4 diag poke; exact restored-state not fully proven |
| H5-C14 | **PASS** | Fail-7 `recovery=1` |
| H5-C15 | **PASS** | recovery-locked Apply refused |
