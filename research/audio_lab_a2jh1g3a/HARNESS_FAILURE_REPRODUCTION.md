# HARNESS_FAILURE_REPRODUCTION — A2J-H1G3A

## Observed failure

```
RuntimeError: invalid instruction ldrb r6, [r2, #8] at 0x387a
```

Trace: `a2jh1f_lifecycle.boot` → `a2jh1b_ui.Lab` → `g5c2_interact.H` → `session.run_ms`.

Evidence: `research/audio_lab_a2jh1g3/evidence/generate_smoke.json`.

## Reproduction

Same historical `proto.boot.snap` (PC `0x600efa28`, from H1G lineage) against both PPFs:

| Image | Result |
|---|---|
| Uncorrected `3840fb65…` | **OK** (`H` reaches UI) |
| Corrected `23637235…` | **FAIL** at `0x387a` |

## Gate GA02

**PASS** — original harness failure reproduced on corrected + mismatched snap.
