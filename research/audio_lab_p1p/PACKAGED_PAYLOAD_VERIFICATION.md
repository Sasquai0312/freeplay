# Packaged payload verification

The accepted PPF container does not, by itself, prove the decoded firmware. This check opens the finished file, decodes it, and compares the payload to an independent replay of the frozen patch set.

## Commands

```bash
# packaged file
/tmp/p1p-package/PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf

# replay
stock = PPF("PlayPlus_v1.3.0.ppf")
replay = stock.patched(patches).appended(extension blobs)
# from /tmp/p1p-out-present/PlayPlus_FreePlay_01.patch.json
```

Machine-readable result: `results/payload_identity.json`.

## Result

| Comparison | Result |
|---|---|
| Packaged file SHA-256 vs frozen container | **equal** `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` |
| `PPF(packaged).text` vs replay `text` | **equal** |
| Segment addresses | **equal** (2 segments) |
| Segment bytes | **equal** |
| Agent artifact copy vs working copy | **equal** |
| Extension segment | `0x60190b00` .. `0x6019fafc`, span **61,436** |
| Version bytes in the decoded image | `1.3.0-FreePlay0.2h` |
| Audio Lab markers in the extension | absent |

## Two hashes

| Name | What it covers | SHA-256 |
|---|---|---|
| Container / PPF hash | Whole HEX file, including checksums | `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` |
| Payload hash | Concatenation of decoded segment bytes | `851dded86868448064679a26f60b0536f96786cc226e1af5bcd6242d89177c67` (1,505,888 bytes) |

The payload hash is a content check of the decoded image. It is not a second name for the container hash. Suites in `FINAL_OFFLINE_REGRESSION.md` load this packaged file (or, for the FLUSH audit, the in-memory image after this file was shown to be the same text).
