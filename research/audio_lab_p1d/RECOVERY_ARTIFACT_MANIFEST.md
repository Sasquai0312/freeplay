# Recovery artifact manifest

Owner recovery verification is **not passed**. It stays pending until the owner confirms the full SHA-256 of the local file they would actually use. This phase did not generate a replacement recovery image.

## Stock recovery

| Field | Value |
|---|---|
| Filename | `PlayPlus_v1.3.0.ppf` |
| Expected size | 4,098,017 bytes |
| Expected SHA-256 | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| This machine | The copy at `/agent/repos/freeplay/PlayPlus_v1.3.0.ppf` still matches that size and digest |
| Owner confirmation | **Pending.** Hash the file you would put on the card |

Role: last-resort rollback to stock Play+ 1.3.0.

## Preferred recovery, `1.3.0-FreePlay0.2g`

| Field | Value |
|---|---|
| Filename | `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf` |
| Expected size | 4,267,913 bytes |
| Expected SHA-256 | `6b4ce1aedb61f2cd5fe3dc7966bf7a044622ca01ff4d46950bf4cccc207c3af3` |
| Card name, only if a later procedure installs it | `PlayPlus_FreePlay_01.ppf` |
| Owner confirmation | **Pending** |

The previously published parts are still in the private folder from 1 December 2026, owned by Justin Jacobs:

https://drive.google.com/drive/folders/1HA81B3kL9I8OQWcZL7Kn8lTLoJgBYnBh

This agent can see the names and sizes. It cannot read the part bytes (`readable: false`). The folder README is readable and still gives the join order. Do not treat that as a fresh hash of the bytes.

| Part | Bytes | SHA-256 from the existing README | Link |
|---|---:|---|---|
| `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf.part00` | 700,000 | `eae162235ee724f927ba4f2ee7a269655606affafcdffcd0204dfd69942b66b5` | https://drive.google.com/file/d/1twCrbREwsBA31jAZViqtInMvFFYAXPm8/view |
| `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf.part01` | 700,000 | `a746c93f96cf837f7489aa41e9e0157c3a592de7456148bc443e0032df1cad90` | https://drive.google.com/file/d/16Nu3NMyulzRPVrA3WtjuSgKnztSFVCIj/view |
| `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf.part02` | 700,000 | `041f4c30404d811b4ba3499ce7fddc2f55077c9cf4abeb5b35b3ba9f4f4297fb` | https://drive.google.com/file/d/115rUK3JfDewZWlmhTkx5TW2kIWfsGEPu/view |
| `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf.part03` | 700,000 | `c0d9a68d8da63cb4f45e33573c8ced0ad56d23fac371cc4ac7b3ef769f71b65e` | https://drive.google.com/file/d/1BQtcRghgNIdlcreNCMKnbISuNBEa2Pmg/view |
| `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf.part04` | 700,000 | `693d3f15759e676f48ec3bc49aec2ed7e377d542d7a1fd8a1ca5b33797bc5b8f` | https://drive.google.com/file/d/10T0WCtL8x8IjODPLD4GeXh6p0ko2Qlgz/view |
| `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf.part05` | 700,000 | `d89466c18cd14a64d1d4571b48dfea67df5ac9d7670ee1bdabb1763e482d74ca` | https://drive.google.com/file/d/1rSKiQObFG_v4H_mf0lxfGW62YY5Dqe_N/view |
| `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf.part06` | 67,913 | `ed263e43f34e48218831a062aa2efd98349d8958026f500c51bea78120883501` | https://drive.google.com/file/d/1i_ijTq9p21z-qKRqmJcvEBbAXKVdKfwF/view |

Join those seven parts in order. `part00` through `part05` are 700,000 bytes. `part06` is 67,913 bytes. The joined file must be 4,267,913 bytes and must hash to `6b4ce1aedb61f2cd5fe3dc7966bf7a044622ca01ff4d46950bf4cccc207c3af3`.

The same folder still holds the ZIP fallback, 4,268,163 bytes, SHA-256 `1385c70edbb1ddabf756555e50f8a9ab80ee98a6805b912f5b70059a3e2bb897`, parts `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.zip.part00` through `part06`. The README in that folder lists those part hashes. The ZIP is a second copy of the same ppf, not a different firmware.

## Diagnostic candidate

Not a recovery image. See `PART_MANIFEST.md`.

Do not mix 0.2g `part00`–`part04` with diagnostic `part006` or `part007`. The first five 700,000-byte slices share hashes. The files diverge after that.
