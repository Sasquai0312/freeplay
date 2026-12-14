# Evidence index

| Record | Role |
|---|---|
| `BASELINE_PROVENANCE.md` | Unchanged H1D container |
| `DEFECT_REPRODUCTION.md` | Short miss / long detect |
| `RESET_MARKER_OWNERSHIP_AUDIT.md` | Why every candidate fails |
| `CFW_LAYOUT_COMPATIBILITY.md` | 256-byte window full |
| `INITIALIZATION_PUBLICATION_CONTRACT.md` | Design-only contract |
| `INTERRUPT_ACCESS_AUDIT.md` | `mod_live` dependency |
| `RESET_REGRESSION_TRACE.tsv` | HG1A–HG1O / AUTH |
| `PERSISTENT_OWNER_VALIDATION.md` | Owner-root status without correction |
| `POST_INITIALIZATION_REGRESSION.md` | Suite not run as correction gate |
| `RECOVERY_STATE_ASSESSMENT.md` | Recovery policy still unresolved |
| `ROLLOVER_DEPENDENCY_STATUS.md` | Millis wrap still separate |
| `RESOURCE_MEASUREMENTS.md` | Zero delta |
| `ACCEPTANCE_GATE_MATRIX.md` | HG1-01..HG1-17 |
| `REMAINING_DEPLOYMENT_BLOCKERS.md` | Blocker list |
| `NEXT_PHASE_RECOMMENDATION.md` | Decision and next action |
| `evidence/defect_repro.json` | First-write traces |
| `evidence/bss_prelude_access.json` | Live stock use of `0x20002800`..`15` |
| `evidence/bss_prelude_literals.json` | Literal refs into the prelude |

`CORRECTION_DIFF.md` is omitted: no correction was implemented.

## Native addresses

| Item | Address / value |
|---|---|
| `cfw_ram` | `0x20002700` |
| `fw_millis` | `0x200064c8` |
| `.bss` clear | PC `0x60030392` |
| Detect zero | PC `0x6018f932` |
| Miss stamp | PC `0x6018f93e` |
| Layout constant | `0xcf080100` |
| Seeded pages | `0x200489f0` |
| Short alive seed | `0x100` |
| First check | `vp.ms≈1951` |
| `.bss` prelude | `0x20002800`..`0x20002815` |

## Limitations

- Synthetic retained-memory model only.
- No physical warm reset.
- No correction, no post-correction functional suite.
- Mid-acquisition reset still untested.
- Millis rollover not investigated.
