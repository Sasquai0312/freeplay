# Evidence index

Sessions ran on the unchanged A2J-H1D image in the emulator, about 12:48 PM to 1:05 PM America/Phoenix on December 14, 2026.

```bash
C2A_KEEP_PPF=1 STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf \
  G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh1/tools/a2jh1_build.sh \
  /tmp/a2jh1f-wt /tmp/a2jh1f-out

python3 research/audio_lab_a2jh1f/tools/a2jh1f_lifecycle.py \
  /tmp/a2jh1f-out/PlayPlus_FreePlay_01.ppf \
  load
```

The same command with `main`, `confirm`, `arm`, `recovery`, `encoder`, `fail`, or `cancel` repeats the other sessions. The card is `/tmp/a2jh1f-vplay/sd.img`, copied from the hybrid image. The boot snapshot is `proto.boot.snap` from that image. Projects Gamma, Delta, and Nope exist only on the copy.

| File | What it holds |
|---|---|
| `evidence/load.json` | Preview, leave, Gamma load, refused stale Apply, fresh preview, Apply |
| `evidence/main.json` | Pattern-id switch, menu-while-open, and the first gesture that re-entered Genesis |
| `evidence/arm.json` | Replacement confirmation and Back |
| `evidence/confirm.json` | Delta01 load after a leave. The single-step occupy-after-preview attempt applied inside Project A because the new events did not overlap that step |
| `evidence/recovery.json` | Lock across leave and Gamma load |
| `evidence/encoder.json` | Error-state turn, tempo unchanged, File menu reached after Back |
| `evidence/cancel.json` | No, then Back to the pattern screen |
| `evidence/fail.json` | Open of `/Nope`; project name becomes empty |
| `PROJECT_LIFECYCLE_TRACE.tsv` | One row per scenario |

The container was shredded after the runs and is not in git. Its SHA-256 is in `BASELINE_PROVENANCE.md`.

## Limits

- The direct project-init call at `0x60102b32` was not executed.
- Indirect callers were not searched.
- `/Nope` did not produce a distinct failure dialog.
- `s64.gar` does not preview on Gamma's 16-step pattern. The fresh Gamma preview used `s16.gar` written over the same directory entry.
- Recovery was armed with the harness poke `diag_fail_at = 7`, then exercised with buttons.
- The pattern-id switch stored the id directly, then pressed Apply.
- Encoder behavior was recorded and not changed.
