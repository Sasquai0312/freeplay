# Evidence index

Offline only. The reconstructed container was an emulator input. It was shredded after these logs were saved. It is not in this tree. Container SHA-256 `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c`.

Runs are from the evening of 12 Dec 2026, America/Phoenix (the machine clock was 13 Dec 2026 UTC).

## Documents

| File | What it holds |
|---|---|
| `BASELINE_PROVENANCE.md` | Frozen C2-A, A2J-A, P1B-R, and the statement that no A2J-A2 image was linked |
| `NATIVE_SOURCE_REVISION_AUDIT.md` | Revision candidates, with the live pool entry |
| `SOURCE_MUTATION_COVERAGE.tsv` | Load, replace, PCM, trim, undo, project, pool |
| `PROJECT_LIFECYCLE_AUDIT.md` | SL5 limitation and the earliest verified invalidation point |
| `ACTIVE_ANALYSIS_EXIT_TRACE.md` | SI10 order, plus SL6 and SI9 |
| `SOURCE_VALIDITY_CONTRACT.md` | Five requirements. Snapshot semantics called out and not implemented |
| `SOURCE_INTEGRITY_CANDIDATES.md` | A through E, none linked |
| `SOURCE_INTEGRITY_REGRESSION_RESULTS.md` | SI, SL, and the separate suites |
| `ALLOCATION_IMPACT_REPORT.md` | Leave counts and the 1,256-byte session |
| `LINKED_RESOURCE_REPORT.md` | 63,284 / margin 204 / reserve 2,048 |
| `ACCEPTANCE_GATE_MATRIX.md` | JA2-1 through JA2-13 |
| `NEXT_PHASE_RECOMMENDATION.md` | `A2JA2_SOURCE_INTEGRITY_PARTIAL` and the dependency-audit recommendation |
| `tools/a2ja2_source.py` | SI1–SI12 harness |

## Machine-readable traces

| File | SHA-256 |
|---|---|
| `results/si/summary.json` | `0fe81d4f89e8d850eb865a72ac55c5c73e7f456ded9d2087bc6b3aa1474dba95` |
| `results/sl/summary.json` | `d56c86a57294c960df1e219dadf341c7d434314b2d00290c5c625c350bacfe35` |
| `results/apply/apply_full.log` | `7d5741f8d1926415fa6073822f4e648a38a93d4aa0ed39c04801c67aa26ca259` |
| `results/apply/a2i_native_apply.json` | `e6f324eb3a074dd2471dc9071751316f0127cde91d59201374255a3bb60d7497` |
| `results/aba/identity_aba.log` | `5948ff08f102b88ef98a8fad54f9c7c774682bfcd2aa357635bae5290f9f6544` |
| `results/suites/check_code.log` | `1eb3e5cbb97c8e975bb2df4243febfe888fd576c846ebeb569a597b8af944de4` |
| `results/suites/emu_slice.log` | `12cc2d33c799ccf6f2f1f9a960a6e900461a4b502fd202d0d202d2f43b351548` |
| `results/suites/a2ja2_g5c2_interact.log` | `ac1478ec64044e724add00d6a479b69ce9821be81bd967340ac86db647e06293` |
| `results/suites/a2ja2_g5c2_8lab.log` | `88e9e268a0da1998dfd6520a6be893b2c9eb05b348ba5c5931cd18155996622c` |
| `results/suites/a2ja2_g6d_scale_seed.log` | `a2d043e2f5a3e60ad9f2f42f683da53c2f582dd7793404e946277d889f3c7c33` |

Per-scenario JSON sits beside the summaries. The live `a2h_multi` pool entry is `results/si/summary.json` → `pool_entry.hex` `e0ab0420e4ab0420e4ab04208858010000442c476132685f6d756c7469000000000000000000000000000000000000000000000000000000`.

## Limits that stay in force

- In-place PCM and same-tuple content replacement are still invisible to Apply.
- Authentic project load was not executed.
- `identity_aba` on this phase’s first Apply card failed in the harness because that card had no `/Samples/a2h_multi.wav`. The 9/9 re-run used the card that contains the fixtures. Those two results stay separate.
- The 15 ms click does not catch `GA_RUN`. SI10 and SL6 do.
- Observed cancel is the Audio Lab phase store. It does not show a stock voice dropping the channel buffer.
- No hardware, no flash, no package, no production merge. P2 stays blocked. A2J-B does not start.

## Pull request

Creating the pull request against `cursor/audio-lab-a2ja-session-lifecycle-3a35` was refused: the GitHub account must be a collaborator. The branch is on the remote. Compare:

https://github.com/Sasquai0312/freeplay/compare/cursor/audio-lab-a2ja-session-lifecycle-3a35...cursor/audio-lab-a2ja2-source-integrity-3a35
