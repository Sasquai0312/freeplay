# PCM access validity

`genesis_audio_step` loads PCM only while the phase is `GA_RUN`. Before each chunk it calls `same_source`, which compares the stored channel pointers, the channel count, and the frame count with the pool entry. It does not compare bytes. A writer that kept the same pointer would pass.

## What the current code checks

| Requirement | Where it is checked | What still depends on native behavior |
|---|---|---|
| Channel pointer present | `begin` requires a readable sample; `same_source` requires the same pointers | A non-NULL pointer in the `0x80xxxxxx` range is not a proof the arena still attributes that range to the selected slot |
| Frame count | `limit` is the minimum of the pool frame count and `step_frames * steps` | The pool count must still describe the mapped buffer |
| Channel layout | mono uses `ch0`; stereo copies one chunk into the session buffer first | The second pointer must stay the pair that was captured |
| Frame index | `pos` stays below `limit`; a chunk is at most 256 frames and at most `limit - pos` | The index is safe only if those frames are still mapped int16s |
| Address calculation | `ch0[pos + i]` is pointer plus frame times two | Overflow of the pointer plus the index was not separately proved. The chunk cap and the limit bound the index relative to the captured count |
| Buffer extent | the bump hands out an aligned span and then forgets it | Nothing at read time checks that `pointer + frames*2*channels` is still inside the consumed region and still belongs to this slot |
| Sample format | the load is int16 | The voice loop uses `ldrsh` with `lsl #1`, which matches int16. A different encoding in the same slot was not tested |
| Stability across ticks | `same_source` between chunks | Content can change without a pointer change. The voice loop that was read does not store through the sample pointer. Other functions were not excluded |

An address inside `0x80000000` through `0x82000000` means the arena could have returned it. It does not mean the selected sample still owns it. The snapshots in hand leave the cursor at `0x81ffee80`, so a pointer below that cursor is inside the consumed region. Consumed is not the same as still assigned to the slot.

Cancellation stores `GA_CANCELLED` and does not clear `ch0` or `ch1`. Later ticks do not load, because the load is gated on `GA_RUN`. The stored pointers are retired only as values that must not be used. This phase does not clear them, and it does not free anything.
