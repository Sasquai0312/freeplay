# A2F S5: allocation safety

**Result: PARTIAL.** A read-only free-list pre-check placed immediately before the single
`fw_operator_new` call removes the fatal out-of-memory path. It does this as long as the heap is
changed only by main-loop code, and that condition is supported but not proven:

- **Established.** The allocator's fatal behaviour and its exact success condition (from disassembly).
  That the pre-check implies success. That nothing in the main loop runs between check and allocation.
  That every allocator call observed in the emulator is in thread mode. That no exception handler
  reaches the allocator through direct calls or through the 29 indirect transfers resolved against
  booted state.
- **Not established.** 40 indirect calls in 18 interrupt handlers could not be resolved statically.
  The emulator models only SysTick, so other interrupt sources never ran.

The physical-device allocation gate therefore stays **BLOCKED** (§10).

The fatal allocator behaviour was not disabled or modified. No allocator internals were changed, no
deallocation is used, and no heap-exhaustion test was run.

## 1. Allocator facts (stock 1.3.0, static; `results/alloc_safety_static.txt`)

| Item | Finding |
|---|---|
| Entry | `fw_operator_new` thunk `0x600aab64` → `operator new` `0x600ad664` → newlib-nano `_malloc_r` `0x60150bf4` |
| Fatal branch | `operator new` reads the OOM flag byte `0x20004c94` (`0x600ad676`). If the flag is set and `_malloc_r` returns NULL, the firmware takes its fatal path. |
| Flag writer | Only one store in the image: `mov.w r2,#1; strb r2,[r3]` at `0x600ad7f6..0x600ad7fc`, in initialization. Nothing clears it. After boot every allocation failure is fatal (emulator: `oom_flag = 1` after boot, `results/r1_a2e_harness_s1/`). |
| Request size | `((n + 3) & ~3) + 8`, minimum 12. Confirmed by heap accounting (A2E: 1992 → 2000; A2F: 1256 → 1264). |
| Search | First fit over `__malloc_free_list` (`0x20039b54`; nodes `{size, next}`). The first chunk with `size ≥ request` is taken: split if the remainder is > 11, unlinked otherwise (loop `0x60150c76..0x60150cbe`). Only if none fits does it fall back to `sbrk`, bounded by `0x2005ca64`. |
| Arena | `0x2003b264..0x2005ca64` (137 216 B). After boot, `sbrk` headroom is 24 B, so allocations are served from the free list (largest free chunk 54 108 B after stock import). |
| Locking | `__malloc_lock` / `__malloc_unlock` are `bx lr`. The allocator isn't interrupt-safe, and the stock firmware already assumes main-context allocation: 1070 + 100 + 11 + 14 direct call sites. |

## 2. Strategy: check, then allocate immediately (`genesis_heap_fits` + `genesis_audio_get`)

```c
int genesis_heap_fits(u32 n)            /* read-only */
{
    u32 req = ((n + 3u) & ~3u) + 8u, guard = 0;
    const u32 *c = fw_malloc_free_list;
    while (c && guard++ < 1024u) {
        if ((const char *)c < fw_heap_lo || (const char *)c >= fw_heap_hi || ((u32)c & 3u))
            return 0;                   /* corrupt or unexpected list: refuse */
        if (c[0] >= req)
            return 1;                   /* first-fit will take this or an earlier chunk */
        c = (const u32 *)c[1];
    }
    return 0;                           /* no chunk fits: refuse; sbrk is deliberately not counted */
}
```

1. **Why a pass guarantees success.** `_malloc_r` scans the same list in the same order and takes the
   first chunk whose size is ≥ the same request. If `genesis_heap_fits` found one, `_malloc_r` returns
   either that chunk or an earlier one; it can't return NULL. Ignoring `sbrk` only makes the check
   stricter.
2. **Largest block versus total free.** The check looks for one chunk large enough, not for enough
   free bytes in total. A fragmented heap with plenty of total free space but no single 1264 B chunk
   is refused with "No memory", which is not fatal.
3. **Check-to-allocate window.** In `genesis_audio_get` the two calls are adjacent statements in one
   main-loop call, with no main-loop code between them. The window is open only to exceptions.
4. **Once only.** The session object is allocated at most once per boot, on the first Click in the
   Audio lab, and reused afterwards. It is never freed, so no deallocation is involved.
5. **Corruption and termination guards.** The walk refuses on out-of-arena or misaligned pointers and
   stops after 1024 nodes. Unicorn ARM tests cover the empty list, an exact fit, 4 B short, first chunk
   too small but second fits, out-of-arena, misaligned, and a cyclic list
   (`results/ga_session_arm.txt`, 9/9).

## 3. Concurrency: can an exception allocate or free inside the window?

| Evidence | Scope | Result |
|---|---|---|
| Stock design | The allocator locks are no-ops while stock code has 1195 direct allocator call sites, so stock firmware already corrupts its heap if any handler allocates | Supports "no allocation from interrupt context"; inference, not proof |
| Vector table (`VTOR = 0x60030000`, read from the booted emulator) | 161 installed handlers | None points directly at an allocator entry |
| Direct and resolved call graph from every handler (`tools/isr_alloc_reach.py`, `results/isr_alloc_reach.json`) | 3121 instructions walked; 29 indirect transfers resolved (16 literal veneers; 13 callbacks read from booted RAM) | No allocator entry reached |
| Unresolved transfers | 40 sites in 18 handlers: `blx rN` through object or callback pointers, 2 `bx ip`, 2 non-code words | Not analyzed: a lower bound only |
| Emulator audit (R2) | 397 `fw_operator_new` and 504 `_malloc_r` calls over the whole run: stock import, Genesis, 12 analyses started (8 completed) | All at IPSR 0 (thread mode). Only SysTick is modelled |

Until those 40 sites are resolved (§5), the race between check and allocation is closed in the
emulator and under the stock firmware's own assumption, not proven.

## 4. Pointer storage: `struct pg` versus `struct genesis_ui`

| Option | Object growth | Accessor | Lifetime | CFW RAM |
|---|---|---|---|---|
| `void *audio_lab` in `struct pg` (A2E design) | +4 B on a heap object | `cfw_pages_audio_lab()`, 24 B (measured from `cfw_pages_genesis` in A2E) | Lives as long as `cfw_ram.pages` | 0 B |
| **`void *audio` in `struct genesis_ui` (chosen)** | +4 B (3208 → 3212 B; chunk 3216 → 3220 B) | none; `genesis_audio_get(&g->audio)` | Lives as long as the Genesis UI object, which is allocated once and kept, so the session is reachable from the only code that uses it | 0 B |

The `struct genesis_ui` option is 24 B smaller and needs no new accessor. The 256 B CFW RAM is
untouched, and no undocumented memory is used: the three new `symbols.ld` entries are read-only
addresses of documented newlib-nano state, taken from literal pools.

## 5. What would close the gate

Resolve the 40 remaining indirect transfers. Each one loads a callback from an object, so the targets
are the callbacks the firmware registers. Possible routes:

- Static: trace the registration sites (stores into those objects' callback fields) and walk every
  registered target with `isr_alloc_reach.py`.
- Dynamic: a device or emulator run that models DMA, USB, MIDI and audio interrupts and audits IPSR at
  every allocator call.

If either shows an allocation reachable from an exception handler, the pre-check alone isn't
sufficient. The allocation would then have to move to a point where that interrupt is masked,
following the stock firmware's own `fw_audio_irq_off`/`on` pattern, which the Slice feature already
uses.
