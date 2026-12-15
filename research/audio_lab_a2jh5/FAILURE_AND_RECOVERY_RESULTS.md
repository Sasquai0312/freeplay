# A2J-H5 failure and recovery

Covered primarily by Groups C/D and H2A09.

- Fail-7 recovery lock: **PASS** (`LOCK` toast, `recovery=1`).
- Fail-4 restoration: **PARTIAL** (diag 4 exercised; exact historical restored-state equality open).
- Returning failures invalidate eligibility: **PASS** (miss, bad magic/version/checksum/trunc/trail/flags).
- Recovery preserved across returning failure while locked: **PASS** (H5-D22).
