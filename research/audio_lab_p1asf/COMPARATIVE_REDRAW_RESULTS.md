# P1AS-F comparative redraw

Frozen image, in memory, no `.ppf` written. Same Genesis-open snapshot restored before each scenario. Trace: `results/flush_audit.json`. Follow-up: `results/compose_followup.json`.

| Scenario | FLUSH method | REFRESH | type-7 begin | genesis render | malloc/new/free | free-list head | sbrk end |
|---|---|---|---|---|---|---|---|
| A idle 400 ms | 0 | 0 | 0 | 0 | 0 | `0x2004541c` | `0x2005ca4c` |
| B encoder redraw | 0 | 1 | 0 | 1 | 0 | unchanged | unchanged |
| C capture, dirty cleared late | 0 | 1 | 0 | 1 | 0 | unchanged | unchanged |
| D capture + presentation | 0 | 1 | 0 | 1 | 0 | unchanged | unchanged |
| E present then Back | 1 | 18 | 0 | 1 | 10 malloc + 9 new-thunk + 6 free | `0x20042fe0` | unchanged |
| Leave Genesis, no diagnostic | 1 | — | — | 0 | 10 malloc | — | — |

D and B match on allocator and FLUSH behavior. D adds the line `n17 f57048 L54108Y`. C still presented: the 40 ms redraw gate elapsed inside the button hold before `dirty` was cleared. That attempt did not isolate “capture without paint”, and it was still allocation-free.

Leave-Genesis mallocs (E) match a Back press that never ran the diagnostic (`compose_followup.json`: 10 `_malloc_r`, FLUSH 1). Those calls are ordinary screen restoration (category D), not a diagnostic-only path. Immediate link registers are stock (`0x600ad670` inside `operator new`, `0x600e9e7e` menu construction). Type-7 begin stayed 0, so this FLUSH did not take the snprintf allocator edge.

Compose pump `0x600ab198` runs thousands of times in both windows (4273 during presentation, 4643 during dismiss). It is existing display work. Diagnostic presentation adds one `cfw_genesis_render` and does not add an allocator call.
