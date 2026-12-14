# Defect reproduction

Unchanged hybrid image. Synthetic retained-`cfw_ram` model (A2H/A2J-H1G). Not physical warm-reset validation. No forced PC to a reset vector.

```bash
# Relink as in BASELINE_PROVENANCE.md, then:
python3 - <<'PY'
# seeds layout 0xcf080100, pages 0x200489f0, short alive 0x100 or long 0xf0000000
# stops after first cfw_ram_check (~1951 ms)
PY
```

Evidence: `evidence/defect_repro.json` (SHA-256 `5518627d…`).

## Long-alive seed (detect)

| Item | Value |
|---|---|
| Seed | `alive_ms=0xf0000000`, `pages=0x200489f0` |
| `fw_millis` clear | PC `0x60030392`, `vp.ms=1` |
| First CFW writes | `layout`, `alive_ms`, and `pages` zeroed at PC `0x6018f932`, `vp.ms=1951` |
| After check | `pages=0x0`, `layout` restamped `0xcf080100`, `alive_ms=1920` |
| Heap head | `0x20042fe0` (allocator lifetime already active) |

## Short-alive seed (early miss)

| Item | Value |
|---|---|
| Seed | `alive_ms=0x100`, `pages=0x200489f0` |
| `fw_millis` clear | PC `0x60030392` |
| First CFW write | `alive_ms` only at PC `0x6018f93e`, value `0x780` |
| Layout zero | **Absent** |
| Pages cleared by check | **No** |
| Later same `vp.ms` | `pages` overwritten at `0x601922bc` with new `0x2004bff0` |
| Heap head | `0x20042fe0` |

The stock allocator is rebuilt (`.bss` clear) while the existing check leaves the prior owner root in place until a later pages allocation overwrites it. That is retained-pointer state, not a demonstrated invalid dereference through the stale object in this process (default Unicorn RAM is zero unless planted). The validity assumption that warm reset always clears CFW owners before use remains false for the early window.
