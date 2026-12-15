# A2J-H5 production verifier results

## Static / image verification

| Check | Result | Evidence |
|---|---|---|
| Frozen PPF SHA-256 | **PASS** | `6042e06212d80a15fea20c40223542da7511d856307c3ed6e85b68cfb99c5524` |
| Bytes outside cave+hooks | **PASS** | 0 (`PlayPlus_FreePlay_01.md`) |
| Cave fill / size | **PASS** | 15,930 / 16,384 |
| Startup BL / `cfw_reset_init` | **PASS** | present in `link.map` |

Commands:

```bash
sha256sum /tmp/a2jh5-frozen/PlayPlus_FreePlay_01.ppf
# H4 build already ran: python3 cfw/tools/verify.py ... (outside=0)
```

## Emulator suite (separate from static verify)

| Check | Result | Evidence |
|---|---|---|
| `emu_slice` | **PASS** 43/43 | `/tmp/a2jh5-emu_slice.log` |

```bash
python3 cfw/tests/emu_slice.py /tmp/a2jh5-frozen/PlayPlus_FreePlay_01.ppf \
  cfw/targets/playplus-1.3.0/target.json rt1062
```

Emulator pass count is **not** the entirety of production verification; static outside-cave and resource gates are reported above.
