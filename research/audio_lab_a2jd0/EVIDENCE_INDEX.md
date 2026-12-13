# Evidence index

Offline research. No image was linked. No device was used. The parent commit is A2J-A2 `f901a3434f498f3a5b77fdc9124d9b34c014de89`.

## Documents

| File | Role |
|---|---|
| `BASELINE_PROVENANCE.md` | Commits, image digest, resource numbers |
| `EVIDENCE_RECONCILIATION.md` | Facts, narrowed assumptions, separate totals |
| `PCM_OWNERSHIP_AND_LIFETIME.md` | DTCM session versus SDRAM frames |
| `PCM_POINTER_ACCESS_MAP.tsv` | One row per pointer or reference |
| `ACQUISITION_EXECUTION_MODEL.md` | Click through Apply |
| `CANCELLATION_DEPENDENCY_AUDIT.md` | SI10, SL6, and the phase gate |
| `ALLOCATOR_CONCURRENCY_DEPENDENCIES.md` | Why the malloc race is not the PCM race |
| `RESET_AND_PERSISTENT_STATE_DEPENDENCIES.md` | Cold boot, early warm reset, millis wrap |
| `ARCHITECTURE_COMPARISON.md` | A, B, C, D |
| `SNAPSHOT_SEMANTICS_PROPOSAL.md` | Owner-review text, not adopted |
| `DEPLOYMENT_DEPENDENCY_GRAPH.md` | Diagram |
| `DEPLOYMENT_DEPENDENCIES.tsv` | Edges E01–E21 |
| `REGRESSION_FIXTURE_REQUIREMENTS.md` | How to repeat the recorded suites |
| `RESOURCE_FEASIBILITY.md` | Measured 204-byte margin, estimated deltas |
| `REVISED_DEPLOYMENT_ROADMAP.md` | Order of later phases |
| `ACCEPTANCE_GATE_MATRIX.md` | D01–D11 |
| `NEXT_PHASE_RECOMMENDATION.md` | `A2JD0_DEPENDENCY_AUDIT_COMPLETE` |

## Commands used

```
git rev-parse f901a34
git checkout -b cursor/audio-lab-a2jd0-dependency-audit-3a35 f901a3434f498f3a5b77fdc9124d9b34c014de89
git show afdbe237a37d4a571b6c24dee870a6c4e4abb613:research/audio_lab_p1br/PHYSICAL_EMULATOR_HEAP_COMPARISON.md
```

Source reads, not builds: `research/audio_lab_a2i/src/genesis_integration/genesis_audio.c`, `genesis_audio.h`, `genesis_ui_audio_lab.patch`, `a2i_hardening.patch`, `research/audio_lab_a2ja/src/a2ja_session.patch`, `research/audio_lab_a2c/src/al_rhythm_min.c`, `cfw/src/sliceview.c`, `cfw/targets/playplus-1.3.0/target.h`.

## Addresses cited from those sources

| Symbol or field | Address or offset |
|---|---|
| `_malloc_r` | `0x60150bf4` |
| `operator new` | `0x600ad664` |
| free-list head | `0x20039b54` |
| heap arena | `[0x2003b264, 0x2005ca64)` |
| `fw_millis` | `0x200064c8` |
| `cfw_ram` | `0x20002700` |
| `fw_import_files` | `0x600ccea1` |
| `fw_inst_vt_sample` | `0x600892e4` |
| audio render hook, as cited by A2G | `0x600ad379` |
| `PROJ_POOL` | project `+0x418` |
| pool entry | 0x38 bytes, channel vector at `+0x00` |
| session | 1,256 bytes, Genesis UI `+3208` |

## Limits

- The sample voice’s pointer was not followed.
- Project load was not executed.
- No new link map exists, so every proposed footprint is an estimate except the 63,284-byte baseline.
- Hardware heap figures are from the diagnostic image at P1B-R, not from the A2J-A container.

## Pull request

Creating the pull request against `cursor/audio-lab-a2ja2-source-integrity-3a35` was refused: the GitHub account must be a collaborator. The branch is on the remote. Compare:

https://github.com/Sasquai0312/freeplay/compare/cursor/audio-lab-a2ja2-source-integrity-3a35...cursor/audio-lab-a2jd0-dependency-audit-3a35
