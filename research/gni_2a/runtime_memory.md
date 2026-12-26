# Runtime memory ownership

No memory was reserved and no persistent generator state was added.

## Scratch RAM

`cfw_ram` is the 256-byte DTCM window `0x20002700..0x20002800`. `sizeof(struct cfw_state)` is 168. 88 bytes remain in the window. `CFW_RAM_VERSION` is 17. The window is not initialized at boot. `cfw_ram_check` owns the first use after a reboot or a layout change.

`cfw_ui_ram` is the separate 1024-byte window at `0x20002300`. `sizeof(struct cfw_ui)` is 88. That window also holds the crash record at its end. It is UI state, not generator state.

The remaining 88 bytes of `cfw_ram` are not enough for a Turing state of 100 bytes and a Markov model of 292 bytes. This phase does not assign those 88 bytes to Genesis.

## Transient workspace

The supported boot-time allocator is `cfw_state_new`. On the Play+ it bump-allocates from the top 64 KiB of the sample pool, `CFW_POOL_ARENA`. The pages state is one such allocation. `sizeof(struct pg)` is 836. Streaming reserves a separate block above that arena. If the arena cannot take a block, the call falls back to stock `operator new`.

That arena lasts for one boot. It is a possible workspace for event lists and temporary generator state. It is not project persistence. This phase does not measure the arena's live occupancy, because no boot was instrumented for the arena header. The allocation path itself is the existing upstream mechanism.

Stack frames on the current Fill path are small: `cfw_fillx_run` 96 bytes, `euclid_track` 56, `cfw_euclid_hit` 16. Genesis objects compiled for Thumb show larger frames: melody 584, transform 552, arpeggiator 248, Turing 184. Those frames are main-loop costs, not audio-interrupt costs, if the generators stay on the Fill path. They have not been linked into FreePlay.

The Play+ stock heap grows up through DTCM toward the stack. `vdev_heap.py` treats about 61 KiB as the observed span and requires 12 KiB left. A generator must not take that heap for a large permanent block.

Fill, pad, and menu handlers run in the main loop. The audio interrupt already reads steps under `cfw_edit_lock`. Future generator work should stay out of that interrupt. No concurrent generator invocation is supported by the current Fill path: one Fill apply runs at a time.

## Project persistence

`mod_save` is 2376 bytes, one file per project. Its layout is fixed by static asserts used by the tests. FreePlay also keeps `cfwSettings`, `cfwColors`, and `cfwCC` beside the project. Save copies stock files; FreePlay writes its own files next to them.

A learned Markov model or a Turing register would be project state. Putting either into `mod_save` changes the save layout. Putting either into a new sidecar file is a new serialization path. Neither was added.

## Suitable later mechanisms

| Need | Existing mechanism | Limit |
|---|---|---|
| One boot of temporary state | `cfw_state_new` pool arena | Boot lifetime. Occupancy not measured here. |
| Small checked state | `cfw_ram` | 88 bytes left. Version must change if the struct changes. |
| Project state | `mod_save` or a sidecar file | Layout or new file format. Not changed here. |
| Undo snapshot | stock Fill undo | All-off undo does not restore the all-off pattern. |

No unverified RAM address was reserved.
