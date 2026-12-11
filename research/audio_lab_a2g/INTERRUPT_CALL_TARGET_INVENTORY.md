# A2G §7: interrupt indirect-call target inventory

Image: stock Play+ v1.3.0 with the A2F integration (`F6a`, C1). The interrupt code is stock code. The
CFW extension window (`0x60190B00`, 64 KiB) installs no vector and registers no interrupt callback, so
these results also hold for the A2G candidate `F6g`: same stock bytes, with only the extension
contents changed (`C1_BUILD_REPRODUCIBILITY.md`).

**Evidence classes.** Every claim below is labelled with its evidence class.
- **static:** disassembly of the image.
- **emulator:** Unicorn, virtual Play+.
- **architectural:** Cortex-M7 / i.MX RT1062 semantics.
- **device:** none. No physical device was used in A2G.

Emulator observations never complete a target set. They only cross-check a set that static
evidence has already established.

## 1. Method (static)

`tools/irq_inventory.py` performs whole-program recovery over the image.

**Code coverage.**
- The flash image is decoded at `0x60000000..`.
- The ITCM load image is also decoded: ITCM `0x0`–`0x144f8` is a copy of flash
  `0x60176254`–`0x6018a74c`, and `bl` offsets in that range are ITCM-relative.
- `ldr pc,[pc]` veneers are followed in both directions. For example, `0x600b5898` jumps to
  `0x13ca5` (EDMA_CreateHandle), and `0x14450` jumps to `0x600a80ad`.

**Function discovery.** Functions are seeded from:
- the vector table (VTOR `0x60030000`, 176 entries, 161 distinct handlers, 5 zero vectors);
- every linear-sweep `bl` target;
- every flash word that points at a function prologue (3674 seeds).

Jump tables are bounded: 181 TBB/TBH tables, none unbounded.

**Indirect-site origins.** For each indirect transfer, `tools/armprog.py` tracks register values
symbolically. IT blocks are merged into phi values, so for example the vectors 48–51 site loads from
`(0x20006bfc | 0x20006c00)`. The origin of each site is then classified as one of:
- global slot;
- field of an argument;
- virtual call (the class-hierarchy candidates come from constant stores to offset 0 of an object);
- argument (resolved through its registrations).

**Candidate sets.** Each origin gets a candidate set:
- for a global slot or field, every value ever stored to that slot or field;
- for a virtual call, every vtable entry at the offset;
- for an argument, its registrations.

Any candidate set that cannot be bounded falls back to the 1769 address-taken code pointers. That
fallback is over-approximate.

**Slot-writer sweep.** `tools/slot_writers.py` scans the whole image linearly for writes to a fixed
RAM slot:
- direct stores through a literal or `movw`/`movt` base within 0x400 B below the slot;
- indexed and block stores (`stm`, `strd`);
- bases passed to a callee that stores at the needed offset.

It backs every manual resolution.

**Manual resolutions.** `results/irq/manual_resolutions.json` replaces an automatic candidate set with
an exact set only where static evidence proves the set. 11 groups, 62 sites.

**Classification rules.**
- `RESOLVED_NO_ALLOCATOR_REACHABILITY`: the target set is exact and no target reaches the allocator or
  deallocator.
- `RESOLVED_ALLOCATOR_REACHABLE`: the target set is exact and the allocator is reachable over direct
  calls and exactly resolved edges.
- `PARTIALLY_RESOLVED`: covers two cases.
  - The target set is not exact.
  - The target set is exact, but the allocator is reachable only through some downstream site whose
    own set is over-approximate.
- `UNRESOLVED`: no candidates could be derived.

A site is never classified safe because the emulator did not observe an allocation.

## 2. Whole-program numbers (static)

| Quantity | Value |
|---|---|
| Decoded instructions | 340 130 |
| Functions | 6 535 |
| Indirect transfers | 6 491 |
| Address-taken code pointers | 1 769 |
| Vector table | 176 entries, 5 zero; 161 distinct handler addresses |
| Instructions reachable from any handler, candidates included | 231 751 |
| Interrupt-reachable indirect sites | 4 000 |
| Their classification | `UNRESOLVED` 78, `PARTIALLY_RESOLVED` 3 784, `RESOLVED_NO_ALLOCATOR_REACHABILITY` 72, `RESOLVED_ALLOCATOR_REACHABLE` 66 |
| Undecodable words on interrupt-reachable paths | 93 (all inside over-approximated regions) |

The 4 000-site figure is dominated by over-approximation. Once a single candidate set falls back to the
1 769 address-taken pointers, most of the UI, the sequencer and the file system become "reachable".
The 66 `RESOLVED_ALLOCATOR_REACHABLE` sites exist only inside such regions. None is reachable from a
handler over exact edges.

**Seeding limitation.** The prologue seeds include words inside the flash copy of the ITCM load image.
These produce phantom flash-address duplicates of ITCM functions. They only enlarge the
over-approximation; they cannot hide a real edge. They are not excluded, so they inflate the
whole-program counts.

## 3. First-level sites (static, with manual resolutions)

