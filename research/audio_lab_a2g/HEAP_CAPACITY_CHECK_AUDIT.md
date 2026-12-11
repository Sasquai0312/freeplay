# A2G §9: heap capacity-check audit

**Result.** The A2F check (`genesis_heap_fits`) had a defect. A2F claimed that a pass guarantees
`_malloc_r` succeeds, and that claim is false for one class of corrupt metadata. In that case the A2F
build reaches `operator new`'s fatal branch.

The A2G check refuses that case and every other malformed list tested. A pass is now consistent with
`_malloc_r` for every well-formed list (3 000 differential cases, 0 mismatches).

All evidence comes from Unicorn running the **stock allocator machine code** at its own addresses, with
synthetic free lists written into an isolated instance. It is neither the virtual device nor hardware.
Test: `tests/a2g_heap_check_unicorn.py`. Results: `results/heap_check/` (26/26).

## 1. Allocator semantics that the check must match (static, `_malloc_r` `0x60150bf4`)

- **Request size:** `((n + 3) & ~3) + 8`. For the 1 256 B session that is 1 264 B.
- **First-fit loop:** `ldr r2,[r4]; subs r2,r2,r5; bmi skip` (`0x60150c76`–`0x60150c78`). The test is
  `size − request ≥ 0` as a **signed** result. A chunk with `size ≥ 2^31 + request` therefore gives a
  negative difference and is **skipped**, even though `size ≥ request` unsigned.
- **When nothing fits:** `sbrk_aligned`; if that fails, `errno = 12` and NULL.

## 2. The A2F defect

A2F compared `c[0] >= req` **unsigned**. For a chunk header corrupted to `0xF0000000`:

| Step | A2F |
|---|---|
| `genesis_heap_fits(1256)` | 1 (`0xF0000000 ≥ 1264`) |
| `_malloc_r` | skips the chunk (signed difference negative). No other chunk fits, sbrk fails, so NULL |
| `operator new` | OOM flag set, so the **fatal branch** at `0x600ad67e` |

Reproduced: `PASS A2F defect reproduced ... {'fatal_branch': True}`.

A size such as `0x80000010` (≥ 2^31, but with a positive signed difference) is *served* by `_malloc_r`.
`_malloc_r` would then split a chunk that runs past the arena, so a check that accepts it is also
unsound. A2G refuses both cases.

This only happens with corrupted heap metadata. A heap that `_free_r` maintains never has a chunk
larger than the arena (137 216 B). The point is that the A2F claim that "the check implies success"
did not hold, and the fatal outcome was reachable.

## 3. The A2G check

`src/genesis_integration/genesis_audio.c`:

```c
while (c) {
    p = (const char *)c;
    if (guard++ >= 1024u || p < end || p >= fw_heap_hi || ((u32)p & 3u))
        return 0;                                   /* order, bounds, alignment, termination */
    sz = c[0];
    if (sz < 12u || (sz & 3u) || sz > (u32)(fw_heap_hi - p))
        return 0;                                   /* size sanity: newlib minimum, alignment, inside arena */
    if (sz >= req)
        return 1;
    end = p + sz;                                   /* next chunk must start after this one ends */
    c = (const u32 *)c[1];
}
return 0;
```

**Fail-closed properties.**
- Every malformed shape refuses, and the allocator is not entered.
- Sizes are bounded by `fw_heap_hi − p < 2^31`, so the unsigned test `sz ≥ req` and `_malloc_r`'s
  signed test agree.
- Address order and non-overlap are what `_free_r` maintains. Anything else means corruption, and
  the check refuses.
- `sbrk` room is deliberately ignored, so the check can only be stricter than the allocator.

## 4. Results (`results/heap_check/a2g_heap_check.txt`)

| Test | A2F | A2G |
|---|---|---|
| Differential, 3 000 random well-formed lists (including sbrk-only successes) | — | Check = "a chunk ≥ 1264 exists" in every case; `_malloc_r` then returns a pointer inside the first such chunk. Fits 2 573, refused 427 (100 of them would have been served from sbrk). **0 mismatches** |
| Size ≥ 2^31 + request | accepts, then **fatal** | refuses, allocator not entered |
| Size ≥ 2^31, positive difference | accepts, then a chunk past the arena is split | refuses |
| Size not a multiple of 4 | accepts | refuses |
| Size < 12 | accepts | refuses |
| Chunk runs past the arena end | accepts | refuses |
| Pointer below the arena / at or after the end / misaligned | refuses | refuses |
| Descending order | accepts | refuses |
| Overlapping chunks | accepts | refuses |
| Cycle back to the head | refuses (1024-node guard) | refuses (order check, then the guard) |
| Next pointer outside RAM | refuses | refuses |
| `genesis_audio_get`: fitting heap | — | one `_malloc_r` call, then the same object reused. 8-byte aligned (`0x2003bb68`), magic set, body zeroed |
| `genesis_audio_get`: 4 B short | — | NULL; allocator never entered; heap bytes unchanged |

The A2F columns are recorded as INFO and do not count towards the pass total.

## 5. Session-level regression (`results/ga_session_arm.txt`)

The A2F session suite was re-run against the A2G source: **29/29**. It covers the pre-check cases:
- empty list, exact fit, 4 B short, second chunk fits;
- out-of-arena, misaligned and cyclic lists;
- one `fw_malloc_r(_impure_ptr, 1256)` call with the `_impure_ptr` reent, and the object reused;
- analyses equal to the engine reference, input bounds, cancel, invalidation and the chunk sweep.

`sizeof(struct genesis_audio)` is still 1 256 B, and the step stack is 232 B.

## 6. Residual

The check reads the list without a lock. An interrupt that modified the heap during the walk could
produce an inconsistent snapshot. The injected-corruption test (`ALLOCATION_RACE_TEST_RESULTS.md`)
shows the result is then a refusal or a valid allocation, never a fatal branch or a fault. This holds
because the call that follows is `_malloc_r`, which fails with NULL; it is no longer `operator new`.
