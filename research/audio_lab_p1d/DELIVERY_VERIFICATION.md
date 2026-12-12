# Delivery verification

## Source, before any split

| Check | Result |
|---|---|
| Path | `/opt/cursor/artifacts/PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf` |
| Exists | yes |
| Size | 4,270,809 |
| SHA-256 | `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` |
| P1P commit | `ec72f0aa58929f921ca4e6a7de415efb31165475` on `cursor/audio-lab-p1p-diagnostic-package-3a35` |

The file matched. It was not rebuilt.

## Retrieved copies

Each Drive object was downloaded after upload. Part hashes, order, and the join were checked in `/tmp/p1d-reassembly`, away from the source file.

| Check | Result |
|---|---|
| Part count | 7 |
| Part order | `part001` through `part007` |
| Each part size and SHA-256 | match `PART_MANIFEST.md` |
| Joined size | 4,270,809 |
| Joined SHA-256 | `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` |
| Byte-for-byte vs the original artifact | equal |
| Decoded payload SHA-256 | `851dded86868448064679a26f60b0536f96786cc226e1af5bcd6242d89177c67` (1,505,888 bytes) |

Drive stored sizes: 700,000 bytes for parts 1–6 and 70,809 bytes for part 7. MIME type `application/octet-stream`. Upload time 4:01 PM Phoenix (MST, UTC−7) on 12 December 2026.

Machine-readable copy: `results/roundtrip.json`.