A first-level site is an indirect transfer in a handler's own code, or in code it reaches over direct
calls only, that is, before any other indirect transfer. There are 38 such sites in 43 handler
functions.

| Classification | Sites |
|---|---|
| `RESOLVED_NO_ALLOCATOR_REACHABILITY` | 31 |
| `PARTIALLY_RESOLVED` | 7 |
| `RESOLVED_ALLOCATOR_REACHABLE` | 0 |
| `UNRESOLVED` | 0 |

Handlers that reach the allocator or deallocator over exact edges: **none**.

Handlers that reach it only when over-approximate candidates are included: vectors 16–31 (eDMA),
116 and 128/129 (USB).

The full per-site table, generated by `tools/irq_first_level_table.py` into
`results/irq/first_level_sites.md`, is reproduced here:

| Vectors | Site | Function | Mechanism | Origin | Targets | Allocator / deallocator reach | Classification | Evidence | Confidence |
|---|---|---|---|---|---|---|---|---|---|
| 16-31 | `0x13ece` | `0x13e68` | `blx r6` | `[a0+0x0]` | `0x13a81`, `0x600b8135`, `0x600ba0b9` | over direct calls from a target: none; with downstream candidates: 7 alloc / 4 free entries | `PARTIALLY_RESOLVED` | manual: eDMA channel-handle callback | high; residual noted |
| 16-31 | `0x13f18` | `0x13e68` | `bx ip` | `[a0+0x0]` | same three | same | `PARTIALLY_RESOLVED` | same | high; residual noted |
| 36–43 (one per vector) | `0x600b9fc4`, `9fe4`, `ba004`, `ba024`, `ba044`, `ba064`, `ba084`, `ba0a4` | vector stubs | `blx r3` | `[0x20006cd0]` | `0x600b9741` | none | `RESOLVED_NO_ALLOCATOR_REACHABILITY` | manual: LPUART shared ISR slot | high |
| 44–47 (two per vector) | `0x600b7e84`, `7e9a`, `7ecc`, `7ee2`, `7f14`, `7f2a`, `7f5c`, `7f72` | LPI2C stubs | `blx r3` | `[0x20006b8c]`, `[0x20006ba4]` | ∅ (never written non-NULL) | none | `RESOLVED_NO_ALLOCATOR_REACHABILITY` | manual: LPI2C callback slots | high |
| 48–51 | `0x600b8e48`, `8e74`, `8ea0`, `8ecc` | stubs | `blx r3` | `[(0x20006bfc \| 0x20006c00)]` | ∅ | none | `RESOLVED_NO_ALLOCATOR_REACHABILITY` | manual (not NULL-guarded; see §4) | high |
| 72–75 | `0x600b9278`, `928a`, `92cc`, `92de`, `9300`, `9320` | SAI stubs | `blx r3` | `[0x20006c28]`, `[0x20006c24]` | ∅ | none | `RESOLVED_NO_ALLOCATOR_REACHABILITY` | manual (not NULL-guarded) | high |
| 99 | `0x600adc36`, `0x600adc3e` | `0x600adc28` | `blx r3` | `[0x20005de8]`, `[0x20005dec]` | `0x600ac46d`, `0x600ac47d` | none | `RESOLVED_NO_ALLOCATOR_REACHABILITY` | automatic (global slot) | medium |
| 100 | `0x600c0a88` | `0x600c0a6c` | `blx r2` | `[0x20007568+8]` | ∅ | none | `RESOLVED_NO_ALLOCATOR_REACHABILITY` | manual | high |
| 116 | `0x600b1182` | `0x600b1168` | `blx r3` | `[[0x200064c0]+0xc]` | 80 over-approximate candidates (virtual call) | some candidates reach `_malloc_r`/`operator new` over direct calls | `PARTIALLY_RESOLVED` | automatic | low |
| 116 | `0x601517a2` | newlib `_raise_r` (entered from `raise` `0x601517a8`) | `blx r3` | `[[_impure_ptr]+0x44][sig]` | 8 over-approximate candidates | with downstream candidates only | `PARTIALLY_RESOLVED` | automatic | low |
| 126, 127 | `0x600bae3c`, `0x600bae5c` | stubs | `blx r3` | `[0x20006d20]` | `0x600ba471` | none | `RESOLVED_NO_ALLOCATOR_REACHABILITY` | manual: USDHC shared ISR slot | high |
| 128-129 | `0x600c253c` | `0x600c25c0` | `blx r4` | `[r2+0x94]` | `0x600a6879` | none | `PARTIALLY_RESOLVED` | automatic (field) | low |
| 128-129 | `0x600c256e` | `0x600c25c0` | `blx r3` | `[[a0+0xc]+0x14]` | 5 candidates | `0x600b7199` (generic trampoline) reaches the allocator only through downstream candidates | `PARTIALLY_RESOLVED` | automatic (field) | low |
| 128-129 | `0x600c25aa` | `0x600c25c0` | `blx r3` | `[a0+0x90]` | `0x600c5c85` | with downstream candidates only | `PARTIALLY_RESOLVED` | automatic (field) | low |

