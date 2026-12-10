# Audio Lab A2D — Compact Rhythm Resource Proof

Primary: **`COMPACT_RHYTHM_RESOURCES_SUPPORTED`**  
Readiness: **`READY_FOR_RESTRICTED_FOLLOWUP`**  
Branch: `cursor/audio-lab-a2d-compact-resource-proof`

## Reproduce

```bash
# Frozen A2C
make -C research/audio_lab_a2d frozen

# Host E2E
make -C research/audio_lab_a2d test-e2e

# Linked L0–L4 (needs G6D worktree)
git worktree add /tmp/freeplay-g6d 5fbdddf
make -C research/audio_lab_a2d dry-link-all
```

Requires: clang, python3-pyelftools; `lld` optional (primary measure uses `link.py`).
