# Evidence index

| Record | Role |
|---|---|
| `BASELINE_PROVENANCE.md` | Unchanged H1D container and parent commits |
| `PERSISTENT_STATE_OWNERSHIP.tsv` | Owners, allocators, reset lifetimes |
| `STARTUP_INITIALIZATION_ORDER.md` | Boot order and the miss window |
| `NATIVE_RESET_MECHANISM.md` | Supported vs blocked reset mechanisms |
| `RESET_EXECUTION_TRACE.tsv` | HG1–HG12 and AUTH results |
| `PERSISTENT_POINTER_VALIDITY.md` | Address match ≠ ownership |
| `SNAPSHOT_AND_RECOVERY_LIFECYCLE.md` | Leave vs detect vs miss |
| `POST_RESET_FUNCTIONAL_RESULTS.md` | Functional checks and acquisition limits |
| `TIMER_DEPENDENCY_INVENTORY.md` | Millis guards; rollover deferred |
| `CORRECTIVE_PROPOSAL.md` | Unlinked handshake proposal |
| `ACCEPTANCE_GATE_MATRIX.md` | HG01–HG16 |
| `REMAINING_DEPLOYMENT_BLOCKERS.md` | Independent blockers |
| `NEXT_PHASE_RECOMMENDATION.md` | Decision and next action |
| `evidence/early_window.json` | First-check detect vs miss |
| `evidence/reset_traces.json` | Full hook/Lab traces |
| `evidence/reset_execution_trace.tsv` | Working copy of the matrix |
| `tools/a2jh1g_reset.py` | Scenario harness |
| `tools/a2jh1g_early_window.py` | First-check stop harness |

## Commands

```bash
# Unchanged relink
C2A_KEEP_PPF=1 STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf \
  G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh1/tools/a2jh1_build.sh /tmp/a2jh1g-wt /tmp/a2jh1g-out

# Boot snapshot
VPLAY_DIR=/tmp/a2jh1g-vplay python3 - <<'PY'
import os, sys
sys.path[:0]=['cfw/vdev']
import boot, stage
boot.fnnames=lambda:(lambda pc:hex(pc))
gar=open('/tmp/a2jh1a-gar/s64.gar','rb').read()
stage.stage('/tmp/a2jh1g-out/PlayPlus_FreePlay_01.ppf', None,
            '/tmp/a2jh1g-vplay/proto.boot.snap', seconds=90, quiet=True,
            sd_files={'/AudioLab/source.gar': gar})
PY

python3 research/audio_lab_a2jh1g/tools/a2jh1g_reset.py
python3 research/audio_lab_a2jh1g/tools/a2jh1g_early_window.py
```

## Native addresses

| Symbol | Address / value |
|---|---|
| `cfw_ram` | `0x20002700` |
| `alive_ms` | `0x20002704` |
| `pages` | `0x200027fc` |
| `fw_millis` | `0x200064c8` |
| `.bss` clear (zeros millis) | PC `0x60030392` |
| Check zero path | PC `0x6018f932` |
| Check stamp-only path | PC `0x6018f93e` |
| Layout | `0xcf080100` |
| Example session / pages (HG1) | `0x20046648` / `0x200489f0` |
| Heap head | `0x20039b54` |

## Limitations

- Authentic warm reset BLOCKED.
- HG7 confirmation path NOT_TESTED.
- HG10 mid-init interrupt NOT_TESTED.
- Mid-acquisition reset NOT_TESTED.
- Synthetic planted heap markers are not physical SRAM proof.
- Millis rollover and long-uptime leakage not re-measured.
- Container shredded after traces.
