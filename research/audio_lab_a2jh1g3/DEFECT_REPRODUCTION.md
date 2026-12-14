# DEFECT_REPRODUCTION — A2J-H1G3

Evidence: `evidence/baseline_defect.json` on unchanged PPF `3840fb65…`.

Execution class: **synthetic emulator retained-memory model** (not physical reset).

## Short-alive (`alive_ms=0x100`)

- First `cfw_ram_check` @ `0x6018f910`, `ms≈1962`.
- Stamp path `0x6018f93e` without zero (`0x6018f932` not hit).
- `pages` remained `0x200489f0` (prior-lifetime pointer retained).
- Distinction: **stale owner retention observed**; this phase does **not** claim a demonstrated invalid-pointer dereference crash.

## Long-alive (`alive_ms=500000`)

- Zero path `0x6018f932` hit; pages cleared then later reallocated (`0x2004bff0`).

## Stock `.bss`

Clears allocator metadata / `fw_millis`; CFW gap RAM retains seed (established).

## Gate HG3-A02

**PASS** (synthetic)
