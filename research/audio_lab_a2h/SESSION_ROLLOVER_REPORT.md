# A2H §15: `fw_millis` rollover and session ownership

**Result: H8 PARTIAL. No correction is accepted; the leak is documented and needs an owner decision.**

When the 32-bit millisecond counter wraps (every 2³² ms ≈ **49.7 days of continuous uptime**), CFW's
reset detector treats the wrap as a reboot:
- it zeroes `cfw_ram`;
- every heap object CFW owned through it becomes unreachable, but stays allocated: **6 objects,
  7 728 B**, of which the Genesis UI and the Audio Lab session are 4 484 B;
- the owners re-create their objects, and the Audio Lab works correctly afterwards.

Nothing is freed, so no dangling pointer arises. None of the three alternatives the brief names can be made
safe without an unverified assumption about device boot timing, or a use-after-free risk after a genuine
reset.

A2H also found a **pre-existing** residual in the opposite direction: a warm reset that happens very soon
after boot is not detected (§5).

No deallocator was introduced and no prolonged runtime was run. The wrap was produced by writing
`fw_millis` in the emulator; that is controlled time-state manipulation, offline only.

## 1. Exact reset condition

`cfw_ram_check()` (`cfw/src/screen.c`) runs first in the main-loop hook `cfw_app_update` and in every
input hook:

```c
if (cfw_ram.layout != CFW_RAM_LAYOUT || now < cfw_ram.alive_ms) { zero cfw_ram; layout = CFW_RAM_LAYOUT; }
cfw_ram.alive_ms = now;                       /* now = fw_millis */
```

The audio-interrupt hooks (`mod_live`) also require `fw_millis >= cfw_ram.alive_ms`, so they stay inactive
until the main loop has re-stamped the block.

| Fact | Value | Evidence |
|---|---|---|
| `fw_millis` | u32 at `0x200064c8`, incremented by the stock SysTick handler | `symbols.ld`; emulator |
| Cleared at boot | Yes: the stock `.bss` clear loop (`0x60030392`) writes 0 first | `results/rollover/warm_reset_rc_*.txt` |
| `cfw_ram` | `0x20002700`–`0x200027ff`. Stock startup copies `.data` to `0x20000000` (`0x22e8` B) and clears `.bss` from `0x20002800` (`0x389e0` B), so `cfw_ram` sits in the uninitialised gap and **survives a warm reset** | startup tables (static); emulator |
| Heap after any reset | Logically empty: the free-list head `0x20039b54`, the `sbrk` start `0x20039b58` and the `_sbrk` heap end `0x2003b198` are all in `.bss` | static |
| Wrap | At 2³² ms, `now` becomes small while `alive_ms` is large, so `now < alive_ms` and the block is zeroed, exactly as for a reboot | emulator (§3) |

**The time comparison is the only warm-reset detector.** After a warm reset, the layout word still
matches, so only `now < alive_ms` can tell CFW that every heap pointer in `cfw_ram` refers to a heap that
no longer exists. That is why the wrap is treated as a reset.

## 2. Ownership and pointer lifetimes

`cfw_ram` is the only root for CFW heap state. There is no other static storage, because CFW code has no
writable sections.

| Object | Owner pointer | Allocated by | Size (chunk) | Pre-wrap address | After wrap |
|---|---|---|---|---|---|
| Pages state (`PG_MAGIC`) | `cfw_ram.pages` (`+0xfc`) | `pg()`, `operator new` | 212 B | `0x200489f0` | Leaked; re-created at once (`0x2004ac88`) |
| Colors (`COL1`) | pages slot `+0xa8` | `col_state()` | 1 956 B | `0x2004ced0` | Leaked; re-created |
| Mod (`MOD1`) | pages slot `+0xac` | `cfw_mod_tick()` | 928 B | `0x2004a818` | Leaked; re-created |
| Genesis UI (`GN_MAGIC`) | pages slot `+0xb8` | `genesis_ui` getter | 3 220 B | `0x2004d738` | Leaked; re-created on the next Genesis open (`0x20050300`) |
| **Audio Lab session (`GAA1`)** | Genesis UI `+3208` | `genesis_audio_get`, `_malloc_r` | 1 264 B | `0x2004e3d0` | Leaked; re-created at the next analysis (`0x20050f98`) |
| Slice points (`PTS1`) | `cfw_ram.view.pts` (`+0xa8`) | sliceview | 148 B | `0x20048960` | Leaked; re-created |
| Preview widget (vtable `0x60190414`) | `cfw_ram.view.widget` (`+0x98`) | sliceview, inserted into the stock display | 64 B | `0x20046608` | **Not leaked:** the stock display manager still owns and references it (chunk `0x2003b334`). CFW forgets it |
| Other `cfw_ram` heap pointers (delete-project state, randomize undo, CC preset UI) | `cfw_ram` fields / pages slots | — | — | Not allocated in this run | Would leak the same way if allocated |

The Audio Lab adds one object, the 1 264 B session, to the set that already leaked in G6D. In G6D the
same wrap leaks the other five objects, about 6.46 KB in this configuration. The G6D Genesis UI object is
3 208 B (`research/g6d/10_seed_navigation.md`), 4 B smaller because it has no session pointer.

## 3. Emulator experiment (`rollover_wrap`, F6g: 11/11 in the final run; 12/12 with the setup check in the standalone rerun)

