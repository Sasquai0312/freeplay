# A2I evidence index

| File | Content |
|---|---|
| `P0_OWNER_HARDWARE_PREFLIGHT.md` | P0 closeout |
| `HARDWARE_READINESS.md` | Readiness after P0 |
| `A2I_HARDENING_REPORT.md` | Closeout A–L |
| `ACCEPTANCE_GATE_MATRIX.md` | I1–I10 |
| `PREVIEW_STALENESS_BINDING.md` | I4/I5 |
| `SOURCE_IDENTITY_FINDINGS.md` | I6 |
| `REMAINING_INTERRUPT_REACHABILITY.md` | I2 |
| `ALLOCATOR_CONCURRENCY_ASSESSMENT.md` | I3 |
| `RESET_LIFECYCLE_REPORT.md` | I7/I8 |
| `LINKED_RESOURCE_MEASUREMENTS.md` | I9 |
| `src/genesis_integration/` | Audio Lab + `a2i_hardening.patch` |
| `tools/` | build + Apply harness |
| `results/` | IRQ pins, reproduction |

- `results/apply_final/` — full Native Apply 263/263 (EXIT 0)
- `results/apply_hard/` — targeted hardening 49/49
