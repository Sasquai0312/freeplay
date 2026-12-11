# A2H §13: allocator concurrency assessment

**Result: concurrency safety is not established. The device allocation gate stays BLOCKED.**

The stock heap has no lock: newlib's lock hooks are empty functions, and nothing masks interrupts around
allocation. Safety therefore depends on one property: no interrupt handler allocates or frees while
thread-mode code is inside the allocator. For 34 of the 38 first-level interrupt sites, and for every
eDMA and audio path, that property now holds exactly. For vector 116 and USB (vectors 128 and 129) it is
neither shown nor refuted. Over-approximate candidates from those vectors reach `_malloc_r`,
`operator new` and `_free_r` (`REMAINING_INTERRUPT_REACHABILITY.md`).

NULL-on-failure (`_malloc_r` returns NULL instead of the fatal `operator new` path) protects against
exhaustion. It does **not** protect against a concurrent free-list update. An interrupt that allocates
in the middle of a thread-mode `_malloc_r` can corrupt the list whatever the return convention.

## 1. Static facts (stock PlayPlus v1.3.0 code)

| Item | Finding | Evidence |
|---|---|---|
| Allocator entry points | `_malloc_r` `0x60150bf4`; `operator new` `0x600ad664` (thunk `0x600aab64`), which calls `_malloc_r` and goes fatal on NULL when the OOM flag `0x20004c94` is set; `_free_r`; `_sbrk` `0x601713e0` | A2F/A2G reports; `symbols.ld` |
| Lock | `_malloc_r` calls `__malloc_lock` `0x60153118` and `__malloc_unlock` `0x60153124` (three sites: `0x60150c1e`, `0x60150c9a`, `0x60150ccc`). Each passes the lock object `0x20039b25` and tail-calls `0x601509e4` / `0x601509e8`. **Both are a single `bx lr`** | `tools/alloc_lock_scan.py` → `results/static/alloc_lock_scan.txt` |
| Interrupt masking | No `cpsid`, `cpsie` or `msr` to PRIMASK, BASEPRI or FAULTMASK in `_malloc_r`, its `sbrk` helper `0x60150bb4`, `_sbrk` or the lock hooks | same |
| Shared state | Free-list head `0x20039b54`, `sbrk` start `0x20039b58`, `_sbrk` heap end `0x2003b198`. All are in `.bss` and are written without protection | static |

The emptiness of the lock hooks is a property of this build of newlib-nano: single-threaded retargeting.
A2H does not change it. Adding a lock or masking interrupts would be a native allocator modification
or broad masking, both excluded by §24.

## 2. Which contexts allocate

| Context | Allocator use | Status |
|---|---|---|
| Thread mode (main loop): stock UI, project and sample code, and every CFW allocation | Yes | Known; serialised among themselves (one main loop, no RTOS found) |
| Audio Lab session | One `_malloc_r(_impure_ptr, 1256)` per `cfw_ram` lifetime, in thread mode, after `genesis_heap_fits` | E: IPSR 0 on every allocation recorded in A2H (`case_*.json`, `extension_operator_new` and `allocations` with `ipsr`) |
| eDMA vectors 16–31 (including the SAI audio path) | None, even with over-approximate candidates | S, exact (A2H §12) |
| 31 other first-level sites (A2G) and the 3 A2H closures | None | S, exact |
| Vector 116 (GPT1 one-shot) | Unknown: the callable at `0x200064c0` is never set in any emulator state; its candidates reach the allocator | S partial; E: never armed |
| Vectors 128/129 (USB) | Unknown: exact first-level targets, but about 100 downstream class-layer sites are over-approximate, with candidates reaching the allocator | S partial |

**Emulator observations (supporting only).** Over every A2H Apply case:
- the watched words `0x200064c0`, `0x20005df0` and `0x20005df4` stayed 0;
- the `_sig_func` table pointer `0x20001630` was never written;
- GPT1 was never armed;
- the emulator raised no USB interrupt.

These show that the paths were not exercised in the emulator. They do not show that the device never
exercises them.

