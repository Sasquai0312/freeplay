# Candidate manifest

| Field | Value |
|---|---|
| File | `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf` |
| Card name | `PlayPlus_FreePlay_01.ppf` |
| Version | `1.3.0-FreePlay0.2g` |
| Size | 4,267,913 bytes |
| SHA-256 | `6b4ce1aedb61f2cd5fe3dc7966bf7a044622ca01ff4d46950bf4cccc207c3af3` |
| Source | `d91ce903edf6435f34df5f63b64073c5d399bb36` on `cursor/g6b1-transaction-and-size-hardening` |
| Build | clang 18.1.3, `-Oz`, `thumbv7em-none-eabihf`, Cortex-M7, hard float, `CFW_SKIP_LLD=1` |
| Verifier | PASS. Emulated end-to-end 43/43. Bytes outside the cave and the hooks: 0 |
| Extension | `0x60190b00` .. `0x6019f6f4`. 60,404 of 65,536. Free 5,132. Reserve 2,048. Budget 3,084 |
| Cave | `0x6018ca40` .. `0x60190866`. 15,910 of 16,384. Free 474 |
| Static CFW RAM | `0x20002700`, 256 bytes |
| UI object | 3,200 bytes |

Diagnostic twin, not for the card: 4,270,253 bytes, SHA-256 `0e9b351f80fc2a5db6c8e504eb997e021904409bafb0c826a9cf1e19274d9ae4`. Extension ends `0x6019fa34` (61,236). It adds `genesis_diag_chord_apply`. Verifier PASS, emulator 43/43.

The image is not in git. Private download, folder not shared: [G6B.1 FreePlay0.2g private](https://drive.google.com/drive/folders/1HA81B3kL9I8OQWcZL7Kn8lTLoJgBYnBh). Seven image parts, `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf.part00` through `part06`, plus `README.txt`. Join them in order. `part00` through `part05` are 700,000 bytes. `part06` is 67,913 bytes. The joined file must hash to the SHA-256 above.

| Part | Bytes | SHA-256 |
|---|---:|---|
| part00 | 700,000 | `eae162235ee724f927ba4f2ee7a269655606affafcdffcd0204dfd69942b66b5` |
| part01 | 700,000 | `a746c93f96cf837f7489aa41e9e0157c3a592de7456148bc443e0032df1cad90` |
| part02 | 700,000 | `041f4c30404d811b4ba3499ce7fddc2f55077c9cf4abeb5b35b3ba9f4f4297fb` |
| part03 | 700,000 | `c0d9a68d8da63cb4f45e33573c8ced0ad56d23fac371cc4ac7b3ef769f71b65e` |
| part04 | 700,000 | `693d3f15759e676f48ec3bc49aec2ed7e377d542d7a1fd8a1ca5b33797bc5b8f` |
| part05 | 700,000 | `d89466c18cd14a64d1d4571b48dfea67df5ac9d7670ee1bdabb1763e482d74ca` |
| part06 | 67,913 | `ed263e43f34e48218831a062aa2efd98349d8958026f500c51bea78120883501` |

ZIP fallback, stored, 4,268,163 bytes, SHA-256 `1385c70edbb1ddabf756555e50f8a9ab80ee98a6805b912f5b70059a3e2bb897`: `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.zip.part00` through `part06` in the same folder. `part00` through `part05` are 700,000 bytes. `part06` is 68,163 bytes. The zip contains the ppf above.

| Part | Bytes | SHA-256 |
|---|---:|---|
| part00 | 700,000 | `20be2a3801750c53c2d63fee1f1b333b4346df017cd20f94838527ea7f725214` |
| part01 | 700,000 | `af5a07f0759dbf63f6de5cc05ed906444a04ba8d145bb9c1a5eaa7f1c6812257` |
| part02 | 700,000 | `aa9d7deb4b76ec74c9dc954f03fe4f30d419642723937bc80adccacc0745f9e3` |
| part03 | 700,000 | `84bf97270346dbb9e731e18adff5f80e3609d993dceff291cb49e28b63f940ce` |
| part04 | 700,000 | `d0bef5af03dbc28e7e1707ec718609dc6ce4064b84b98a0768612a4fe922735c` |
| part05 | 700,000 | `20efede54e9b3e742ddddf869754d2a7d95dc3abd7b770f85f9e4332c69bbdd2` |
| part06 | 68,163 | `c4688eeadcc0f917c96476f1ece5ae9d9a8c18c6459bca7c0b264026ee3d7787` |

Drive stored part00 and part06 of the image at 700,000 and 67,913 bytes, and part06 of the zip at 68,163 bytes. The folder is not shared.
