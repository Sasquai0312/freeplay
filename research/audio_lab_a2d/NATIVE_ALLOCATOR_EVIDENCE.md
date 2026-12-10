# Native allocator evidence (`fw_operator_new`)

## Symbol

`fw_operator_new = 0x600aab65` (`symbols.ld`) — Thumb thunk to `0x600ad664` (G5C.3 disassembly). Calling convention: `void *fw_operator_new(u32 size)` in r0 → pointer or null.

## Behavior (evidenced)

| Topic | Finding | Confidence |
|---|---|---|
| Implementation | Stock firmware; CFW only declares `extern` | High |
| Alignment | Successful UI objects used; exact align UNKNOWN | Medium |
| Failure | Null checked by callers (`state()` returns 0) | High |
| Free/delete | No general free; widget `fw_w9_delete` only | High |
| Lifetime | Allocate once; reuse until reboot | High (Genesis/pages pattern) |
| Heap bounds | Pointer accept windows ≠ free capacity | High |
| Free capacity | **UNKNOWN** (no firmware symbol) | — |
| Bookkeeping | Inside stock; not mapped in CFW | — |

## Address acceptance vs capacity

`pg_valid` / sliceview accept `0x20000000–0x20080000`, `0x20200000–0x20300000`, `0x80000000–0x82000000`. These validate pointers — **not** allocatable size.

## Virtual device

G5C.3 emulator observed one `fw_operator_new(3124)` at `0x2004d670` and reuse across 100 cycles. That is **one successful allocation**, not a free-heap meter. A2D did **not** re-run vdev heap probes (no stock PPF for clean boot of current images).

## Mock vs native

Host `malloc` / test harness success is **not** native capacity evidence.
