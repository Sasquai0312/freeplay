# RESOURCE_MEASUREMENTS — A2J-H1G3

| Quantity | Baseline | Corrected |
|---|---|---|
| Extension span | 62,856 | 62,856 |
| Cave bytes used | 15,910 | 15,938 |
| Stub size (`cfw_reset_init`) | — | **28** (`0x1c`) |
| Stock hook footprint | — | **4** bytes at `0x600303a0` |
| Feature margin (ext ceiling) | 632 | **632** (ext unchanged) |
| Cave remaining | 474 | 446 |
| Protected reserve | 2,048 | **2,048** |
| Persistent CFW region | 256 | 256 |
| Audio Lab session | 84 | 84 |
| Additional persistent allocs | 0 | 0 |
| `tbb`/`tbh` | 0 | 0 |
| Wrapper stack | 0 (tail; no frame) | 0 |

Measured linked costs (not estimates). Max span 63,488 and full reserve preserved.

## Gate HG3-A18

**PASS**
