# SDRAM release and reuse

## Allocator

`0x600ab610` is a bump. It never returns a block to the cursor. Exhaustion returns NULL. Alignment is 4 bytes. The region is `0x80000000` for `0x02000000` bytes.

`0x600ab63c` is the rewind. It has one direct caller, `0x600ad756`, on the boot path that builds the object at `0x20004d10`.

## Snapshot check

Existing emulator snapshots, read as compressed DTCM only. The sample bytes were not read.

Command: unpickle the snapshot, decompress the region at `0x20000000`, and read the three words at `0x20004d10`.

| Snapshot | Cursor `0x20004d14` | Remaining `0x20004d18` | Vtable `0x20004d10` |
|---|---|---|---|
| `a2ja_session.ppf.a2h.boot.snap` (23 s) | `0x81ffee80` | `0x1180` | `0x60076be8` |
| `a2ja_session.ppf.a2h.imported.snap` (132.56 s) | `0x81ffee80` | `0x1180` | `0x60076be8` |

`0x80000000 + (0x02000000 - 0x1180) = 0x81ffee80`. The invariant holds. Thirty-two snapshot files under `/tmp` that contain this DTCM region all have this same pair. None shows the cursor moving backward or the remaining count growing.

The two named snaps do not record a delete or a new import between them. They confirm the object layout. They do not show the cursor moving at import time. The channel pointer `0x80ac2f7c` from the A2J-A2 `identity_aba` run sits below this cursor, which is where a bump allocation would have landed. That is consistency, not a trace of the allocating instruction.

`0x1180` bytes are left in every one of these snapshots. A later sample larger than that would be refused by the bump if this is the allocator it uses. That refusal was not executed.

## Delete Unused

A2G drove Menu, Samples, Delete Unused Samples with the Audio Lab session already cancelled. Pool entries 1 through 12 were removed. The session did not read PCM. The SDRAM cursor was not recorded. The menu function `0x600e6bb0` does not call `0x600ab63c`. Removing an entry without rewinding the cursor leaves the old bytes mapped and hands the next allocation a higher address. That matches the A2J-A2 observation that a re-import moved `0x80ac2f7c` to `0x80ae043c` and did not reuse the old pointer. It does not prove the old range was unmapped, and it does not prove a later bootless rewind cannot exist.

## Reuse

Reuse of an old sample address requires the cursor to move backward onto it, or a different writer to store into it. The allocator has no free-list. The only rewind found is the boot reset. No snapshot in hand shows that rewind after boot.

## What is still missing

A trace that reads `0x20004d14` and `0x20004d18` before and after one import, one Delete Unused, one playback, and one project load, without reading the bytes at the cursor. If the cursor moves backward, the lifetime claim falls. If it only moves forward, individual release is not how this arena works.
