# A2J-B recommendation

Decision for this phase: `A2JA_SESSION_LIFECYCLE_PARTIAL`

A2J-B is not ready to begin. The owner should review this partial result first. This phase does not implement A2J-B or A2J-C.

## What A2J-A established

Leaving Genesis, at the demonstrated leave tick, now retires a finished-but-unconsumed analysis and drops the pending preview without allocating or freeing. Generate consumes `GA_DONE` only when the slot, length, sensitivity, pool tuple, and tempo formula still match. Apply’s existing preflight is unchanged. The diagnostic disposition remains `P1BR_LIFECYCLE_CORRECTION_OFFLINE_VALIDATED`. Retire that temporary diagnostic from active development unless later research needs more physical measurements. No diagnostic package was built here.

## What is still open

These are not resolved by A2J-A:

- Allocator interrupt and concurrency safety.
- Early warm-reset safety. `cfw_ram_check` can zero `cfw_ram` and drop `cfw_ram.pages` when the layout mismatches or `fw_millis` goes backwards.
- Persistent pointer validity across reset. The session is retained on purpose inside one boot. A reset that drops the pages pointer abandons that object without a free.
- Millis-rollover behavior. A backwards `fw_millis` comparison can drop the UI pointer without `genesis_audio_cancel`.
- Long-uptime allocation leakage.
- Complete native source lifetime beyond the tested transitions. In-place PCM and an ABA recreation that keeps the same pointers, channel count, and frame count are still invisible. SL4 applied a preview after one PCM word was xored.
- Project transitions that do not pass the leave tick (SL5 `BLOCKED`). The session is not keyed by a project id.
- Physical Audio Lab allocation.
- Audio playback coexistence.
- P2 readiness. P2 stays blocked.

## Dependencies for a later phase

A2J-B’s reset and pointer work sits on a session this phase chose to keep. A warm reset or a millis wrap must not treat a surviving `GA_DONE` as valid, and it must not free the object with an unverified deallocator. The leave tick is not a substitute for those paths: it only runs when `wmode` is no longer Genesis.

A later source-lifetime phase, not A2J-B’s allocator work, would have to add a verified project-load observation before anyone claims a project switch invalidates analysis. No such hook was added here.

Usability cost already taken: a new visit analyzes again, even for the same sample, length, and sensitivity. Changing slot, length, or sensitivity inside the visit also analyzes again. A preview that is still on screen in the same visit can still be applied.
