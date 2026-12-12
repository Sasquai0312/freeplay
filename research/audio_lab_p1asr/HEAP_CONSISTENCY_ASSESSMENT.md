# P1AS-R Heap Consistency Assessment

## Mechanism

`genesis_heap_probe_run`:

1. Walk free list once (bounded, metadata-checked).
2. Walk again; require identical count/total/largest else `GHP_ERR_UNSTABLE`.
3. Validate `fw_sbrk_end` in `[fw_heap_lo, fw_heap_hi]`.
4. Publish count, total, largest, headroom, fits_need, status.

## Fail-closed conditions

| Condition | Status |
|---|---|
| Pointer OOB / misaligned | `GHP_ERR_META` |
| Size &lt;12, misaligned, MSB set, span OOB | `GHP_ERR_META` |
| Walk exceeds `GHP_WALK_MAX` | `GHP_ERR_LIMIT` (also covers cyclic lists after Floyd removal) |
| Two walks disagree | `GHP_ERR_UNSTABLE` |
| Bad sbrk_end | `GHP_ERR_META` |

## Successful observation vs safety guarantee

A successful OK snapshot means: at the moments of the two walks, the free-list metadata was self-consistent under the probe’s checks.

It does **not** mean:

- allocator is IRQ-safe for a subsequent 1264-byte Audio Lab allocation,
- no concurrent mutator will invalidate the list before use,
- diagnostic-image free space equals C2-A Audio Lab free space.

## Instrumentation

Activation harness hooks `_malloc_r` and records LR + size + phase. Capture phase: zero extension-LR mallocs observed.
