# Acquisition safety envelope

## Outcome A

Not supported. The bump does not rewind after boot in the runs here, and playback did not modify the one span that was watched. The Audio Lab interval was not run. Import is a writer of that span. A completed project load was not run. Those two gaps are enough to withhold an unrestricted acquisition claim.

## Outcome B

Not supported as an enforceable envelope.

Stopped transport is not the boundary. The pool still held `0x804d900c` after Play was pressed again, and other DTCM copies of that word remained. The voice block was not shown to be the writer, and it was also not shown to drop the pointer.

A restriction that would match the evidence so far would be: no import, no Delete Unused, no project operation, and no sample edit, for the whole analysis, with the channel pointer checked against the boot allocation that contains it. The menu paths that perform import and delete are historically swallowed while Genesis is in `ST_RUN`. That exclusion was not re-run on the session image. Project open reaches a real browser even without Genesis, so "the user will not switch projects" is not a mechanism. The save prompt shows the firmware is prepared to write project state before a load. Until that load is watched, a restricted envelope cannot include "project transitions cannot happen."

## Outcome C

The acquisition claim stays blocked. The missing evidence is:

1. The same span watch, cursor watch, and checksum across one `GA_RUN` that reaches completion, and across a cancel that happens while `GA_RUN` is active. The frozen image is not available, and linking it is not allowed in this phase.
2. A completed File > Open Project of `/Beta` after the save prompt is dismissed, with the cursor and the live span watched.
3. Channel pointers of a second import, to see whether a replacement aliases `0x804d900c` or writes further into the boot allocation.

(1) is not possible until the image is restored. (2) and (3) are possible on the stock image with the harness already used. File-based acquisition is not the next step while (2) is still a concrete experiment. It remains the fallback if a project load rewinds the arena or overwrites a span that Audio Lab is reading.
