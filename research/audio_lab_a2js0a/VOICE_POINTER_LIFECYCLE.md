# Voice pointer lifecycle

The sample voice reader is the object at `instrument + 0xd8` (`INST_READER` in `cfw/targets/playplus-1.3.0/target.h`). `RD_DATA` is `+0x1c`, documented there as the left-channel pointer. `cfw_voice_heads` skips a track unless that word equals `smp->ch[0]`. That is a comparison, not an ownership proof. It does show the firmware treating the two addresses as the same buffer.

## What was disassembled

The 128-frame block around the gain calls:

- `0x60112eae`: `ldr.w r5, [r8]` then `ldrsh.w sl, [r5, r3, lsl #1]`. That is an int16 load at frame `r3` through the pointer `r8` names.
- A second `ldrsh` uses another pointer when the byte at `reader+0x4c` is set. That matches a second channel, not a write.
- `0x60112efa` and `0x60112f30` store halfwords through the cursor loaded from `[lr]`, after `r5` has been replaced. Those stores are the mix buffer, not the sample index.
- The loop count is `0x80` frames, which matches the block size in `docs/FIRMWARE_NOTES.md`.
- `fw_reader_gain` at `0x60112b74` is the gain function the block calls. `cfw_mod_block` runs after it and writes `RD_GAIN` (`+0x68`). It does not write samples.

A second read loop at `0x600cb3d0` also `ldrsh`s through a pair of channel pointers and `strh`s into a different destination. It is another reader. It is not a writer of the source.

## Answers

| Question | Result |
|---|---|
| When is the channel pointer assigned? | The constructor at `0x60113fc8` allocates `0xb0` bytes and stores zero at `+0x1c`. That is initialization, not the note-on binding. The store that copies the pool pointer into a live reader was not isolated |
| Does the voice own or borrow? | It borrows. The bump allocator has no retain count and no per-block free. The voice does not call `0x600ab610` or `0x600ab63c` |
| Does voice processing only read PCM? | In the 128-frame loop, yes. Stores in that window go to the output cursor or to reader fields (`+0x50`, `+0x18`), not to `[sample + frame*2]` |
| Does termination modify or release PCM? | One exit stores a byte at `reader+0x18` (`RD_ACTIVE`). It does not call the arena reset and does not clear `+0x1c` in that window |
| Is there reference counting? | No. The arena is a cursor and a remaining count |
| Can a stopped voice keep the pointer? | The active flag can be cleared without a store to `+0x1c` on the exit that was read. Transport stop is not pointer retirement. The firmware notes say a sample voice ends at its End or when a new note starts on that track, and that Stop does not end it |
| Do release tails keep a reference? | Not separated from the active flag. Not executed |
| Can preview or audition voices stay active? | Not executed. The same reader layout is what the block uses |
| Can several voices share one sample? | `cfw_voice_heads` walks the sample tracks and compares each `RD_DATA` with the same `ch[0]`. More than one track can name one buffer. Each reader examined only loads it |

Read-only playback can sit on the same address as an analysis only if nothing writes or releases that address. The loop above is a reader. That does not make the acquisition safe. The edit lock is what keeps this IRQ out, and Audio Lab does not take it. See `NATIVE_EDIT_LOCK_AUDIT.md`.
