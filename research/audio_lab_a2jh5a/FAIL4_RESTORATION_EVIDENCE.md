# Fail-4 restoration (H5-C13)

- Injection: `diag_fail_at=4` (`OFF_DIAG`) after valid Generate on occupied+sentinel destination.
- Writer trace: `genesis_midi_begin`≥1, `fw_step_toggle`≥1, `genesis_midi_apply_ex`≥1, `genesis_midi_restore`≥1.
- Destination digest identical before/after; sentinel step 40 remains on; `recovery=0`.
- Independent Fail-7 control: `recovery=1`, LOCK caption — instrumentation distinguishes restore vs lock.
- Evidence: `evidence/C13.json`, `evidence/C13_fail7_control.json`.
