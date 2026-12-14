# Allocator ownership

Addresses are from stock PlayPlus 1.3.0 and were re-read this phase. The extension does not replace them.

| Interface | Address | Role |
|---|---|---|
| `fw_malloc_r` / `_malloc_r` | `0x60150bf4` | Payload in r1. Request is `max(12, ((n+3)&~3)+8)`. First-fit on the free list, then `sbrk` |
| `operator new` | `0x600ad664` | Thunk `0x600aab64`. Calls `_malloc_r(NULL, n)`. After boot, a null result does not return; it reaches `0x600ad6a0` |
| Sized delete | `0x601546d8` | Branches to `0x600aab6c`, then `0x601509ec`, then `_free_r` at `0x60150ab4` |
| `_sbrk` | `0x601713e0` | Cursor word `0x2003b198`. Limit `0x2005ca64` |
| `__malloc_lock` | `0x60153118` | Loads a pointer and branches to `0x601509e4`, which is `bx lr` |
| `__malloc_unlock` | `0x60153124` | Branches to `0x601509e8`, which is `bx lr` |
| `genesis_heap_fits` | `0x6019a74c` | Leaf. Reads the free list. Does not call the lock and has no `cpsid` |

Shared metadata, all written without a functional lock:

| Word | Address | Owner |
|---|---|---|
| Free-list head | `0x20039b54` | `_malloc_r` and `_free_r` |
| Initial sbrk base | `0x20039b58` | malloc's sbrk helper. Not the live cursor |
| Live sbrk cursor | `0x2003b198` | `_sbrk` |
| Arena | `[0x2003b264, 0x2005ca64)` | `fw_heap_lo` / `fw_heap_hi` |
| Reentrancy | one global `_impure_ptr` | errno and the lock argument. The free list is not per-reent |
| OOM flag | `0x20004c94` | Set at boot. Not a lock |

`_malloc_r` calls the lock at `0x60150c1e` and the unlock on the return paths. `_free_r` calls the same lock at `0x60150aca` and unlocks at `0x60150ae0`. Both hooks return immediately. No `cpsid`, `cpsie`, or `msr` of PRIMASK appears in `_malloc_r`.

Allocation splits a chunk when the remainder is greater than 11 and unlinks it otherwise. `_free_r` links the block at the head or coalesces when the following block is adjacent (`cmp` / `eq` at `0x60150aee`). Those stores are several instructions wide.

`genesis_heap_fits` walks the same list and returns before any of those stores. It is not inside the allocator. Callers do not take another lock around it. The stock firmware has about twelve hundred other thread-mode allocation sites that use this same unlocked allocator. Audio Lab adds the 84-byte session and the 592-byte FIL on top of that convention. It does not add a context of its own.
