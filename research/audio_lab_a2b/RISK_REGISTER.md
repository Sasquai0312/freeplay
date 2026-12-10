# A2B risk register

| ID | Risk | Severity | Status |
|---|---|---|---|
| B1 | DSP text ≫ tip feature budget | Critical | Verified concern |
| B2 | 41 KiB scratch with no mapped region | Critical | Unresolved |
| B3 | No ARM linker for measured linked ELF here | High | Blocked measurement |
| B4 | Blocking `al_analyze` vs UI | High | API gap documented |
| B5 | Watchdog unknown | High | Unresolved |
| B6 | Acquisition not offline-validated | High | Inherited |
| B7 | Vibrato / holdout accuracy debt | Medium | Inherited (no tune) |
| B8 | Accidental production integration | High | Process: research branch only |
| B9 | Treating projected size as CFW delta | High | Explicitly labeled projected |
| B10 | Using `fw_audio_out` / IRQ DSP | Critical | Forbidden |

## Blockers for VALIDATED resources

1. Executable placement fit under reserve policy.
2. Evidence-backed scratch ownership/lifetime.
3. Measured target-linked footprint in a real ARM link + CFW packaging context.
4. Firmware-backed acquisition closure (for end-to-end claims).
