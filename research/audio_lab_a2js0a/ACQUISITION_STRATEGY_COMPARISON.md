# Acquisition strategy comparison

None of these is adopted. A2J-S1 is not authorized.

## A. Existing native buffer retention

The bump at `0x600ab610` keeps every returned span mapped until `0x600ab63c` runs. The only direct caller of that reset is boot. There is no retain count. A live pointer stays inside the consumed region for as long as nothing rewinds the cursor.

That is a lifetime mechanism for the interval from the first read through the last read, if the cursor does not move backward during `GA_RUN`. It is not a content lock. A reader in the audio interrupt can share the address. A writer that stored through the same pointer would not move the cursor and would not fail `same_source`.

Status: the mechanism is identified. The rewind-during-analysis case and the writer case are not executed. This is the strategy worth validating. It is not yet a guarantee.

## B. Verified execution ordering

While the Genesis view is `ST_RUN`, the panel returns before stock import, delete, and the other swallowed inputs. A2G showed import and Delete Unused running only after the session was cancelled. `same_source` drops the run if the pool tuple changes between chunks. Generate and Apply do not load PCM. Cancel does not publish a partial result.

That ordering excludes the panel paths that were tested. It does not exclude the audio interrupt, a project load that never enters the panel, or a writer that keeps the pointers. Absence from an old trace is not exclusion.

Status: necessary, already present, not sufficient.

## C. Restricted acquisition

Stopped transport, inactive voices, and blocked project transitions would be a smaller window. They are enforceable only if the program can observe them.

Transport stop is not voice retirement. The firmware notes say Stop does not end a sample voice, and the completion path that was read clears `RD_ACTIVE` without clearing `RD_DATA`. "Inactive" would have to mean every reader at `instrument + 0xd8` has `RD_DATA` not equal to the selected channel, across the sample tracks, including audition. That test was not written and was not run. Project transitions cannot be blocked by a check that has never seen a project load. A user instruction to stay on one project is not a mechanism.

Status: not adequate on the evidence in hand. The voice-active test could be part of the validation experiment. It is not a strategy that is already true.

## D. Existing synchronization

The edit lock masks NVIC interrupt 0 for the depth of the hold. That silences the sample reader. It does not stop the main thread from replacing or editing a buffer, and the main thread is the one that would hold the lock. Holding it across cooperative ticks would drop audio for the whole analysis. A hold inside one chunk does not cover the gaps between chunks. Nesting is real and was not measured for duration.

Status: not useful for the acquisition interval. Do not acquire it from Audio Lab.

## E. File-based acquisition

Recorded in A2E as an unused fallback. Assessed in `FILE_BASED_ACQUISITION_FEASIBILITY.md`. It avoids the native pointer. It does not inherit the sample the user hears if a destructive edit never reached the file. It is a different architecture, not a patch on the bump.

Status: not the next step. It becomes the next research phase only if the cursor experiment shows a rewind or a writer.

## Order

Validate A together with the ordering already in B. Do not implement C or D. Keep E as the fallback research path.
