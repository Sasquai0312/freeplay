# P1A-S memory ownership and bounds

## Capture record

| Item | Value |
|---|---|
| Storage | Trailing fields on heap-allocated `struct genesis_ui` |
| Layout | `diag` @ 3216 (32 B), `diag_valid` @ 3248, pad → sizeof **3252** |
| Early offsets | Unchanged (`len` 8 … `csource` 3204) |
| Init | Entire UI object zero-filled on `fw_operator_new` |
| Lifetime | Genesis UI object lifetime; overwritten on next Shift+Top capture |
| Extension `.bss` | **None** |

## Walk bounds

| Bound | Value |
|---|---|
| Max chunks | `GHP_WALK_MAX` 1024 → `GHP_ERR_LIMIT` |
| Chunk size | ≥12, 4-aligned, not high-bit, within heap |
| Pointers | Inside `[fw_heap_lo, fw_heap_hi)`, 4-aligned |
| Cycles | Floyd → `GHP_ERR_CYCLE` |
| Stability | Two walks must agree → else `GHP_ERR_UNSTABLE` |
| sbrk | Must lie in heap range via `fw_sbrk_end` symbol |

## Stack

Probe uses locals only (walk pointers, counters). No VLAs. No recursive calls.

## Heap impact of adoption

UI object request grows 3216→3252 (+36 B). Audio Lab analysis chunk size (`GHP_NEED` 1264) unchanged.
