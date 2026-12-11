# Native allocator validation: `fw_operator_new` (A2E-R)

Gate M1 result: **PARTIAL**. The allocator is now characterised statically from the verified stock
image, and one session-sized allocation was validated in authentic emulated firmware. Device heap
capacity remains unmeasured, and an out-of-memory failure is fatal, not recoverable.

## 1. Static evidence (stock image, `tools/stock_allocator_static.py` → `results/stock_allocator_static.txt`)

| Element | Address | Finding |
|---|---|---|
| `fw_operator_new` (`symbols.ld`) | `0x600aab65` | `b.w 0x600ad664` thunk |
| `operator new` | `0x600ad664` | Calls `_malloc_r(reent = 0, n)` at `0x60150bf4`. On NULL, if byte `*0x20004c94 != 0` it calls the LED setter `0x600ac580` for all 160 pads, flushes with `0x600ac544`, then **loops forever** (`b .` at `0x600ad6a0`). Otherwise it returns NULL. |
| `malloc` | `0x60150bf4` | newlib-nano. A request uses `((n + 3) & ~3) + 8` bytes, with a 12-byte minimum. It searches the free list first (`__malloc_free_list` `0x20039b54`), then calls `sbrk`. Payload is 8-byte aligned. |
| `_sbrk` | `0x601713e0` | Static `heap_end` at `0x2003b198`. Starts at `0x2003b264` (end of .bss) and refuses an end of `0x2005ca64` or higher. |
| Heap arena | — | `[0x2003b264, 0x2005ca64)` = **137216 B** (DTCM) |
| Main stack | — | `[0x2005ca64, 0x20060000)` = **13724 B** |
| Quirk | — | Because `operator new` passes `reent = 0`, an allocation failure writes `errno` (12) to address 0. This is only reached on failure, which never happened in A2E. |
| Deallocator | `0x600aab6c` → `0x601509ec` | Probably `operator delete`. It is **not** in `symbols.ld` and is unverified, so A2E never calls it. The design is allocate-once-per-boot. |

Consequences:

- **The callers' NULL checks do not make out-of-memory safe after boot.** In every emulated state
  after boot, the OOM flag byte was `1`, so an allocation failure lights every pad and halts. The
  NULL path exists only while the flag is 0, apparently early boot. Audio Lab must therefore never
  allocate opportunistically or progressively. One small, fixed allocation is the only acceptable
  pattern, and it was the only pattern exercised.
- `pg_valid()`'s address ranges are pointer-sanity checks, not capacity.

## 2. Emulated evidence (authentic firmware, `results/a2e_vdev_results.json`, `results/a2e_vdev_console.txt`)

Context: the G6D image booted for 23000 emulated ms, the six fixtures imported through the stock UI,
then the Genesis lab opened.

| Measurement | Value |
|---|---|
| Heap after boot | `sbrk` at `0x2005ca4c` (24 B headroom). Free list 20 chunks / 60588 B, largest **54108 B** |
| Stock import of six WAVs | 369 `fw_operator_new` calls. Free list 60588 → 60232 B. |
| Genesis open | 17 allocations including the **3208 B** UI object at `0x2004d6d8`. Free list → 57016 B. |
| **A2E allocation** | Exactly **one** `fw_operator_new(1992)`, called from the harness (LR `0x60800059`) |
| Returned pointer | `0x2004f6f8`: non-null, **8-byte aligned**, inside the arena, no overlap with Genesis |
| Accounting | Free list 57016 → 55016 B (exactly one 2000 B chunk). Largest block 54108 → 52108 B. `sbrk` unchanged. |
| Repeated use | 18 binds on the same block (16 complete analyses, one STALE run, one CANCEL run). Harness allocations over the whole experiment: **1**. |
| OOM flag | `1` in every snapshot |
| Destructive tests | None. No exhaustion, no probing for larger sizes, no free. |

## 3. Why PARTIAL, not PASS

- Free-list size is an emulated boot history. USB never enumerates in the emulator, and
  other unmodelled peripherals may allocate differently on hardware. The 52 KB largest block is
  emulator evidence, not a device figure.
- Because OOM is fatal after boot, a device-side margin must be shown before production use. The
  only non-destructive way is to read the free list on hardware, which is outside A2E's scope.
- PASS scope that does hold: in authentic emulated firmware, one fixed 1992 B allocation beside a
  live Genesis object succeeds, is aligned, consumes exactly one chunk, and stays constant across
  reuse.
