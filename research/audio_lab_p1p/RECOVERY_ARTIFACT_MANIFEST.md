# Recovery artifact manifest

P0 owner validation is complete. Accessibility confirmed in P0 does not establish a digest of the file that would be used to roll back. This phase re-hashed only artifacts present on this machine. It does not invent a replacement recovery image.

## A. Authentic stock `PlayPlus_v1.3.0.ppf`

| Field | Value |
|---|---|
| Filename | `PlayPlus_v1.3.0.ppf` |
| Location on this machine | `/agent/repos/freeplay/PlayPlus_v1.3.0.ppf` |
| Size | 4,098,017 bytes |
| SHA-256 | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| Provenance | Re-hashed this phase. Same digest the packer recorded as its stock input. Not committed by this phase (already the repo's stock base; do not treat a research copy as a new publication) |
| Role | Stock Play+ 1.3.0 recovery. Last-resort rollback to factory firmware, after the known-working FreePlay image |

**Status: identified and hashed on this machine.**

## B. Owner known-working `1.3.0-FreePlay0.2g`

| Field | Value |
|---|---|
| Filename | `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf` |
| Card name, if installed | `PlayPlus_FreePlay_01.ppf` |
| Expected size | 4,267,913 bytes |
| Expected SHA-256 | `6b4ce1aedb61f2cd5fe3dc7966bf7a044622ca01ff4d46950bf4cccc207c3af3` |
| Documented source | `d91ce903edf6435f34df5f63b64073c5d399bb36` on `cursor/g6b1-transaction-and-size-hardening` (`research/g6b1/07_candidate_manifest.md`) |
| Version string | `1.3.0-FreePlay0.2g` |
| Role | Preferred rollback. Last hardware-validated FreePlay image (P0). Restore this before considering stock |
| This machine | **File not present. Not re-hashed.** Drive folder `1HA81B3kL9I8OQWcZL7Kn8lTLoJgBYnBh` lists the split parts; this agent cannot read them (`readable: false`) |

**Status: documented, not independently re-identified. Pending preflash recovery gate.**

### Owner verification (required before any later install)

Join `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf.part00` through `part06` in order. `part00`–`part05` are 700,000 bytes. `part06` is 67,913 bytes. The joined file must be 4,267,913 bytes and must hash to `6b4ce1aedb61f2cd5fe3dc7966bf7a044622ca01ff4d46950bf4cccc207c3af3`.

Part digests from the G6B.1 manifest (not re-checked here):

| Part | Bytes | SHA-256 |
|---|---:|---|
| part00 | 700,000 | `eae162235ee724f927ba4f2ee7a269655606affafcdffcd0204dfd69942b66b5` |
| part01 | 700,000 | `a746c93f96cf837f7489aa41e9e0157c3a592de7456148bc443e0032df1cad90` |
| part02 | 700,000 | `041f4c30404d811b4ba3499ce7fddc2f55077c9cf4abeb5b35b3ba9f4f4297fb` |
| part03 | 700,000 | `c0d9a68d8da63cb4f45e33573c8ced0ad56d23fac371cc4ac7b3ef769f71b65e` |
| part04 | 700,000 | `693d3f15759e676f48ec3bc49aec2ed7e377d542d7a1fd8a1ca5b33797bc5b8f` |
| part05 | 700,000 | `d89466c18cd14a64d1d4571b48dfea67df5ac9d7670ee1bdabb1763e482d74ca` |
| part06 | 67,913 | `ed263e43f34e48218831a062aa2efd98349d8958026f500c51bea78120883501` |

If the joined file does not match, stop. Do not substitute another image. Do not install the diagnostic.

P0 confirmed the device was running a build whose version string reads `1.3.0-FreePlay0.2g`. P0 did not hash the card file. The card copy still needs this digest before it can be the rollback artifact.

## C. P1 diagnostic candidate

See `DIAGNOSTIC_ARTIFACT_MANIFEST.md`.

| Field | Value |
|---|---|
| Filename | `PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf` |
| Size | 4,270,809 bytes |
| SHA-256 | `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` |
| Role | Diagnostic candidate only. Not a recovery image. Not a general release |

## Pending gate

Preflash recovery stays **open** until the owner hashes artifact B (and the stock file they would actually use) and both match the rows above. This phase does not close that gate.
