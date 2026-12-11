# Audio Lab A2E-R: Firmware-Backed Acquisition and Runtime Memory Validation

Primary: **`COMPACT_RHYTHM_OFFLINE_INTEGRATION_PARTIAL`**
Readiness: **`NATIVE_INTEGRATION_BLOCKED`**

Start with `A2E_VALIDATION_REPORT.md`. Gates are in `ACCEPTANCE_GATE_MATRIX.md`, evidence and
reproduction commands in `EVIDENCE_INDEX.md`.

```bash
make -C research/audio_lab_a2e stock-verify     # needs PlayPlus_v1.3.0.ppf at the repo root (not in Git)
make -C research/audio_lab_a2e aeabi-check dry-link
make -C research/audio_lab_a2e vdev             # needs the G6D worktree at /tmp/freeplay-g6d
```