| Step | Observation |
|---|---|
| Before | Chain `cfw_ram` → pages `0x200489f0` → Genesis UI `0x2004d738` → session `0x2004e3d0`; Audio Lab allocations `[1256]`; preview of `a2h_multi` |
| Wrap | `fw_millis` set to 2³² − 1 501, then 4 s of emulated time: the stock SysTick wraps the counter. Afterwards `fw_millis` = `0x9c3`, `alive_ms` = `0x9c2`, layout unchanged, Genesis UI pointer gone |
| Old objects | All 6 CFW-owned objects are still allocated: none is on the free list (newlib-nano arena walk). **Leak: 7 728 B per wrap** |
| Immediate re-creation | `operator new` 204 B (pages), 920 B (mod), 1 948 B (colors), all thread mode; PTS re-created |
| Input after the wrap | Bottom does not reach the old preview: no Apply entry, zero pattern changes |
| Reopen | `operator new` 3 212 B (Genesis UI); first analysis `_malloc_r` 1 256 B (thread mode) at a new address |
| Analysis and Apply | Preview equals the S1 reference; native Apply readback correct |
| Dangling pointers | Scan of every DTCM and OCRAM word for the six leaked addresses: none outside the leaked chunks. One match (`0x2004e3d0` at `0x20040190`, inside a 32 B stock chunk) was already in the case's starting snapshot, while that address was still free heap. It is a stale stock word, not a reference, and no write to it happened during the case (write watch: `results/apply/rollover_watch/`) |
| Control (`rollover_forward_jump`) | A jump to 2³¹ without a wrap keeps `cfw_ram`, the same chain and the preview |

**Cumulative effect.** One leak per 49.7 days of uninterrupted uptime, of at most the objects in use at that
moment. Against the 55 664 B free after the first analysis (A2G R2, emulator; device values unknown),
about 7 wraps, roughly **a year of continuous uptime without a power cycle**, would exhaust the free
heap, ignoring fragmentation. At that point `operator new` failures become fatal (the OOM flag is set
after boot). A power cycle resets everything. These are emulator heap numbers; device numbers would come
from P1.

## 4. Alternatives (brief §15)

| Option | Idea | Assessment | Decision |
|---|---|---|---|
| **A. Preserve existing owner lifetimes** | Do not zero `cfw_ram` on a wrap; keep the owners | Needs a way to tell a wrap from a warm reset. Both show `now < alive_ms` with a matching layout. With no second signal, preserving on a wrap also preserves after a warm reset, giving pointers into a heap that was logically freed: **use-after-free** | Rejected |
| **B1. Rollover-safe arithmetic: signed difference** | Reset if `(s32)(now − alive_ms) < 0` | A warm reset after more than 2³¹ ms (24.8 days) of uptime gives a positive difference. That reset is then **missed** and stale pointers are adopted: use-after-free. It trades a bounded leak for a memory-safety hole | Rejected |
| **B2. Wrap window** | Treat `alive_ms > 2³² − W` together with `now < W′` as a wrap | Correct only if no warm reset can complete its boot and reach `cfw_ram_check` within `W′` while the previous `alive_ms` was within `W` of the wrap. That depends on device boot time and main-loop cadence, which are not measured on hardware (the emulator first check is at about 1.9 s; device unknown). A small, unverified window | Not accepted without device evidence |
| **C. Reuse a verified surviving owner** | After zeroing, re-find the old objects (a heap scan for `PG_MAGIC`, `GN_MAGIC`, `GAA1`) | After a warm reset, the old bytes, magic included, are still in RAM while the allocator considers them free. A scan would re-adopt freed memory. A free-list check does not help, because after a reset the chunk may be allocated again to a different stock object | Rejected |

No option meets "preserve timing, pass regressions, and introduce no unverified assumption". Per the
brief, the leak is documented and an owner decision is required:
- **(i)** accept the bounded leak, which is the current behaviour, with power-cycle guidance for very long
  sessions;
- **(ii)** authorise device evidence for B2 (boot time, check cadence) in a later phase;
- **(iii)** authorise research into a non-time reset signal. One example is the SRC reset-status register.
  A2H did **not** verify its behaviour on this device and does not claim it.

## 5. Pre-existing residual: an early warm reset is not detected

The same detector misses a warm reset when the previous boot's last `alive_ms` is **smaller** than the
new boot's `fw_millis` at its first check. That happens when the device is reset very soon after boot
completes. Emulator model (`tools/warm_reset_model.py`):

| Seeded previous `alive_ms` | First check (virtual) | Result |
|---|---|---|
| `0xf0000000` (long uptime) | 1 962 ms (`fw_millis` 1 931) | Zeroed: reset detected |
| `0x100` (earlier than the new boot's first check) | 1 962 ms | **Not zeroed:** only `alive_ms` is updated. Old heap pointers in `cfw_ram` survive into a fresh heap |

In the model, the stale pages pointer was rejected only because the seed (`0xDEADBEEF`) failed
`pg_valid`. A real stale pointer to a former pages object would still carry `PG_MAGIC` in RAM and would
be accepted. This window has existed since `cfw_ram` was introduced, and A2H does not change it. Its
width depends on boot-time variation on the device, which is unknown. It applies to every CFW heap
owner, not specifically to the Audio Lab. It is reported for the owner and the P1/P2 risk register.

## 6. Gate H8

**PARTIAL.** Ownership is established exactly (E, S). The wrap leaks a bounded, measured set of objects
and leaves no dangling pointer (E), and re-allocation after reopening is correct (E). No safe correction
exists under the constraints, so the leak stands pending an owner decision. A pre-existing early-reset
detection gap is reported.
