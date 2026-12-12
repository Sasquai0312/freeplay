# P1AS-F transitive allocation audit

## Hooks (all callers, not only extension LR)

| Entry | Address | Role |
|---|---|---|
| `_malloc_r` | `0x60150bf4` | newlib malloc |
| `operator new` | `0x600ad664` | C++ new |
| `operator new` thunk | `0x600aab64` | new thunk |
| delete stubs | `0x601546d8`, `0x601509ec` | deallocation entries used by the emulator model |
| `sniprintf` | `0x601517e0` | type-7 formatting witness |
| type-7 begin | `0x600b43c8` | allocator-reaching widget begin |
| FLUSH | `0x600ab350` | display-manager flush method |
| DISP_REFRESH | `0x600ab134` | enqueue |
| `cfw_genesis_render` | `0x6019cffc` | diagnostic paint |

`UC_HOOK_MEM_WRITE` on the free-list head was **not** used. On this Unicorn build that hook swallows the store and corrupts the allocator (menu open then faults at `0x600ebf34`). Heap metadata was sampled by reading `fw_malloc_free_list` (`0x20039b54`) and `fw_sbrk_end` (`0x2003b198`) after each scenario.

`calloc` / `realloc` were not separate hooked symbols. Calls that reach `_malloc_r` are included. No such call occurred on the presentation windows.

## Attribution classes during presentation (D)

| Class | Result |
|---|---|
| A Direct diagnostic allocation | **None.** Extension LR malloc count 0. Probe and `text_f` path issued no allocator call. |
| B Transitive native allocation caused by the diagnostic | **None observed.** malloc/new/free counts 0. Free-list head and sbrk end unchanged versus the open snapshot. |
| C Independent native allocation | None in the D window. |
| D Existing rendering changed by the diagnostic | One extra `cfw_genesis_render` versus idle, same REFRESH count as an ordinary encoder redraw, no allocator delta versus B. |

A zero extension-LR count is not the whole argument. The same windows also show zero entries to `_malloc_r`, `operator new`, the new thunk, and both delete hooks, plus an unchanged free-list head.

## Dismissal window

Ten `_malloc_r` calls, all with stock link registers. The same count appears when leaving Genesis without ever arming the diagnostic. Free-list head moves (`0x2004541c` → `0x20042fe0`). sbrk end stays `0x2005ca4c` (no arena growth observed). This is ordinary UI restoration, not type-7 begin (`sniprintf` and type-7 begin stayed 0).

## Stack limitation

Frames are LR plus thumb-looking words on the stack. A word in the extension range on a dismissal stack (`text` at `0x6018eb0e`) is not by itself a call edge; the return addresses of the allocator calls are stock. Presentation had no allocator frames to attribute.
