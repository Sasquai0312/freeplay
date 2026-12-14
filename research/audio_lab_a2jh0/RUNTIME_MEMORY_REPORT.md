# A2J-H0 runtime memory

The categories are separate. The 592-byte `FIL` request is a heap allocation inside `fw_file_open` when that call runs. It is not executable span.

## Session

`genesis_audio_get` encodes the size as an immediate.

| Image | Immediate | Bytes |
|---|---|---:|
| H0 | `mov.w r1, #0x4E8` | 1,256 |
| H1, H2, H3 | `mov.w r1, #0x54` | 84 |

The 84-byte object is `magic`, `pos`, `limit`, `step_frames`, `src`, `phase`, `steps`, `pad`, and `vel[64]`. `pos` and `limit` remain because the existing "Analyzing" renderer reads them. They are zero unless a later design fills them. The 1,024-byte streaming buffer, `alr_state`, `ev[4]`, and the channel pointers are not in this object. 1,256 − 84 = 1,172 bytes of that allocation are absent.

The UI still holds a pointer. Destination hash, preview, and the recovery flag stay in `genesis_ui`. The compact session was not laid over those fields.

A hybrid design can drop the 1,256-byte allocation down to this 84-byte object and still have a place for the grid the preview reads. Removing the streaming buffer does not remove the grid, the phrase length, or the binding scalars. Those are the 84 bytes.

## File wrapper and heap

H2 and H3 place a 112-byte (`0x70`) wrapper on the stack inside the inlined loader, not in the session and not in extension BSS. If the guarded open were reached, `fw_file_open` would still request 592 bytes from the heap. The measurement images return before that call. The 592-byte request remains a property of the firmware function.

No second streaming buffer was added.

## Stack

Prologue allocations from the linked objects. These are frame setups, not a measured high-water mark.

| Image | `genesis_audio_begin` |
|---|---|
| H2 | `sub sp, #0xc8` (200 bytes), plus the saved registers. That frame holds the 112-byte wrapper and the 80-byte record. |
| H3 | `sub.w sp, sp, #0x294` (660 bytes). That frame holds the wrapper and the 532-byte event buffer. |

H1 begin is 8 bytes and has no record buffer.

## Record sizes

| Record | Bytes on the wire | Persistent copy |
|---|---:|---|
| Rhythm grid | 80 | The 64 velocities land in the session. The header is stack-only. |
| Event list | 20 plus 8 per event, maximum 532 | The measurement model does not copy the events into the session. It validates them on the stack. |

## Alignment

Span padding is 70 bytes on H0, 68 on H1, 67 on H2, and 65 on H3. It is included in the spans. The 84-byte session matches the sum of its fields, so this layout did not add a tail pad.
