# Fixture recovery

## Decision

The historical `a2js0c-vplay` SD image was not recovered. Equivalent disposable projects were regenerated from the workspace SETTINGS template (length-prefixed name rewrite only). Not byte-identical to historical S0C card.

## Artifacts

| Artifact | Role | SHA-256 |
|---|---|---|
| `/tmp/a2jh5a-fx/sd_projects.img` | Project SD before snap | `995b81d8f4a682d9c24021008e64f3a9abae7f54d4625086dbc065aa9896df09` |
| Matched work SD | After `make_matched_snap` | `04f81bdbbd33f080dc80567d126a6e9fb6a1f39d2d014a71b3d4a8ad49ba8952` |
| `SETTINGS_Gamma01` / `Delta01` / `Project` | Committed under `fixtures/` | see files |
| `sens15.gar` | Sensitivity mismatch record | `dec7df8ade586a0e238ef075a2a0f33070e5d05578039201721b2913fdb32f26` |
| `s64.gar` / `s16.gar` | Reference GARs (H1A) | `6c69fcdf0e750c5f7ca6a7c6beeedc8096a2017163d46ff680d81e92b1e3d158` / `3fd4e0063a60546431a9906bdfd3c6936c1b07a124ea1a573dee076527f1fe75` |

## Generation

```bash
python3 research/audio_lab_a2jh5a/tools/prepare_project_fixtures.py
python3 research/audio_lab_a2jh1g3a/tools/make_matched_snap.py \
  --work /tmp/a2jh5a-work \
  --ppf /tmp/a2jh5-frozen/PlayPlus_FreePlay_01.ppf \
  --map /tmp/a2jh5-frozen/link.map \
  --sd-src /tmp/a2jh5a-fx/sd_projects.img \
  --gar s64.gar --seconds 50
```

Projects: `Gamma/Gamma01`, `Delta/Delta01`, `Nope`, `Project` (+ `/Project/settings` Save plant). Minimal WAV + samplesMetadata copied where available.
