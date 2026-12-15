# A2J-H4 correction diff

## Change

In `cfw_genesis_input`, after the `ST_CFG` encoder block and before knob swallow:

```c
if (kind == 4 && g->st == ST_ERR)
    return 1; /* consume; do not forward to stock while Genesis owns ERR */
```

## Scope

- File: `cfw/src/genesis_ui.c` (base) and Audio-lab patched worktree `genesis_ui.c` used by the irint build.
- No global input dispatch, startup wrapper, rollover, allocator, or storage changes.
- Preserves CFG/PREV/CONFIRM encoder editing, Generate/Regenerate, Back, confirm, recovery click gating, and post-exit native encoder.

## Build

```bash
# From an H2A-prepared worktree with Audio lab patches applied:
# insert ST_ERR consume, then:
CFW_EXT_CODEGEN=irint CFW_EXT_CFLAGS='-fno-jump-tables' CFW_SKIP_LLD=1 \
  python3 cfw/tools/build.py cfw/targets/playplus-1.3.0/target.json --out /tmp/a2jh4-corr
```

Helper: `research/audio_lab_a2jh4/tools/a2jh4_build.sh`  
Patch helper: `research/audio_lab_a2jh4/tools/a2jh4_err_encoder_swallow.patch`

## Measured cost

| Metric | Delta |
|---|---|
| Extension span | 0 |
| Cave usage | 0 (still 15,930) |
| `tbb`/`tbh` | 0 |
| Unexpected stock bytes | 0 |
| Verifier | 43/43 PASS |

PPF SHA-256: `6042e06212d80a15fea20c40223542da7511d856307c3ed6e85b68cfb99c5524`
