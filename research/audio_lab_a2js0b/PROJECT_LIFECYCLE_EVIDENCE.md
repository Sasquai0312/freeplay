# Project lifecycle evidence

The open path exists in the stock image. String `Open Project` is at `0x6007fae8`, loaded from `0x600ea01c`.

On the card, `/Projects/Beta` is a copy of an older emulator `/workspace` (25 files, 6,611,711 bytes). Boot does not load it. The open project at the snapshot is the firmware's own `/workspace`, and the pool is empty until import.

## What ran

Menu, File, then the Open Project row. The screen listed `/..` and `/Beta` and drew "Do you want to save the current project?". The choices in the image next to that string are `No` and `Save As`. Turning the encoder and pressing Enter left the same prompt up. A later line drew `Save`. The load did not proceed.

While that dialog was up, the cursor stayed `0x81ffee80`, remaining stayed `0x1180`, and slot 0 still pointed at `0x804d900c`.

## What did not run

The firmware never replaced the open project. There is no observation of a project load resetting the arena, rewriting the span, or keeping a stale pool pointer across a load.

The missing step is a dismiss of that save prompt that the firmware accepts, then Enter on `/Beta`, with the cursor watch and the span watch still armed. Driving the prompt by poking allocator state was not done.

UI interception from Genesis is not this result. The session image was not running. A2G's panel exclusion remains a historical result for `ST_RUN`.

Project invalidation stays mandatory for the single-visit snapshot contract. This run does not supply it.