The second-level sites behind the pinned LPUART, USDHC and audio-callback targets are also pinned
(LPUART transfer-handle callback → `0x600afeed`; USDHC transfer callbacks → `0x600c0c49` or NULL; audio
render hook `0x13a54` → `0x600ad379`). None reaches the allocator. The evidence for each group is in
`manual_resolutions.json`.

## 4. Groups

The confidence column above follows from the evidence. Every manual group is a static result whose
completeness rests on the whole-image linear sweep: the same instruction stream the recovery uses.

**eDMA (vectors 16–31).** Exact target set: {`0x13a81` audio, `0x600b8135`, `0x600ba0b9`}. Callbacks
are written only by `EDMA_CreateHandle` (zero) and by `EDMA_SetCallback`, which has three call sites
(ITCM `0x13964`, flash `0x600b8308` via veneer `0x600b85d0`, flash `0x600ba1d4` via veneer `0x600ba228`),
each passing a literal.
- The audio callback `0x13a81` does not reach the allocator, even with over-approximate candidates.
  The render hook `0x600ad379` makes a virtual call on a global engine object; that call is included
  over-approximately and still does not reach the allocator.
- `0x600b8135` and `0x600ba0b9` reach the allocator only through downstream indirect sites
  `0x600b8184` and `0x600ba114`, whose candidate sets are over-approximate.
- In the booted emulator only channel 0 (`0x20006b48`, callback `0x13a81`) has a callback; channels
  4 and 5 have NULL (emulator).

**Vector 116.** The handler loads a holder from `0x200064c0` and calls `[holder+0xc]`. The
registrations (`0x600ae37c`, `0x600b1198`) store a `std::function`-like object, but the invoker is not
resolved. The holder is NULL at boot (emulator), so a forced call in the emulator reads code bytes at
`0xc` and jumps to `0x477030e0`. That is why A2F's "target `0x477030e0`" was an artifact, not a
target.

The second site is newlib's `_raise_r` (signal dispatch through `reent->_sig_func`).
`_sig_func` (`0x20001630`) is NULL at boot (emulator), so `raise` takes the `_kill_r` path. If any
code ever called `signal()`, `_init_signal_r` would allocate the table with `_malloc_r` in that
caller's context.

**USB (128/129).** The class-driver callbacks are fields of handle objects. They include a generic
trampoline `0x600b7198` whose target is a field at +4. Not resolved in A2G.

**Not NULL-guarded (48–51, 72–75, USDHC `0x600ba4ba`).** These slots are never written non-NULL. If
the corresponding interrupt fired, the core would branch to address 0. That is a pre-existing stock
fault path, not an allocator path; it is recorded, not changed.

## 5. Emulator cross-check (supporting only)

`tests/a2g_isr_observe.py` forced `call_isr` on all 161 handlers, each from a freshly loaded boot
snapshot, with hooks on every allocator and deallocator entry and on every first-level site.
Results are in `results/irq/isr_observation.json`.
- 22 handlers returned; the remainder hit the 2 M instruction cap or faulted on unmodelled
  peripherals.
- Allocator or deallocator entries: **0**.
- Observed targets agree with the pins: UART `0x600b9741`, USDHC `0x600ba471`, DMA `0x13a81`.
- Vectors 48–51 and 74/75 branch to `0x0`; vector 116 jumps to `0x477030e0`, matching §4.
- Two forced audio renders, `0x13a81(0x20006b48, 0, 1, 1)` and `0x600ad379(0x20280000, 0x20280400)`,
  made no allocator calls.

The emulator does not model NVIC enable state or real peripheral status, so most handlers take their
idle path. This run therefore cannot show absence. It only fails to contradict the static result.

## 6. Comparison with A2F

A2F reported "40 sites in 18 handlers", including the target `0x477030e0`. That count is not directly
comparable with this one:
- A2F walked straight-line runs inside each handler, on emulator memory, and listed the indirect
  transfers it met as a lower bound. A2G recovers the whole program, follows every reached function
  and veneer, and classifies each indirect site with its target set.
- A2G merges IT blocks; counts first-level sites per function rather than per vector; and uses exact
  pins.
- A2F's `0x477030e0` came from reading a NULL holder (above).

The A2F conclusion that interrupt allocation is not excluded stands. A2G narrows it:
- no handler reaches the allocator over exact edges;
- the open paths are vector 116, the USB class callbacks, and the two non-audio eDMA callbacks'
  downstream sites.

## 7. Result

| Item | Status |
|---|---|
| First-level target sets | 31 of 38 exact (`RESOLVED_NO_ALLOCATOR_REACHABILITY`), 7 `PARTIALLY_RESOLVED` |
| Allocator reachable from an interrupt over exact edges | Not found (static) |
| Allocator reachable from an interrupt with over-approximate candidates | Yes: vectors 16–31, 116, 128, 129 |
| Complete proof that no interrupt allocates | **Not achieved** |
| Audio path (DMA callback `0x13a81` → render hook `0x600ad379`) | No allocator reach, even over-approximated (static), and none observed when forced (emulator) |

Gate G2 is therefore **PARTIAL**. The A2G allocation strategy does not depend on closing it
(`SAFE_ALLOCATION_STRATEGY_COMPARISON.md`).
