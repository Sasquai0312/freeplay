# P1A-R: heap snapshot consistency

## Probe hardening (this phase)

| Check | Behaviour |
|---|---|
| Signed size | Refuse `sz & 0x80000000`, `sz < 12`, non-multiple of 4, size past arena |
| Alignment / bounds | Pointer must be 4-byte aligned and inside `[fw_heap_lo, fw_heap_hi)` |
| Ordering | Next chunk must start at or after previous `p+sz` |
| Walk bound | `GHP_WALK_MAX = 1024` → `GHP_ERR_LIMIT` |
| Floyd cycle | Hare/tortoise on free-list next pointers → `GHP_ERR_CYCLE` |
| Double walk | Two consecutive walks must agree on count/total/largest → else `GHP_ERR_UNSTABLE` |
| sbrk end | Must lie in arena; headroom reported only when OK |

Fail-closed: format path prints `heap bad` / `heap unstable` / `heap cycle` / `heap limit` / `heap ?` and never claims `Y`/`N` fit on non-OK status.

## Concurrency residual

Stock `_malloc_r` lock hooks remain empty. Allocator activity from GPT1/USB paths remains PARTIAL/BLOCKED (A2I I2/I3).

Double-walk agreement **supports** a stability assessment for the observation window. It is **not** proof of race freedom. Metadata can still change between or during walks under concurrent allocation.

**Gate:** if packaging were considered, concurrent mutation during traversal would still keep a hardware execution recommendation **BLOCKED** until allocator concurrency is resolved or a stronger native consistency guarantee is evidenced. Offline, the probe is fail-closed on disagreement.

## Never display unverified snapshots as reliable

UI formatting refuses OK-layout when `status != GHP_OK`. Owner-facing copy must state that `Y` (fits 1264) is instantaneous only and does not establish allocator concurrency safety.
