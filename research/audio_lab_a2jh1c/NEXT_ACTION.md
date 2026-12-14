# Next action

`A2JH1C_NATIVE_FILE_ALLOCATION_NONRETURN_DIAGNOSED`

Stop for owner review.

The nonreturning path is the stock `operator new` failure path. After boot the OOM flag at `0x20004c94` is 1, so a null `_malloc_r` does not take the null epilogue. Control runs a 160-call sequence, waits in `0x600afdf0` until two status bytes are clear, and then executes `b #0x600ad6a0`. `fw_file_open` does not continue. The injected null used to observe this is not heap exhaustion. The branch-to-self is not, on this evidence, a crash, exception, or reset.

One narrower mechanism is available and was not built: refuse `fw_file_open` when `genesis_heap_fits(592)` is 0, and return through the existing failed-read path. That does not change global allocator behavior and does not replace the file reader. The check-to-allocate race would remain nonreturning. Making `operator new` return null would change the flag test or the branch at `0x600ad6a0`. That is an allocator change and is not the mechanism identified here.

The one next action is an owner decision on whether a later offline phase may add that caller-side refusal. This phase does not authorize the edit, an allocator patch, another acquisition-architecture investigation, hardware, flashing, A2J-S1, A2J-B, A2J-C, or P2.
