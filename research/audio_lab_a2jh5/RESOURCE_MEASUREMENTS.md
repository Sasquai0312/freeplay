# A2J-H5 resource measurements (frozen H4 image)

| Resource | Required | Measured | Result |
|---|---:|---:|---|
| Extension span | 62,856 B | 62,856 B | PASS |
| Maximum permitted span | 63,488 B | 63,488 B | PASS |
| Extension feature margin | 632 B | 632 B | PASS |
| Executable cave usage | 15,930 B | 15,930 B (`0x6018ca40..0x6019087a`) | PASS |
| Remaining cave capacity | 454 B | 454 B | PASS |
| Protected reserve | 2,048 B | 2,048 B | PASS |
| Persistent CFW region | 256 B | 256 B (`0x20002700..0x20002800`) | PASS |
| Audio Lab session | 84 B | 84 B | PASS |
| Audio Lab allocation chunk | 92 B | 92 B | PASS |
| Startup wrapper | 28 B | present (`cfw_reset_init`) | PASS |
| Native file wrapper | 112 B | unchanged | PASS |
| Native FIL payload | 592 B | unchanged | PASS |
| Native FIL allocation chunk | 600 B | unchanged | PASS |
| GAR1 record | 80 B | 80 B fixtures | PASS |
| `tbb` / `tbh` | 0 / 0 | 0 / 0 | PASS |
| Unexpected stock differences | 0 | 0 | PASS |

Source: `/tmp/a2jh5-frozen/PlayPlus_FreePlay_01.md` and H4 build provenance. No firmware rebuild in H5.
