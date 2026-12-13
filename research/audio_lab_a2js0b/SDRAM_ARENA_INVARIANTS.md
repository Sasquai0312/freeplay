# SDRAM arena invariants

Object `0x20004d10`. Cursor `0x20004d14`. Remaining `0x20004d18`. Base `0x80000000`. Capacity `0x02000000`. Exclusive end `0x82000000`.

At every completed boot alloc and at every post-boot scenario boundary:

- The cursor was inside `[0x80000000, 0x82000000]`.
- Remaining did not exceed `0x02000000`.
- The cursor was 4-byte aligned.
- `cursor + remaining == 0x82000000`.
- No new bump allocation overlapped an older one. Each alloc consumes the cursor forward.
- No cursor store moved backward.

## Boot, emulated milliseconds

One reset at 32 ms, arena `0x20004d10`, thread context. The cursor word was 0. The reset store at `0x600ab642` then wrote `0x80000000`.

One earlier store at `0x60030392` wrote 0. That instruction is a startup zeroing loop (`str r0, [r1, r3]` with `r0` clear). It clears the arena object before the reset. It is not a rewind of a live buffer.

Fifty-eight allocations followed, all with `ipsr` 0. Fifty-eight of the cursor stores are the bump `strd` at `0x600ab620`. There is no direct `bl` to `0x600ab610`. The calls are `blx` through the vtable. The last one, at 1901 ms, from `0x600c9ecd`, requests `28466804` bytes (`0x1b25e74`) and receives `0x804d900c`. The cursor ends at `0x81ffee80` with `0x1180` bytes left. `0x804d900c + 0x1b25e74 = 0x81ffee80`.

That final cursor and remaining pair is the same pair A2J-S0A read from older snapshots. On this card the pair is produced by boot, before any sample import.

## After boot

Import, Delete Unused, a second import, playback, and the Open Project dialog left the cursor at `0x81ffee80` and the remaining count at `0x1180`. No reset ran. No allocation ran.

The selected sample does not get its own bump call. Its channel pointer is `0x804d900c`, the base of the large boot allocation. Later imports in this run also did not move the cursor. Their channel pointers were not captured, so aliasing inside that allocation is not ruled out.
