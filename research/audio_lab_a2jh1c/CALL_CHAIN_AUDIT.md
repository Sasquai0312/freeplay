# Call-chain audit

Each address was read from the stock Play+ 1.3.0 image and from the reproduced A2J-H1B image. The 16 bytes at each address match. Evidence: `evidence/address_audit.json`, `evidence/disassembly.json`.

| Name | Address | First instruction | Role |
|---|---|---|---|
| `fw_file_open` | `0x600aa8d0` | `push {r4, r5, r6, lr}` | Opens the caller-owned wrapper |
| `operator new` thunk | `0x600aab64` | `b.w #0x600ad664` | The only target of the 592-byte call |
| `operator new` | `0x600ad664` | `push {r4, r5, r6, r7, lr}` | Moves the size to r1, calls `_malloc_r` |
| Previously observed allocation caller | `0x600ad670` | `cbz r0, #0x600ad676` | The instruction after `bl _malloc_r`, inside `operator new` |
| `fw_file_read` | `0x600aa920` | `push {r4, r5, lr}` | Calls `f_read` at `0x600be90c`. Does not allocate |
| `fw_file_close` | `0x600aa894` | `push {r3, r4, r5, lr}` | Calls `f_close`, then frees a non-null FIL |
| Sized delete | `0x601546d8` | `b.w #0x600aab6c` | The 592-byte free thunk |

`0x600ad670` is not a caller in `fw_file_open`. It is the link register of the `_malloc_r` call at `0x600ad66c`. The UI injection in this phase recorded that same link register for the 592-byte skip.

## `fw_file_open`

Static, stock image:

1. `0x600aa8da` calls `fw_file_close`. Its return site `0x600aa8de` is the open-time close.
2. `0x600aa8de` loads r0 with `0x250` (592).
3. `0x600aa8e2` calls the thunk `0x600aab64`. The continuation is `0x600aa8e6`.
4. `0x600aa8ea` stores the returned pointer and the path at wrapper+0x68 and wrapper+0x6c.
5. `0x600aa8ee` calls `f_open` (`0x600be558`). A nonzero result closes again (`0x600aa912`, return site `0x600aa916`) and returns 0. Success returns 1.

The wrapper is caller-owned. `a2jh1_read_rhythm` passes a 0x70-byte stack buffer. The 592-byte FIL is allocated inside `fw_file_open`. There is no parameter that supplies a preallocated FIL.

## `fw_file_close`

`0x600aa8a2` is `cbz` on the FIL pointer. A null pointer skips sized delete. The free, when it runs, is `operator delete(fil, 0x250)` through `0x601546d8`.

## OOM flag

The null path at `0x600ad676` loads the byte at `0x20004c94`. The stock image contains that address as a literal only at `0x600ad6a4` and `0x600ad8dc`. The only store found is initialization: `mov.w r2, #1` / `strb r2, [r3]` at `0x600ad7f6` through `0x600ad7fc`. Nothing in the stock image clears the flag.

On the booted A2J-H1B snapshot the byte was 1. That measurement is from the emulator after snapshot restore, before the injected call.
