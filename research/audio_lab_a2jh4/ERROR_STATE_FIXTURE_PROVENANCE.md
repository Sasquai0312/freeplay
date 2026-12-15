# A2J-H4 error-state fixture provenance

Pre-correction experiments used H3-era H2A PPF `3fe94051…`. Post-correction used H4 PPF `6042e062…`.

## Pre-correction works

| Work | Role | Notes |
|---|---|---|
| `/tmp/a2jh4-work` | Valid s64 | Copy of `/tmp/a2jh3-work` |
| `/tmp/a2jh3-work-miss` | Missing GAR | Shared |
| `/tmp/a2jh3-work-trunc` | Truncated | Shared |
| `/tmp/a2jh4-work-badsum` | Invalid checksum | Built this phase |
| `/tmp/a2jh4-work-s16` | Length mismatch (s16 vs len 64) | Built this phase |

## Post-correction works

| Work | Snap SHA-256 (prefix) |
|---|---|
| `/tmp/a2jh4-corr-work` | `882e36f7041bbf6e…` |
| `/tmp/a2jh4-corr-work-miss` | (matched `--gar none`) |

GAR `s64.gar` SHA-256: `6c69fcdf0e750c5f7ca6a7c6beeedc8096a2017163d46ff680d81e92b1e3d158`.

All snaps: GAR/fixture written **before** `stage.stage`. No post-restore `prepare_card` during boots.
