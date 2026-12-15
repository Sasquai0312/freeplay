# A2J-H5 fixture recovery

## Recovered / regenerated

| Fixture | Method | SHA-256 |
|---|---|---|
| `s16.gar` | Historical `/tmp/a2jh1a-gar/s16.gar` | `3fd4e0063a60546431a9906bdfd3c6936c1b07a124ea1a573dee076527f1fe75` |
| `s32.gar` | Regenerated from `s64.gar` (steps=32, FNV-1a) | `4e7281fd0888e2a7e0dadf2b0927620abe5fdf78e49eb42198c7304cf7a2bf62` (matches H1A) |
| `s64.gar` | Historical | `6c69fcdf0e750c5f7ca6a7c6beeedc8096a2017163d46ff680d81e92b1e3d158` |
| `s64_badsum.gar` | Checksum byte flipped | `1f109b631ff41d8c5bae6e3e952feb912da70c53fe7afea17a5c6a11a95403c3` |
| magic/version/flags/trunc/trail | Host-side corruptions of `s64.gar` | See `MATCHED_FIXTURE_MANIFEST.tsv` |
| Matched snaps | `make_matched_snap.py` against frozen H4 PPF | `/tmp/a2jh5-*` |

## Matched-snap contract

GAR is placed **before** `stage.stage(..., keep_sd=True)`. UI boots use `a2jh2_common.boot_lab` (no `prepare_card`).

## Not recovered

| Fixture | Reason |
|---|---|
| `/Projects/Gamma`, `/Projects/Delta` | Source card `/tmp/a2js0c-vplay/sd.img` missing; available SD images have empty `Projects/` (no Beta/SETTINGS, no `aa_short.wav`) |
| Mod `functions.tsv` | Not present under G6D worktrees in this environment |
| Historical G5C-2 snap | Must be remade per image; not counted as current integrated pass without rematch |

Gamma/Delta regeneration procedure exists (`a2js0c_project_load.prepare`) but requires Beta SETTINGS + `aa_short.wav` from the S0C emulator card. Those inputs were not available; tests H5-E06..E12 are **BLOCKED** as fixture incompatibility, not firmware defects.
