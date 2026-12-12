# P1A-S WP2: minimum diagnostic requirements

Purpose: enough information for a later P2 decision on whether the heap can host an Audio Lab analysis chunk (**GHP_NEED = 1264**), without claiming future allocation success.

## Essential fields (fixed-size numeric record)

| Field | Sync capture? | Immediate present? | After protected exec? | Retain? | Essential? |
|---|---|---|---|---|---|
| `magic` | Yes | No | No | Yes | Yes — integrity |
| `status` (OK / META / LIMIT / UNSTABLE / CYCLE) | Yes | Convenience | Prefer | Yes | Yes |
| `count` free chunks | Yes | Convenience | Prefer | Yes | Yes |
| `total` free bytes | Yes | Convenience | Prefer | Yes | Yes |
| `largest` free chunk | Yes | Convenience | Prefer | Yes | Yes |
| `fits_need` (largest ≥ 1264) | Yes | Convenience | Prefer | Yes | Yes |
| `sbrk_end` / `headroom` | Yes | Convenience | Prefer | Yes | Yes (arena sanity) |

Record size: **36 B** (`genesis_heap_probe`). Prefer raw u32 fields over strings for the safety claim.

## Convenience (not required for capture safety)

| Feature | Notes |
|---|---|
| 32-byte formatted line (`H n… f… L…`) | Human-readable; stack or static line buffer; not a substitute for the numeric record |
| Immediate on-screen text | **Not required** for diagnostic safety closure |
| Toast | **Forbidden** for proven-free claim |
| Pad LED accent | Optional coarse OK/`?`; not full record |
| MIDI/USB/file export | Out of scope |

## Presentation policy

- Capture must succeed **without** presentation.
- Deferred presentation (next Genesis panel render via `text_f`) is a **separate** gate.
- Dirty → `DISP_REFRESH` / FLUSH remains an unresolved presentation hazard (type-7).
