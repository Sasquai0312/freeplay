# A2J-H4 evidence index

## Decision

| Item | Value |
|---|---|
| Primary decision | `A2JH4_ERROR_INPUT_CORRECTION_OFFLINE_VALIDATED` |
| Next action | Recommend integrated offline acceptance testing (not started here) |
| H3 head | `f8d4813c65384bcd60dae00d6a41bca4a7dce289` |
| Pre PPF | `3fe9405180ccee66ad6c38350112c0c4d6f07780322e00bb7ec221f833c2fef3` |
| Post PPF | `6042e06212d80a15fea20c40223542da7511d856307c3ed6e85b68cfb99c5524` |

## Commands

```bash
# Pre-correction matrix
python3 research/audio_lab_a2jh4/tools/a2jh4_input.py

# Build correction (H2A worktree + ST_ERR swallow)
bash research/audio_lab_a2jh4/tools/a2jh4_build.sh /tmp/a2jh4-corr-wt /tmp/a2jh4-corr

# Matched snaps + postcheck
python3 research/audio_lab_a2jh1g3a/tools/make_matched_snap.py --work /tmp/a2jh4-corr-work \
  --ppf /tmp/a2jh4-corr/PlayPlus_FreePlay_01.ppf --map /tmp/a2jh4-corr/link.map \
  --sd-src /tmp/a2jh1f-vplay/sd.img --gar s64.gar --seconds 50
python3 research/audio_lab_a2jh4/tools/a2jh4_postcheck.py
```

## Key traces

| Artifact | Role |
|---|---|
| `INPUT_EXECUTION_TRACE.tsv` | H4-01..18 pre-correction |
| `NATIVE_STATE_COMPARISON.tsv` | Encoder probes |
| `evidence/H4-09.json` | `forwarded=True`, `fw_enc=5` |
| `evidence/postcheck.json` | Post-correction isolation |
| `/tmp/a2jh4-corr/build.log` | 43/43 PASS |

## Addresses

| Site | Address |
|---|---|
| `fw_in_encoder` | `0x600d9e5c` |
| `cfw_in_encoder` | `0x6018fd44` |
| `cfw_lfo_input` | `0x60195960` |
