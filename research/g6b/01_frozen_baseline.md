# Frozen baseline

The optimized Alpha 1 image and its tag were not modified.

| Item | Value |
|---|---|
| Implementation commit | `7f40dcf09ebc2351848e21e7bebe6de494d7366b` |
| Tag | `genesis-v0.2-alpha1-optimized-owner-validated` (peels to that commit) |
| Earlier tag | `genesis-v0.2-alpha1-owner-validated` at `6e28718856c25af9d1c9a30a26a438e4fe7886a6` |
| Firmware | `PlayPlus_FreePlay_Genesis_v0_2_Alpha1_Optimized.ppf` |
| Card name | `PlayPlus_FreePlay_01.ppf` |
| Version | `1.3.0-FreePlay0.2e` |
| Size | 4,255,906 bytes |
| SHA-256 | `777461547a86d635c1c1d4bd7dafd01c4e406089cd2d53083a266768269bfdc0` |

`7f40dcf` is an ancestor of this branch. G6B started at `d95a193dbaabe4a86077c53f26eb89c18990e338` on `cursor/g6a-native-polyphony-discovery`.

Also left in place:

| Image | Version | Size | SHA-256 |
|---|---|---|---|
| Alpha 1 before the size pass | `1.3.0-FreePlay0.2d` | 4,271,087 | `39a061780b16832de063d30a248233405be40378e2dffe9833ac15b8bf193228` |
| v0.1 | `1.3.0-FreePlay0.1b` | 4,236,752 | `5dc172f7262d7bda29d9b250ddc09bd70265dd96321e2c35cc8eef34856c4f26` |

Stock input used by the build is `PlayPlus_v1.3.0.ppf`, SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`.

The owner reported all 15 G5F hardware checks passed. That record stays in `research/g5f/`. On this same 0.2e image the owner later confirmed one native Major chord: root 60, identifier 3, simultaneous notes 60, 64, and 67 (`NATIVE_MAJOR_CHORD_PLAYBACK_HARDWARE_VERIFIED`). The image bytes were not changed. Rollback for this candidate is the 0.2e image above.
