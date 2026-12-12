# P1A §21: proposed physical-device diagnostic protocol

**Not authorised for execution.** For owner review after a separate packaging decision.

P0 already confirmed (owner, 11 Dec 2026 America/Phoenix): installed `1.3.0-FreePlay0.2g`, backups, and recovery **accessibility**. Independent SHA-256 verification of the diagnostic artifact and recovery copies is still required before install (`P0_OWNER_HARDWARE_PREFLIGHT.md`).

## Steps (when later authorised)

1. Verify installed firmware version string and **SHA-256** of recovery copies (`PlayPlus_v1.3.0.ppf`, known-good `1.3.0-FreePlay0.2g`).
2. Verify SD card / project backups are current.
3. Confirm normal operation baseline (boot, sample, synth, MIDI) — P0 already PASS as owner-confirmed.
4. Identify the exact diagnostic artifact and its SHA-256 (from the packaging review).
5. Install only by the method approved in that review.
6. On Genesis config, use the approved trigger (provisional offline: Shift+Top) and record the toast `H n… f… L… s… Y|N` under representative projects.
7. Exit Genesis normally (Back).
8. Re-check Play+ sample / synth / MIDI.
9. Restore `1.3.0-FreePlay0.2g` (or stock) per `research/g5c_3/09_rollback_procedure.md` when finished or on abort.

## Abort if

- Unexpected allocation / fatal OOM behaviour
- Toast `heap ?` (invalid metadata) on a normal project
- Frozen UI, unexpected audio, resets
- Missing recovery artifacts or unexpected firmware identity
- Hash mismatch on the install or recovery media
