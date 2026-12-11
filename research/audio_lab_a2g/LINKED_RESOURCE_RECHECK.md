# A2G §16: executable and runtime resource recheck

**Result: FITS.** After the allocation-safety changes, the complete candidate F6g (all eight labs, all
G6D features, cancellation, invalidation, error handling, preview and confirmation) links with the
production linker into **63 256 B**. That leaves **232 B** above the full 2 048 B reserve, and
`verify.py` passes (43/43). The safety changes cost 28 B of the 260 B budget. Nothing was removed or
weakened to make it fit, and C2 was not used.

## Executable (C1, production `link.py`, `verify.py`)

| Quantity | A2F baseline F6a | A2G candidate F6g | Change |
|---|---|---|---|
| Linked extension | 63 228 B | 63 256 B | **+28 B** |
| Window | 65 536 B | 65 536 B | — |
| Reserve | 2 048 B | 2 048 B | unchanged |
| Remaining feature budget | 260 B | **232 B** | −28 B |
| Code cave | 15 910 B | 15 910 B | 0 |
| `verify.py` | PASS, 43/43 | PASS, 43/43 | — |
| Reproduced bit-for-bit from a second worktree | yes (F6b) | yes (F6h) | — |

The symbol-level diff (`results/mapdiff_F6a_F6g.txt`) shows only two changes:
`genesis_heap_fits` 84 → 104 B (order, size and arena checks) and `genesis_audio_get` 76 → 84 B
(`_malloc_r` with the reent argument instead of `operator new`).

## Runtime

| Quantity | A2F | A2G | Evidence |
|---|---|---|---|
| Session object | 1 256 B | 1 256 B | ARM tests, `sizeof` |
| Heap chunk | 1 264 B, once per power cycle, never freed | same | heap check, R2 |
| CFW RAM (256 B region) | 0 B | 0 B | link map |
| New persistent allocations | — | none | link map: one `fw_malloc_r` call site, which replaces A2F's `fw_operator_new` site |
| Step stack (driver, session and engine) | 232 B | 232 B | session ARM test |
| Allocation call depth | `operator new` frame (5 registers + 12 B), then `_malloc_r` | `_malloc_r` directly; one frame less | static |
| Instructions per 1 024 frames (4 × 256), emulator | 46 588 | 46 588 | session ARM test (emulator counts, not device time) |

## Symbols added to `symbols.ld`

All are documented newlib addresses taken from literal pools. No unverified native function is
called.

| Symbol | Address | Use |
|---|---|---|
| `fw_malloc_free_list` | `0x20039b54` | read-only list walk (A2F) |
| `fw_heap_lo`, `fw_heap_hi` | `0x2003b264`, `0x2005ca64` | arena bounds (A2F) |
| `fw_malloc_r` | `0x60150bf5` | the single allocation (A2G) |
| `fw_impure_ptr` | `0x200015e8` | reent argument (A2G), read-only |
