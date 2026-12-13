# A2J recommendation

No A2J implementation was started. C2-A was not modified.

## Carry into A2J safety closure

1. Keep the leave tick as the lifecycle boundary. It already cancels `GA_RUN` on the C2-A patch, and it is the site that had to clear the diagnostic arm. Confirm that cancel still runs when `wmode` leaves Genesis, including when Back during `ST_RUN` is swallowed and the later stock leave happens from `ST_CFG`.

2. Decide what a leftover `GA_DONE` session means on the next visit. `genesis_audio_cancel` changes only `GA_RUN`. `generate_audio` will consume a surviving `GA_DONE` and will not call `same_source`. Stamp the session with the visit, or clear a finished-but-unconsumed phase at the leave tick, before any preview is built from it.

3. Keep source-to-preview binding explicit. Enter already clears `prev.valid` when `lit` was 0. The audio session pointer is not cleared there. A2J should state which of those two is the preview source after a leave, and should re-check the sample if a previous session is allowed to survive.

4. Treat destination staleness as a visit check, not only a mid-run check. `same_source` runs inside `genesis_audio_step`. It does not run on the `GA_DONE` consume path.

5. Measure warm reset before relying on the pages pointer. `cfw_ram_check` zeros `cfw_ram` when the layout mismatches or `fw_millis` goes backwards, which drops `cfw_ram.pages`. `slice.h` says heap pointers in `cfw_ram` are valid within one boot. `screen.c` says a warm reset keeps the cached screen copy. A2J should record whether a warm reset rewinds `fw_millis`. This phase did not.

6. Account for millis rollover. `now < alive_ms` takes the zero path and drops the UI pointer without calling `genesis_audio_cancel`. The next enter allocates a new zeroed object. The old session is abandoned. A2J should decide whether that abandon is acceptable or whether the check should cancel a `GA_RUN` session before the pointer is cleared.

## Out of scope for that closure

Do not patch the allocator. Do not change the diagnostic image as part of A2J. Do not treat the hardware line `n13 f57036 L55272Y` as Audio Lab heap availability. Do not start P2 from this recommendation.
