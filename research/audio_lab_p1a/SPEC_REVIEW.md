# P1A §14: diagnostic specification review

Baseline: `research/audio_lab_a2h/P1_DIAGNOSTIC_SPECIFICATION.md`.

| Assumption | Status in P1A |
|---|---|
| F1a / G6D base, no Audio Lab session | Met: F1a_p1a_probe build |
| Read-only bounded walk (1024), signed sizes | Implemented in `genesis_heap_probe.c` |
| No `_malloc_r` / `new` / `free` | Met in probe; toast path is stock `fw_toast_show` |
| Toast ≤32 chars | Single compressed toast `H n# f# L# s# Y\|N` (no `.bss`) |
| Trigger = owner action | Provisional **Shift+Top** in Genesis CFG (review item) |
| `0x2003b198` sbrk end | Used; also added `fw_sbrk_end` to symbols patch for review |
| 12 toast-redraw virtual calls | **Unresolved** (stock path; G6D already uses toast on device) |
| Instantaneous capacity ≠ later safety | Stated in headers and protocol |
| Concurrent allocator during walk | Same residual as A2H (vectors 116/128/129) |

## Unresolved hardware dependencies

- Real heap shapes on owner projects (needs physical run after separate authorisation).
- Toast redraw virtual call closure.
- Final trigger vs G6D input map.
- Independent SHA-256 of any flashable package (none produced).
