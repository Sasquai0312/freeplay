# Internal sample storage map

The outer SDRAM bump and the sample placer are different mechanisms. The bump has no per-block free and was not called by import, delete, playback, or the project load observed here. Samples are placed inside the single boot allocation by a pool cursor.

## Outer bump, unchanged by these operations

| Field | Address | Boot value, and the value after every scenario in this phase |
|---|---|---|
| Arena object | `0x20004d10` | vtable word `0x60076be8` |
| Cursor | `0x20004d14` | `0x81ffee80` |
| Remaining | `0x20004d18` | `0x1180` |
| Allocate | `0x600ab610` | not entered after boot |
| Reset | `0x600ab63c` | not entered after boot |

`cursor + remaining` stayed `0x82000000`.

## The boot sample buffer

The last boot allocation is published into the pool object. After the S0B boot snapshot:

| Pool field | Offset | Boot value | Role established this phase |
|---|---|---|---|
| vtable | `+0x00` | `0x60078240` | not used as a cursor |
| entry array | `+0x04` | `0x804d52b4` | 256 entries, stride `0x38` |
| entry-array end | `+0x08` | `0x804d8ab4` | `0x804d52b4 + 256 * 0x38` |
| buffer base | `+0x0c` | `0x804d900c` | start of the 28,466,804-byte allocation. Unchanged by import, delete, and project load |
| frame capacity | `+0x10` | `0xd92f3a` | `0x1b25e74 >> 1`, the allocation size in int16 samples. Unchanged |
| high-water cursor | `+0x14` | `0x804d900c` at boot | advanced by placed PCM bytes and rewound by tail deletion and by project load |

Live pool object in the boot snapshot: `0x2001b12c`, reached as `project + 0x418`. Project pointer: `word[app + 0x4430]` with app `0x20018c18`. Project name: `project + 0x2c`.

The two DTCM copies of `0x804d900c` at `0x2001b138` and `0x2001b140` are this pool's `+0x0c` and `+0x14` at boot. They are not voice readers.

## Pool entry

Stride `0x38`, from `0x600c9ee0` (`entries + index * 0x38`).

| Offset | Field |
|---|---|
| `+0x00` | `std::vector<int16*>` begin |
| `+0x04` | vector end |
| `+0x0c` | frame count |
| `+0x10` | rate as float32. `0x472c4400` is 44100.0 |
| `+0x14` | name |

A slot is empty when the channel-vector begin equals its end. Import's first free-slot scan is `0x600ccf22`, which calls `0x600c9ee0` and compares those two words.

## Placer `0x600ca5fc`

Callers found by a direct BL scan:

| Call site | Context |
|---|---|
| `0x600ccc0a` | sample import worker. r0 = pool, r1 = slot index |
| `0x600caa16` | project sample install |

Behavior read from the instruction stream and matched to the live cursor:

- The write address starts at pool `+0x0c`.
- If an occupied slot with a lower index exists, the address moves to the end of that sample: `pointer + frames * channels * 2`.
- Remaining room is `pool+0x10 - ((pool+0x14 - pool+0x0c) >> 1)` frames.
- Each channel pointer stored for the new sample is `address + channel * frames * 2`. The store loop is `0x600ca770`. A vector that needs to grow goes through `0x600ca528`.
- On an append, `0x600ca74a` sets pool `+0x14` to the new end.
- If a later occupied slot exists, `0x600ca864` calls the PCM move helper `0x600c9eec`, then `0x600ca882` adds the new byte size to each later channel pointer, and `0x600ca8aa` advances pool `+0x14` by that size.

`0x600c9eec` calls `memcpy` at `0x60150a40`. That helper has two callers: `0x600ca034` (removal) and `0x600ca864` (insert before a later sample). The observed imports and the observed project load only appended or replaced from the base. The insert-before slide was not executed.

## Removal `0x600c9f50`

- If later samples exist, `0x600ca034` slides their PCM down through `0x600c9eec`, and `0x600ca062` adjusts later channel pointers by `-2 * removed_int16_count`.
- Pool `+0x14` is rewound at `0x600c9fda`.
- The removed entry's frame count, rate, and first name byte are cleared (`0x600c9fe6`).

Delete Unused's menu action is `0x600e6bb0`. It calls `0x600db1ac` with r1 = 1, then the workspace path builder `0x600cce38`, then the toast at `0x601043f8` with "Deleting samples" (`0x6007f78c`), then the used-mask update `0x600cd738`. The toast is not the removal. The removal is the pool change and the cursor rewind.

The slide of a middle sample was not executed. The deleted samples in this phase were the tail, so only the rewind-and-clear side of `0x600c9f50` is an observed match.

## Project init

`0x600cd09c` clears the byte at `project + 0x1ec`, calls `0x600cce38` to build the workspace paths, and the sample install path reaches `0x600ca5fc`. `0x600cd090` is the workspace-string entry.

The observed load rewound pool `+0x14` from the previous high water back to `base + new_sample_bytes` and called the placer once with slot 0. The outer bump was not reset. See `PROJECT_LOAD_EXECUTION_TRACE.tsv`.

## What is not an internal allocator

No separate free-list or second bump was found inside the sample buffer. The mechanism is the pool high-water cursor plus adjacency to the previous occupied slot, with a slide path for insertion and deletion when a later slot is occupied. That slide path is in the instruction stream and was not the path this phase executed.
