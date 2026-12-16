# PlayPlus_FreePlay_01.ppf: byte-level diff summary

| | |
|---|---|
| Device | Polyend Play+ |
| Input | `PlayPlus_v1.3.0.ppf` SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| Output | `PlayPlus_FreePlay_01.ppf` SHA-256 `6042e06212d80a15fea20c40223542da7511d856307c3ed6e85b68cfb99c5524` |
| File size | 4098017 -> 4274840 bytes |
| Changed | 14815 data bytes in 1018 existing HEX records (data and checksum only) |
| Inserted | 3929 new data records at `0x60190b00..0x601a0088`, file lines 93000..96929; all other lines identical |
| Bytes outside cave+hooks | 0 |

## Image rt1062

- Code cave `0x6018ca40..0x6019087a` (15930 bytes of 16384 available); stock content was all `0x00`
- Link: 2576 relocations, skipped (CFW_SKIP_LLD; link.py 15930 bytes)
- Scratch RAM `0x20002700..0x20002800` (unreferenced DTCM gap)
