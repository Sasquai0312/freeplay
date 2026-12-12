# P1A-R: toast / redraw call-graph audit

## Path under test

```
Shift+Top (ST_CFG) → heap_probe_toast → genesis_heap_probe_run
  → genesis_heap_probe_format (stack ≤32) → say() → fw_toast_show (0x600d99c0)
```

## Direct-call closure (A2H)

`research/audio_lab_a2h/results/static/toast_call_closure.txt`: allocator over direct edges from `fw_toast_show`: **none**.

## P1A-R pin of the 12 virtual sites (S)

Tool: `tools/toast_redraw_resolve.py` → `results/static/toast_redraw_resolve.txt`.

Display-manager vtable `0x60076b88`. All twelve sites resolve to concrete methods:

| Site | Role | Target |
|---|---|---|
| `0x600d991c` / `992a` | SET_POS / SET_SIZE | `0x600aadec` / `0x600aae08` |
| `0x600d9938` | SET_TEXT | `0x600aaeac` |
| `0x600d9948` | SET_POS (text) | `0x600aadec` |
| `0x600d9952` / `995c` | SHOW | `0x600aae48` |
| `0x600d9966` | HIDE | `0x600aae60` |
| `0x600d9970` / `997a` | REFRESH | `0x600ab134` |
| `0x600d9982` | MARK_COMPOSE | `0x600aaf44` |
| `0x600d998a` | FLUSH | `0x600ab350` |
| `0x600d9992` | clock get-time | counter read |

Toast-owned widget types 0 and 6: direct-edge allocator closure empty for begin/render leaves examined.

## Material residual

**FLUSH** drains the **global** dirty queue. A dirty **type-7** widget’s begin (`0x600b43c8`) reaches `_malloc_r` / `operator new` over direct edges (witness via `sniprintf`). Therefore the toast show path is **not** proven allocation-free in the presence of unrelated dirty UI.

Emulator observation of toast/EVE: **NOT_TESTED** (EVE path stubbed offline).

## Verdict

| Claim | Result |
|---|---|
| Probe + format allocation-free | **PASS** |
| Toast virtual first-level targets identified | **PASS (S)** |
| Transitive zero-allocation for activation→display | **FAIL / rejected** (FLUSH → type-7 alloc) |
| Toast for this diagnostic | **Rejected** for a proven allocation-free claim |
