# Next phase

Primary decision: `A2JS0A_NATIVE_OWNERSHIP_PARTIAL`

Immediate next action: targeted acquisition mechanism validation.

## Why this decision

The sample frames live in a 32 MiB bump at `0x80000000`, object `0x20004d10`, allocate `0x600ab610`, reset `0x600ab63c`. The reset's only direct caller is the boot site `0x600ad756`. Existing snapshots match the cursor invariant and do not show a rewind. The 128-frame voice block reads those frames and writes a different buffer. The edit lock silences that reader and does not protect the bytes against the main thread.

That is a real mechanism. It is not a closed acquisition proof. Content stability is one disassembled loop. Project load was not executed. The PO scenarios were not run. `A2JS0A_NATIVE_ACQUISITION_MECHANISM_SUPPORTED` and `A2JS0A_RESTRICTED_ACQUISITION_SUPPORTED` would overclaim those gaps. `A2JS0A_NATIVE_OWNERSHIP_BLOCKED` would ignore the allocator that was found. File-based research is the fallback if validation fails, not the step to take while the bump experiment is still possible.

## The experiment

On the existing emulator, without a firmware rebuild and without reading sample bytes:

1. Read `0x20004d14` and `0x20004d18` before and after one import, one Delete Unused, one playback start, one playback end, and one project load.
2. A pass on lifetime is a cursor that only moves forward, and a remaining count that only shrinks, except at boot.
3. Put a write watch on the span of the selected sample for one analysis that overlaps native playback. A store is a content failure. A quiet watch is one run, not a universal proof.
4. Do not dereference a pointer after the cursor has moved backward onto it.
5. Do not inject a fake retain.
6. Do not take the edit lock.
7. If the project-open gesture still does not exist, that row stays NOT_TESTED and the lifetime claim stays limited to the events that did run.

## What stays blocked

- A2J-S1 implementation.
- A2J-B, A2J-C, and P2.
- Any claim that PCM content is stable.
- Any claim that a project load cannot rewind the arena.
- Apply 257/258 with the missing fixture, and the decision not to treat historical 263/263 or 49/49 as new results.
- Snapshot scenarios, physical allocation, the DTCM allocator concurrency questions, empty malloc locks, vectors 116, 128, and 129, warm reset, and millis wrap.

Stopping condition A is the one that applies: the mechanism is identified and the remaining validation is the cursor trace and the write watch. Condition B is not met, because those two observations are possible on the emulator once a project-open gesture is available for the load row.
