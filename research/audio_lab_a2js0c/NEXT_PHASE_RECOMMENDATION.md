# Next phase

`A2JS0C_PROJECT_LIFECYCLE_PARTIAL`

Immediate next action: File-based acquisition feasibility research.

## Why this decision

Internal placement and one real project load are now observed on stock firmware.

- Samples live in the boot allocation at `0x804d900c`. The placer is `0x600ca5fc`. The pool high-water cursor is pool `+0x14`.
- A second sample receives the next span. The outer bump is not called.
- Delete Unused removed two tail samples, rewound that cursor by their byte size, and did not wipe the bytes. The next import reused the freed address.
- Open Project, No, then Open on `/Gamma` loaded a project. The name became Gamma01. The log said "Opening project". Slot 0 stayed at `0x804d900c` and the bytes changed from bb_long to gamma. The internal cursor moved backward. The outer cursor stayed `0x81ffee80`.

That is enough to define the acquisition envelope: the snapshot has to be a copy of the bytes. The pointer, the slot, and the outer cursor can all stay put while the PCM is replaced.

It is not enough to call the lifecycle supported. A second load was not run. No voice pointer was held across the load. Genesis was not open, because the frozen image is not available. A stock load does not prove Audio Lab's leave path.

## Why this next action

The load overwrote a live span without resetting the outer arena. File-based acquisition is the research that does not depend on that span remaining valid. It is research only. It does not authorize an implementation, a relink, or hardware.

A frozen-image rebuild would be required before anyone can watch a project load while Genesis is open. That rebuild is a separate authorization, and it is not the next action. The overwrite is already established without it.

A2J-S1 is not the next action. Acquisition still copies from a live pointer in the current image, and this phase showed that pointer can be reused.

## Still blocked

| Blocker | State |
|---|---|
| A2J-S1 implementation | Not authorized |
| A2J-B, A2J-C | Not authorized |
| P2 | BLOCKED |
| Frozen image `74461dbe…` | Not on disk. Not rebuilt |
| PL12, Genesis during a load | Not executed |
| PL10, a second load | Not executed |
| Middle-sample PCM slide | In the instruction stream at `0x600ca034`. Not the path this phase ran |
| Hardware playback, GA_RUN, edit lock during analysis | Not run. The edit lock must not be held across analysis ticks |

No decision here authorizes implementation, linking, packaging, flashing, or a production merge.
