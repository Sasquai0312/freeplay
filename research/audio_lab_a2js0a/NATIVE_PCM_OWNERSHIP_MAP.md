# Native PCM ownership map

The sample frames are not the DTCM session and they are not the DTCM nano-malloc heap. A2E measured the DTCM free list dropping by 356 bytes across 369 `operator new` calls while importing six WAVs (`60588` to `60232`). One rhythm fixture alone is 88,200 frames of int16, 176,400 bytes. Those frames cannot come from that heap. A2E read the channel pointers in SDRAM (`0x80xxxxxx`).

## The SDRAM arena

Static, stock image. Capstone 5.0.7, Thumb, from a trusted start address.

| Piece | Address | What it does |
|---|---|---|
| Bump allocate | `0x600ab610` | `(arena, size) -> pointer`. Reads the cursor at `arena+4` and the remaining count at `arena+8`. Returns NULL if remaining is below the request. Rounds the request up to a multiple of 4. Returns the old cursor and advances it. |
| Remaining | `0x600ab638` | Returns `arena+8`. |
| Reset | `0x600ab63c` | Stores cursor `0x80000000` and remaining `0x02000000` (32 MiB). |
| Boot call of reset | `0x600ad756` | The only direct `bl` to the reset. |
| Arena object | `0x20004d10` | Vtable word `0x60076be8`. Cursor at `0x20004d14`. Remaining at `0x20004d18`. |
| Vtable slot | `0x60076be8` | Holds `0x600ab611`, the Thumb address of the bump allocate. |

The boot path that names the object is in the same function as the reset call. `r7` is the literal `0x20004d80`. `r7 - 0xe4 + 0x74` is `0x20004d10`. The snapshot check below matches that layout: cursor equals `0x80000000 + (0x02000000 - remaining)`.

There is no per-block free in this allocator. Nothing in `0x600ab604` through `0x600ab646` subtracts from the cursor except the reset, which sets it back to the base. A full scan of direct `bl` / `b.w` immediates found one edge to `0x600ab63c`. The Thumb address `0x600ab63d` does not appear as a literal, so it is not a vtable slot. A computed indirect call is not excluded by that scan. It was not found.

`operator new` (`0x600ad664`) and `operator delete` (`0x600aab6c` to `free` at `0x601509ec`) are the DTCM heap. `vector<short>::_M_realloc_insert` at `0x600d10b0` uses that heap (`lsl #1`, then `operator new`, then sized delete `0x601546d8`). That is a different object from the 32 MiB arena. The string at `0x60076d60` is `vector::_M_realloc_insert`.

## Lifecycle rows

| Step | Function | Provenance | Context | Authority | Confidence |
|---|---|---|---|---|---|
| SDRAM buffer allocation | `0x600ab610` | Cursor at `0x20004d14`, base `0x80000000` | Thread, whoever holds the arena and calls the vtable | This function advances the cursor. It does not record a owner or a size for later free | Static. The connecting call from `fw_import_files` was not the instruction isolated. The address arithmetic on existing snapshots matches this arena |
| Pool entry initialization | `cfw_pool_sample` reads entry stride `0x38`, vector at `+0` | Project `+0x418`, entries at pool `+4` | Thread | The entry stores pointers. It is not the arena | Verified source for the reader. The store that fills the vector during import was not isolated |
| Channel pointer assignment | Pool entry `+0` vector of `s16 *` | The pointer value is what `begin` copies | Thread, import | The entry names the buffer. The arena does not | Static layout. A2E and A2J-A2 observed `0x80xxxxxx` values below the snapshot cursor |
| Voice pointer acquisition | Reader at `instrument + 0xd8`, `RD_DATA` at `+0x1c` | Compared with `smp->ch[0]` in `cfw_voice_heads` | Audio IRQ once sounding | Borrow. See the voice note | Source for the comparison. The note-on store into `+0x1c` was not isolated |
| Voice playback | `0x60112eae` loop, 128 frames (`movs r2, #0x80`) | `ldrsh` from the pointer at `[r8]`, index `lsl #1` | Audio IRQ, eDMA path into this block. Gain call `0x60112b74` from `0x60112e3e` and `0x60113126` | Read of PCM. Writes go to the output cursor in `[lr]`, after `r5` has been reloaded from that cursor | Static. One loop, not every instruction in the image |
| Voice completion | `strb` to `reader+0x18` at `0x60112f44` on one exit | `RD_ACTIVE` is `+0x18` | Audio IRQ | Clears a flag on that exit. Does not store `+0x1c` in that window | Static, one exit |
| Sample deletion | Menu action `0x600e6bb0` shows "Deleting samples" and calls `0x600cce38` | Paths under `workspace`. A2G saw pool entries removed | Thread, menu. Swallowed while `ST_RUN` | Removes entries. No edge from this function to `0x600ab63c` | Static plus A2G emulator for the entry removal. Cursor not recorded in that run |
| Sample replacement | `fw_import_files` `0x600ccea0` | New bump allocation if the arena is used | Thread, menu | A new region, not an overwrite of the old cursor, if the bump is the allocator | The import body calls `operator new` for small objects (`0x14`, `0x400`). The large-frame call is the vtable bump, not a direct `bl` in the import head |
| Destructive sample editing | No store into the indexed sample pointer in the voice loop | — | — | Not identified | Not a proof that no other function stores |
| Project teardown | Not executed | — | — | The reset function's only direct caller is boot | NOT_TESTED |
| Release or reuse | No per-block free | Reuse would require the cursor to move backward | — | Not present in the allocator | Static. Snapshots do not show a rewind. They also do not show a delete |

Pointer aliasing between the voice and the pool entry is a shared address. It is not, by itself, a concurrent writer. The voice loop that was disassembled loads samples and writes a different buffer.
