# Evidence index

| Record | Role |
|---|---|
| `BASELINE_PROVENANCE.md` | Unchanged H1D container, parent commits, resource counts |
| `SECONDARY_CALLER_DISASSEMBLY.md` | Instruction, function, callers, save gate, sibling New Project path |
| `CALLER_REACHABILITY.md` | Emulator trace and the disposable settings file |
| `EXECUTION_CONTEXT_ASSESSMENT.md` | Class B, with demonstrated order separated from the caller scan |
| `GENESIS_LIFECYCLE_RELATIONSHIP.md` | Retired preview at the init instruction |
| `ACCEPTANCE_GATE_MATRIX.md` | HF1-01 through HF1-10 |
| `NEXT_PHASE_RECOMMENDATION.md` | Decision and the single next action |
| `evidence/caller.json` | Hook trace. SHA-256 `ae4a360ce57b4fa1ee5658d625e353176bc055a6fbe52288e3488faf966cdcac` |
| `tools/a2jh1f1_caller.py` | Observation script |

## Commands

Stock image `/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf`, SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`.

Direct `bl` sites in `0x60030000..0x60190000`:

| Target | Sites |
|---|---|
| `0x600cd09c` project init | `0x600d3186`, `0x60102b32` |
| `0x60102b10` this function | `0x600e6b80`, `0x60105a68` |
| `0x600cd460` new-project sibling | `0x60102ad2` |

Menu pointer `0x600e6b25` only at `0x600ea0bc` (`Save Project`). Dialog pointer `0x601059c5` only at `0x600861b8`.

Relink command and container hash are in `BASELINE_PROVENANCE.md`. Observation command:

```bash
python3 research/audio_lab_a2jh1f1/tools/a2jh1f1_caller.py \
  /tmp/a2jh1f1-out/PlayPlus_FreePlay_01.ppf
```

## Limitations

- The save-question caller at `0x60105a68` was identified from the image and was not entered. The script does not jump to it.
- Hooks were installed after boot. Startup exclusion is the absence of a boot or reset reference, not a trace of reset.
- Indirect calls to project init were not enumerated.
- The boot card has no `/Project/settings`. Saves in that state take `0x600e6b4e` and skip `0x60102b32`. The executed call used a disposable 549-byte settings file at the path the firmware formatted.
- The dirty-byte clear inside `0x600cd09c` is read from the instruction stream. The trace records the byte as 1 on entry to the menu handler and does not read it again after return.
- Gamma, Delta, Apply, confirmation, and recovery were not repeated.
- The container was deleted after the trace. It is not in this branch.

## Blockers left in place

Stock allocator concurrency, empty locks, the check-to-allocation race, nonreturning native allocation failure, vectors 116, 128, and 129, early warm reset, persistent session pointer validity, millis rollover, long-uptime leakage, physical storage completion, DMA destination lifetime, SD card removal, filesystem concurrency, file-content consistency, error-state encoder handling, and physical hardware readiness.

`STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED`. P2 remains blocked. A2J-S1, A2J-B, and A2J-C were not implemented.
