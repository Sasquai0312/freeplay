# A2J-H3 cache-maintenance audit

## Static paths (A2J-F0A; addresses present on H2A image)

| Function | Address | Behavior |
|---|---|---|
| Cache invalidate | `0x600b74c8` | If length ≠ 0: round, walk `DCIMVAC` via `0xE000ED5C`, 32 B steps; `dsb sy` before walk |
| Cache clean | `0x600b74f4` | Same structure; runs **before** transfer when selected |
| Selection | host byte `+0x84 == 1` | Clean before start; invalidate after successful wait |

## Ordering (static)

1. Optional clean of destination range.
2. Transfer start + completion wait.
3. Optional invalidate of destination range.
4. Bounce `memcpy` if bounce path.

## Relevance to GAR1

| Buffer | Cache concern |
|---|---|
| `FIL+0x50` / FS window (observed `disk_read` dest) | Invalidate range is sector-sized / transfer-sized, not 80 B; adjacent bytes in the same 32 B lines inside that buffer are within the FatFs-owned window |
| Stack `rec[80]` | Receives **CPU copy** after FatFs read returns; not the controller destination in H3-01 |
| Stack `extra` (1 B, unaligned) | Same — logical only |

## Adjacent dirty data

If invalidate operated on an unaligned short application buffer used as a **direct** DMA destination, adjacent dirty cache lines could be discarded. For the current GAR1 path, observed physical (hook) destinations are aligned sector windows inside FIL/FS memory, not the short stack buffers. Bounce path further isolates controller writes into the card bounce buffer.

## Restrictions honored

No cache maintenance was added. No native cache configuration was changed. Physical effectiveness of `+0x84` paths was not measured under the emulator hook.
