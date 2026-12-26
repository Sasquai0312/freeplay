# Runtime ownership assessment

No Genesis runtime state was allocated. No project persistence was added. `sizeof(struct cfw_state)` remains 168. `CFW_RAM_VERSION` remains 17.

## Pool arena

On the candidate boot snapshot, `cfw_app_pool` returned pool `0x2001b12c`.

| Field | Value |
|---|---|
| Sample data start | `0x804d900c` |
| Lowered capacity | 13578042 samples, 27156084 bytes |
| Pool used pointer | `0x804d900c`, empty project |
| Pool end after the capacity cut | `0x81ebee80` |
| Arena magic | `0x41524e41` |
| Arena used | 10680 bytes |
| Arena size | 65536 bytes |
| Arena free | 54856 bytes |
| Streaming reservation above the arena | `0x130000` bytes |

The header start word matches the sample-data start. The used count is 8-byte aligned. No patch-heap header sat at the pool end on this boot. `logs/arena.txt`.

`cfw_state_new` bump-allocates from this arena, 8-byte aligned. A request that does not fit falls back to stock `operator new`. A zero-size request returns the streaming block when the reservation is present. The arena is taken once per boot by lowering the sample-pool capacity. A project load resets the pool used end and does not recreate the arena.

## Ownership

Fill, page, and menu handlers run in the main loop. The audio interrupt already reads steps under `cfw_edit_lock`. Current Euclidean frames are 16, 56, and 96 bytes. Those frames are main-loop costs.

The measured free arena is large enough for temporary event lists. It is boot-lifetime workspace, not project state. Turing state of 100 bytes and a Markov model of 292 bytes still have no qualified persistent home. `cfw_ram` was not assigned to Genesis.

## Stack

The Play+ heap suite remains the stack-margin check. Its result is recorded with the regression suite. This phase did not add a separate stack high-water instrument.

## Unresolved risk

Runtime ownership is unresolved. The arena can be measured, and this boot left 54856 bytes free, but no Genesis workspace was reserved and no allocation-refusal test was added. Persistent generator state remains outside this qualification.
