# A2J-H2 evidence index

## Primary decision

`A2JH2_ROLLOVER_CORRECTION_FEASIBILITY_SUPPORTED`

## Commands

```bash
# Workspace already matched to corrected PPF (or rebuild snap):
python3 research/audio_lab_a2jh1g3a/tools/make_matched_snap.py \
  --work /tmp/a2jh2-work \
  --ppf /tmp/a2jh1g3-corr/PlayPlus_FreePlay_01.ppf \
  --map /tmp/a2jh1g3-corr/link.map \
  --gar s64.gar

A2JH2_WORK=/tmp/a2jh2-work python3 research/audio_lab_a2jh2/tools/a2jh2_rollover.py
```

## Artifacts

| Path | Role |
|---|---|
| `BASELINE_PROVENANCE.md` | Commits, hashes, tokens |
| `MATCHED_FIXTURE_PROVENANCE.md` | Snap/PPF/GAR digests |
| `TIMER_DEPENDENCY_INVENTORY.tsv` | T01–T30 |
| `ROLLOVER_MECHANISM.md` | Counter qualification |
| `PERSISTENT_ALLOCATION_INVENTORY.tsv` | Pre-wrap ownership |
| `ROLLOVER_EXECUTION_TRACE.tsv` | H2-01..15 |
| `REPEATED_ROLLOVER_RESULTS.tsv` | H2-14 cycles |
| `OWNERSHIP_INVALIDATION_ANALYSIS.md` | Q A–C |
| `ACTIVE_STATE_LIFECYCLE.md` | Preview/Apply safety |
| `RECOVERY_LOCK_LIFECYCLE.md` | Unlock defect |
| `INTERRUPT_SIDE_BEHAVIOR.md` | mod_live window |
| `LONG_UPTIME_RESOURCE_ASSESSMENT.md` | Leak + estimates |
| `STARTUP_RUNTIME_OWNERSHIP_SEPARATION.md` | Q E |
| `CORRECTIVE_PROPOSAL.md` | Q F / alts A–D |
| `RESOURCE_FEASIBILITY.md` | Cave/margin |
| `ACCEPTANCE_GATE_MATRIX.md` | Gates |
| `REMAINING_DEPLOYMENT_BLOCKERS.md` | Blockers |
| `NEXT_PHASE_RECOMMENDATION.md` | Stop + next action |
| `evidence/*.json` | Per-scenario traces |
| `evidence/rollover_run.log` | Full harness log |
| `tools/a2jh2_common.py` / `a2jh2_rollover.py` | Reproducers |

## Historical reconciliation (A2G / A2H / A2I / A2JA)

| Source | Claim | H2 disposition |
|---|---|---|
| A2G | `alive_ms` reset detect; wrap orphans heap | Mechanism confirmed |
| A2H `SESSION_ROLLOVER_REPORT` | 7 728 B / 6 objects; corrections rejected | Mechanism confirmed; **sizes recalculated** to 6 560 B hybrid; rejection softened by H1G3 startup zero |
| A2I | Rollover provisionally deferred | Deferred item now researched |
| A2JA | Session rooted in pages→Genesis→audio | Still true; hybrid 84 B session |
| A2JH1G3 | Startup zero at Reset_Handler | Preserved; enables separation thesis |
| A2JH1G3A | Matched snaps required | Applied |

PCM-era memory numbers are **not** current hybrid measurements.

## Firmware

Unchanged. PPF SHA-256 `23637235314dbb9afc3a85c0ed563961c8a69c64fd64abe23f6f7076981f6766`.
