# P1AS-R Independent Diagnostic Architecture

## Purpose

Temporary research configuration that obtains a physical heap snapshot without linking the Audio Lab engine. Separates diagnostic executable demand from the frozen C2-A Audio Lab baseline (`c2noj_keep`).

## Baseline lineage

| Layer | Provenance |
|---|---|
| Stock | PlayPlus v1.3.0 |
| Genesis | G6D `5fbdddf9…` (seven labs, **no** Audio Lab) |
| Codegen | C1 `irmerge` (P1A independent diagnostic lineage) |
| Capture semantics | P1AS numeric probe (`genesis_heap_probe_run`) |
| Not included | Audio Lab session/engine, C2 `irint`, `-fno-jump-tables` |

## Separation rules

1. Diagnostic image must not contain `genesis_audio`, `LAB_AUDIO`, or Audio Lab UI fields.
2. Frozen C2-A Audio Lab baseline is preserved separately and not modified by this phase.
3. Heap observations on the diagnostic image are **not** exact Audio Lab heap measurements.
4. Subtracting 1264 from a diagnostic free-chunk reading does **not** prove Audio Lab allocation safety.

## Runtime shape

```
Shift+Top (ST_CFG)
  → genesis_heap_probe_run(&g->diag)   // numeric capture into UI-owned fields
  → g->diag_valid = 1
  → g->dirty = 1                       // presentation trigger (FLUSH residual)
cfw_genesis_render
  → put_u stack format of n/f/L/Y or "heap bad"
  → text_f(... line ...)               // established allocation-free draw edge (direct)
Back
  → leave Genesis / restore wmode
```

## Object layout (measured on G6D)

| Field | Offset | Size |
|---|---|---|
| `diag` (`genesis_heap_probe`) | 3208 | 32 |
| `diag_valid` | 3240 | 1 (+3 pad) |
| `sizeof(struct genesis_ui)` | — | **3244** (was 3208) |

P1AS-on-C2-A field layout does **not** transfer unchanged (Audio Lab trailers absent here).

## Size / safety trade on this image

Floyd cycle detection was omitted so the present image keeps the 2048-byte reserve (61436 B, margin +2052). Cyclic free lists still fail closed via `GHP_WALK_MAX` → `GHP_ERR_LIMIT`. Double-walk consistency and signed-size / metadata checks remain.

## Explicit non-goals

- No PPF packaging / flash / device execution authorization
- No A2J / P2
- No verifier weakening / reserve reduction / allocator patching