One observation points the other way. During every playback capture, stock code wrote NVIC ISER3 =
`0x20000` once per MIDI message (16 writes; `irq_watch.nvic_iser_writes`). That enables IRQ 113, the
USB OTG1 interrupt (vector 129). So the USB vector is enabled while the sequencer sends MIDI. On a device
with a USB host attached, its handler can run concurrently with main-loop code. The vdev raises no USB
interrupts, so this path is not exercised offline.

## 3. Race analysis for the Audio Lab allocation

| Race | Outcome | Evidence |
|---|---|---|
| Thread-mode allocation vs thread-mode allocation | Impossible: one main loop | S |
| Free between check and allocation (thread mode) | The chunk grows; the allocation succeeds | E: A2G heap check, A2H rerun 26/26 |
| Allocation between check and allocation that consumes the chunk | `_malloc_r` returns NULL ("No memory"); never fatal | E: A2G injected race, A2H rerun 26/26 |
| Corruption during the check's walk | Refused or allocated; never fatal, never a fault (193/193) | E: A2G, A2H rerun |
| Interrupt allocation **inside** `_malloc_r` (thread mode preempted mid-update) | **Not protected.** The interrupted list update can leave the list inconsistent for both sides. This hazard is pre-existing: it applies equally to every stock thread-mode allocation | S: lock hooks empty |

The Audio Lab adds one thread-mode allocation per `cfw_ram` lifetime. The stock firmware already makes
many thread-mode allocations, for example on sample import, project load and menu construction. If an
interrupt allocator existed, the Audio Lab would add one exposure window, of the length of one
`_malloc_r` call, to a population of stock windows. A2H cannot quantify the device-level probability.

## 4. What could close this

| Route | Permitted in A2H | Status |
|---|---|---|
| Pin the remaining USB class-layer sites to the class config list `0x200005f8` and resolve the class-driver virtual calls | Yes (static) | Partly done: first-level exact, class callbacks identified. The 74-candidate virtual call at `0x600c65a8` and about 100 field sites remain. Substantial further static work |
| Establish the vector-116 callable's writer | Yes (static) | Not found. Only computed-address writers remain; see §12 |
| Device evidence (does vector 116 fire; which USB class callbacks run) | No (P1/P2 not authorised; and P1 is read-only heap measurement, not tracing) | — |
| Mask interrupts or add a heap lock | **No** (§24) | — |

## 4a. Coverage of the §13 list

| Item | Finding |
|---|---|
| Allocator reentrancy | Not reentrant against interrupts: the lock hooks are empty and nothing masks interrupts (§1). Reentrancy within thread mode does not arise, because there is one main loop |
| Shared `_impure_ptr` | One global reent structure, shared by all callers including the Audio Lab. `_malloc_r` uses it only for `errno` and the lock argument. The free-list head and `sbrk` state are globals, not per-reent, so a second reent would not isolate anything |
| Lock or synchronisation behaviour | No functional lock; see the `alloc_lock_scan` evidence |
| Task and callback scheduling | No RTOS or scheduler found. Deferred work runs from the main loop. Interrupt-context callbacks are the vector 116 callable and the USB class callbacks, which are the open items |
| Interrupt-context heap mutation | Excluded for 34 of 38 first-level sites plus all eDMA and audio. Not excluded for vectors 116, 128 and 129 |
| Free-list consistency | Mid-update preemption can corrupt the list. Corruption that is already present when the Audio Lab check walks the list is handled fail-closed (193/193) |
| Allocation bookkeeping | Chunk size word at ptr−4, or ptr−8 with a negative alignment pad. No in-use bit; "free" means on the list. Updated non-atomically across several stores |
| Heap growth | `sbrk` moves the heap end `0x2003b198` within the arena `0x2003b264`–`0x2005ca64`, unprotected. The Audio Lab check accounts for the `sbrk` tail as A2G specified; a concurrent `sbrk` falls under the same unprotected window |

## 5. Decision input

- **Offline Audio Lab allocation safety** (size, check, NULL handling, ownership): supported, unchanged
  from A2G.
- **Concurrency with interrupt allocation:** not established. Gate H6 is PARTIAL, and the **device
  allocation gate stays BLOCKED**.
