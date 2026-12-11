# A2G §13: session ownership and lifetime

**Result: PASS within the offline scope (static, emulator).** The single 1 256 B session and the
Genesis UI ownership model from A2F are kept. Strategy A changes only the allocator entry
(`HEAP_CAPACITY_CHECK_AUDIT.md`). Lifetime and reuse are unchanged:
- one allocation per power cycle, on the first Audio Lab analysis;
- the object is reset in place for every later analysis;
- it is never freed.

Evidence classes:
- **static:** source, link map, disassembly;
- **emulator:** isolated Unicorn session tests (`results/ga_session_arm.txt`, 29/29) and the
  virtual Play+ walkthrough R2 (`results/r2_audio_lab_vdev/`);
- **device:** none.

## 1. Ownership chain (static)

```
cfw_ram.pages (CFW RAM, 256 B region)
  -> struct pg            fw_operator_new, first page use      (G6D, pages.c pg())
     .genesis -> struct genesis_ui   fw_operator_new, 3 212 B, first Genesis open  (G6D, genesis_ui.c state())
                 .audio -> struct genesis_audio   fw_malloc_r(_impure_ptr, 1 256), first analysis  (A2G)
```

- Each link is created once and validated by a magic word before use: `PG_MAGIC`, `GN_MAGIC` and
  `GA_MAGIC`.
- No CFW code frees any of the three objects. The link maps contain no deallocator relocation
  (`F6g`: 19 `fw_operator_new`, 1 `fw_malloc_r`, 0 free/delete).
- Native code holds no reference to any of them. The only pointers are `cfw_ram.pages`, `pg.genesis`
  and `genesis_ui.audio`.

## 2. Lifecycle items

| Item | Behaviour | Evidence |
|---|---|---|
| Initialization | `genesis_audio_get` returns the existing object if `*slot` holds one with `GA_MAGIC`. Otherwise it runs the fail-closed check, calls `_malloc_r`, zeroes the object, sets the magic and only then stores the pointer. A failed check or a NULL return leaves the slot 0 and shows "No memory" | static; emulator (session tests: 4 B short → NULL, allocator not entered, heap bytes unchanged; injected race → NULL, slot 0) |
| Pointer storage | `struct genesis_ui::audio` (one word in the 3 212 B Genesis object, which already existed in A2F). No CFW RAM is used | static (link map: CFW RAM 0 B) |
| Alignment | `_malloc_r` returns 8-byte-aligned memory (`0x2003bb68` in the heap test; R2 session pointer 8-byte-aligned). The session needs 4-byte alignment (float and pointer fields) | emulator |
| In-place reset | `genesis_audio_begin` rewrites every field that `step` reads (source identity, position, limit, step frames, velocity table) and reinitialises the engine state with `alr_init`. Nothing from a previous analysis is reused | static; emulator (repeated analyses of six fixtures match the reference in any order) |
| Repeated analysis | Same object; no further allocation | emulator (R2: more than 20 analyses plus 8 refused reads, one allocation over the whole run; session tests: object reused) |
| Cancellation | Back while running sets `GA_CANCELLED` and the UI state `CFG`. The step function runs only in `GA_RUN`, so it stops reading PCM | static; emulator (R2: position frozen while cancelled, including across a native import) |
| Error recovery | `ERR_READ`, `ERR_CHANGED` and `ERR_ENGINE` are terminal for that analysis. The next Click re-runs `begin` on the same object | emulator (R2: an empty-slot read failure and an injected invalidation are each followed by successful analyses) |
| Source invalidation | Identity (pool slot entry: both channel pointers, channel count, frame count) is checked before every chunk | static; emulator; see `SOURCE_INVALIDATION_VALIDATION.md` |
| Lab switching | Not possible while running: every input except Back is swallowed (R2). When idle, the session is untouched by other labs, because only `generate_audio`, the RUN branch of `cfw_genesis_tick` and the Back handler reference `g->audio` | static; emulator |
| Menu exit and reopening | Leaving Genesis while running cancels the analysis (`cfw_genesis_tick`: view not Genesis → cancel). Reopening keeps the lab, the Sample choice and the same session pointer | emulator (R2) |
| UI lifecycle | The Genesis UI object outlives the view; the pointer persists while Genesis is closed | emulator (R2: same pointer after re-entry, after a native import and after a native deletion) |
| Project lifecycle | The session stores no project pointer. `begin` re-reads the pool entry and `step` re-checks it, so a project or pool change between analyses is picked up by the next `begin`. A change during an analysis requires leaving Genesis, which cancels it | static; emulator (R2 native import case) |
| Firmware reset | A reset clears the heap and RAM. `cfw_ram_check` then sees `alive_ms` ahead of `fw_millis` or a layout mismatch and zeroes `cfw_ram`, so the whole chain is rebuilt from nothing | static |

## 3. Can the session be orphaned?

There is no path to a **dangling** session pointer: nothing frees the Genesis UI object or the session,
and no native code knows either address (static).

There are paths that **orphan** (leak) the session together with its owners. All of them pre-date
Audio Lab and orphan the G6D objects in the same way:

| Path | Effect | Audio Lab's addition |
|---|---|---|
| `cfw_ram_check` zeroes `cfw_ram` without a reset. This happens when `fw_millis` wraps (u32 milliseconds, about 49.7 days of uptime), making `now < alive_ms` true | `pg`, `genesis_ui` and the session are leaked; the next use allocates new ones | +1 264 B leaked per such event (if Audio Lab was used) |
| `pg.magic` or `genesis_ui.magic` found corrupt (memory corruption) | That object and everything below it is leaked and recreated | +1 264 B |
| `genesis_ui.audio` corrupt but `GA_MAGIC` absent at the pointed address | `genesis_audio_get` treats the slot as empty and allocates again | +1 264 B |

A leak is not a use-after-free. The leaked chunk remains valid heap memory owned by nobody, and the
next allocation goes through the same fail-closed check. These paths are documented, not changed:
general native deallocation remains unverified, so A2G adds no `free`.

## 4. No new persistent allocations

A2G adds no allocation. The single `fw_malloc_r` call site replaces A2F's single `fw_operator_new`
site for the same object (link maps `F6a`/`F6g`). Lifetime accounting is unchanged:
1 264 B of heap, at most once per power cycle (plus the orphan cases above).

## 5. Limits

- Physical-device heap occupancy and uptime behaviour are not observed (see `HARDWARE_PREFLIGHT_PLAN.md`).
- Lab switching after the allocation was exercised only through re-entry with the lab retained. The
  "session is untouched by other labs" claim is static.
