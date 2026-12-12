# P1A §16: transitive call-graph audit

## Probe core (`genesis_heap_probe_run`)

| Call / access | Alloc? | Notes |
|---|---|---|
| Read `fw_malloc_free_list` | No | |
| Read chunk size/next | No | |
| Read `0x2003b198` | No | |
| Writes | None | Locals + `out` fields only |

## Format (`genesis_heap_probe_format`)

Stack buffer only; digit conversion without libc allocators.

## UI entry (`heap_probe_toast` → `say` → `fw_toast_show`)

| Step | Alloc? | Notes |
|---|---|---|
| `genesis_heap_probe_run` | No | |
| `say` stack `msg[32]` | No | Existing Genesis helper |
| `fw_toast_show` | No direct edge (A2H toastscan) | `strncpy` + redraw |
| Display redraw virtuals (12) | **Unresolved** | Stock toast path; accepted as pre-existing G6D behaviour for review, not proven allocation-free in A2H/P1A |

**Claim boundary:** the probe and format are allocation-free. The stock toast redraw is not fully resolved; P1A does not claim the entire toast UI is proven allocation-free beyond the A2H direct-call closure.
