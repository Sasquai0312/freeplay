# Check-to-allocation race

The preflight does not close this window.

`genesis_audio_load` calls `genesis_heap_fits(592)` and, when that returns 1, calls `fw_file_open` on the next instructions. `fw_file_open` still calls `operator new(592)`. If the chunk disappears after the check, `_malloc_r` can return null. A2J-H1C showed what happens then: the post-boot flag at `0x20004c94` is 1, the null epilogue is not taken, and execution reaches `b #0x600ad6a0`. `fw_file_open` does not return, so the A2J-H1B `invalidate` does not run.

This phase did not repeat that nonreturning experiment. The call order is the corrected disassembly. The failure after a null return is the A2J-H1C trace. Nothing masks the branch, forces `operator new` to return null, or patches the allocator.

The race remains open.
