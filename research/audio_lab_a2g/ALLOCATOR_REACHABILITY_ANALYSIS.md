# A2G §8: allocator reachability across execution contexts

Every row names its evidence class:
- **static:** disassembly or link map;
- **emulator:** Unicorn virtual Play+;
- **architectural:** Cortex-M7 and newlib semantics;
- **device:** none. No physical-device evidence exists in A2G.

Emulator evidence is never promoted to device evidence.

## 1. Allocator and deallocator entries (static, stock v1.3.0)

| Entry | Address | Failure behaviour |
|---|---|---|
| `operator new` | `0x600ad664` (thunks `0x600aab64`, `0x600aab68`) | Calls `_malloc_r`. On NULL, takes the fatal branch at `0x600ad67e` (the OOM flag at `0x20004c94` is set during initialization and is never cleared) |
| `_malloc_r` (newlib-nano) | `0x60150bf4` | Returns NULL and stores `errno = 12` (ENOMEM) through the reent pointer. No fatal path |
| `_sbrk_r`, `_sbrk` (via newlib-nano `sbrk_aligned`) | `0x60151738`, `0x601713e0` | Limit `0x2005ca64`; failure returns −1 to `_malloc_r` |
| `free`, `_free_r` | `0x601509ec`, `0x60150ab4` | Address-ordered insert with coalescing |
| `__malloc_lock` / `__malloc_unlock` | — | `bx lr`: no locking (A2F `ALLOCATION_SAFETY_REPORT.md`) |

Heap state:
- free-list head `0x20039b54`; sbrk start `0x20039b58`;
- heap end `0x2003b198` initially;
- arena `0x2003b264`–`0x2005ca64` (137 216 B);
- `_impure_ptr` `0x200015e8` → reent block `0x200015ec` (a constant; never re-pointed in this image).

## 2. Contexts

| Context | Reaches the allocator? | Evidence |
|---|---|---|
| Thread mode: stock main loop, UI, file I/O | Yes, by design. Stock code has about 1 195 direct allocator call sites (A2F). | static |
| Thread mode: CFW (G6D features) | Yes: 19 `fw_operator_new` call sites in base CFW and extension code, unchanged from G6D (`F0p`, `F1a`: 19; `F6g`: 19) | static (link maps) |
| Thread mode: Audio Lab (A2G) | Exactly one call: `fw_malloc_r` at `0x6019b360` in `genesis_audio_get`, reached from `cfw_genesis_tick` (UI tick) after `genesis_heap_fits`. No `operator new`, `free` or `delete` from Audio Lab code. | static (link map relocations: `F6a` 20× `fw_operator_new`; `F6g` 19× `fw_operator_new` + 1× `fw_malloc_r`) |
| Audio Lab analysis step (`genesis_audio_step`) | No allocation; it works inside the session object | static (source and link map), emulator (R2: no further allocation across more than 20 analyses) |
| Audio interrupt path: eDMA ch0 → `0x13a81` → `0x13a18` → render hook `0x600ad379` | Not reachable, even with over-approximate candidates | static; emulator (forced render: 0 allocator entries) |
| Other interrupt handlers | Not reachable over exact edges. Reachable with over-approximate candidates from vectors 16–31 (non-audio eDMA callbacks), 116 and 128/129 (USB) | static (`INTERRUPT_CALL_TARGET_INVENTORY.md`) |
| Exception handlers 2–15 (NMI, faults, SVC, PendSV, SysTick `0x600b154c`) | Not reachable over exact edges | static |
| Forced execution of all 161 handlers | 0 allocator or deallocator entries | emulator (supporting only) |
| Allocation in thread mode during the R2 walkthrough | Every `operator new` and `_malloc_r` entry ran with IPSR = 0 | emulator (`results/r2_audio_lab_vdev/`) |
| Physical device | Not tested | none |

## 3. Architectural consequences

- **No allocator lock.** Interrupts on the Cortex-M7 preempt thread mode at any instruction, and the
  newlib locks are no-ops. If any handler allocated or freed while thread-mode code was inside the
  allocator, the heap could be corrupted. That hazard predates Audio Lab: stock code makes about 1 195
  thread-mode allocator calls, and G6D adds 19 more. Audio Lab adds one call per power cycle, at a
  user action.
- **The check is not atomic.** Between `genesis_heap_fits` returning 1 and `_malloc_r` running, a
  handler that allocated could consume the fitting chunk. Under A2F (`operator new`) that ends in the
  fatal out-of-memory branch, which `tests/a2g_heap_check_unicorn.py` reproduces by injection. Under
  A2G (`_malloc_r`), the same interleaving returns NULL with ENOMEM, the session reports "no memory",
  and nothing fatal runs (same test). The interleaving is an injected test condition, not an observed
  native event.
- **Handlers that free memory** between the check and the allocation only make the allocation more
  likely to succeed (test: "chunk grows").

## 4. What this establishes

- The Audio Lab allocation runs in thread mode only, once, through a nonfatal allocator entry, after a
  fail-closed check (static, emulator).
- No interrupt reaches the allocator over exactly resolved edges (static).
- Whether every interrupt is allocation-free is **not proven**. The vector 116, USB and non-audio eDMA
  downstream sites remain over-approximate.
- The residual hazard (heap corruption from an allocating interrupt racing any thread-mode allocator
  call) is a property of the stock firmware. Audio Lab neither creates nor widens it materially: it
  adds 1 call to roughly 1 214 existing thread-mode call sites. Audio Lab cannot remove it without
  native allocator patching or interrupt masking, both excluded by §22.
