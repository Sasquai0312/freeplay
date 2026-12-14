# Vectors 116, 128, and 129

The active table is at `0x60030000` (VTOR read from the booted image). Slot `n` is exception `n`. IRQ number is `n - 16`. Thumb entries below have the low bit set.

| Exception | IRQ | Handler | First-level indirect sites |
|---|---|---|---|
| 116 | 100 | `0x600b1169` | `0x600b1182`, and `_raise_r` at `0x601517a2` |
| 128 | 112 | `0x600c61c5` | `0x600c253c`, `0x600c256e`, `0x600c25aa` |
| 129 | 113 | `0x600c61b1` | the same three sites |

`_raise_r` has no signal table in the emulator (`0x20001630` was not written in the A2H runs this phase relies on). That site is not the open question. The open site in vector 116 is `blx r3` at `0x600b1182`, where r3 comes from `[[0x200064c0]+0xc]`. The holder is written at `0x600b11a2` when GPIO2 (exception 98, handler `0x600ae37d`) arms GPT1 with the word at `0x20005df0`. No literal store to that word exists. In every scenario of this phase the three words `0x200064c0`, `0x20005df0`, and `0x20005df4` stayed 0. That shows the callable was not armed here. It does not show the device never arms it, and it does not name the target.

The structural walk of handler `0x600b1168` has no exact edge to `_malloc_r`, `operator new`, or `_free_r`. The over-approximate witness is `0x600b1182` → `0x6011a410` → `operator new`. That witness is a candidate, not a pinned callee. Classification: unresolved indirect reachability.

Vectors 128 and 129 share the USB class layer. The first-level targets are exact (`0x600c5c85`, `0x600c1df5`, and 11 literals at the endpoint site). The downstream class layer is not. The over-approximate witness is `0x600c253c` → `0x600c44f6` → `0x600ac310` → `operator new`. About 100 further field sites in `0x600bfc34`–`0x600c75fa` remain, including the virtual call at `0x600c65a8`. Exact edges from the handlers to the allocator: none. Classification: unresolved indirect reachability. This phase did not call those handlers.

Stock code enables IRQ 113 while sending MIDI (A2H: ISER3 bit `0x20000`). The emulator does not raise that interrupt. Enabling the line is not the same as an allocating callback.

No exact interrupt edge to the allocator was found in the preserved A2H/A2I inventory, and this phase did not add one. The three vectors stay open.
