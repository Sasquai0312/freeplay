# Next phase

Primary decision:

`A2JS0_NATIVE_ACQUISITION_LIFETIME_BLOCKED`

Immediate next phase:

Targeted native PCM ownership research.

## Why this decision

The snapshot contract, the lifecycle, the session classification, the publication boundary, and the Generate / Regenerate / Apply split are specified. That is enough to reject `A2JS0_RESEARCH_BLOCKED` and `A2JS0_RESEARCH_PARTIAL`. It is not enough to say the acquisition contract is supported.

`genesis_audio_step` loads `ch0` and `ch1` on the main thread while `GA_RUN`. `cfw_voice_heads` compares the sample reader's `RD_DATA` (`instrument + 0xd8`, offset `0x1c`) with the pool entry's left channel, so a sounding voice can name the same SDRAM frames. `genesis_audio_step` does not take `cfw_edit_lock`, so that IRQ is not held off during the load. The function that releases those frames was not traced. A mapped address is not an unchanged buffer, and a stored pointer is not proof the block is still allocated.

The `ST_RUN` input swallow stops stock menu import, delete, and project UI from running on the pad, button, knob, and encoder hooks during analysis. That is a smaller envelope. It does not answer release, and it does not answer a store from the voice path or from any path that is not those hooks. Until release and stores are closed, implementation of the snapshot would publish `vel[]` from a read this research does not consider safe.

`A2JS0_ACQUISITION_CONSISTENCY_BLOCKED` would fit if the frames were already shown to stay mapped and the open question were only byte stability. The mapping itself is the open question. Consistency stays open inside the same gap: the next phase has to say whether anything stores into those frames, not only whether anything frees them. A result that only says "not freed" does not authorize A2J-S1.

## Why this next phase, and not the others

A2J-S1 snapshot implementation waits on that ownership result. Writing the publication flag on top of the current load would record a transcription whose acquisition is still blocked.

Allocator concurrency research is a different object. The session chunk is DTCM. The frames are SDRAM. Empty malloc locks and vectors 116, 128, and 129 still block a device allocation claim. They do not identify the owner of the sample frames. A2J-D0 already separated those edges.

Reset and initialization research still bounds whether a session pointer survives a warm reset. It does not say whether the sample block can be freed during a live `GA_RUN`.

Project lifecycle research is required before the project-invalidation row can be implemented. It is not the acquisition-lifetime dependency. A load that never happens still leaves the voice alias in place during a normal analysis. Do that research when a snapshot implementation needs the project row, and not before the read itself is safe.

Controlled executable capacity recovery is not indicated. The margin is 204 bytes, the snapshot fits in the existing session, and no new image was measured over the ceiling.

## What the ownership phase has to answer

One stock-image question, with no new hook and no PCM dereference:

Can the block named by the pool channel pointer be freed or written between `genesis_audio_begin`'s copy and the last load in `genesis_audio_step`, given that `ST_RUN` already swallows the stock input hooks, and given that a voice may hold `RD_DATA` on that same address?

The phase should name the free site or show it cannot run in that window, and name a store or show the stock sample path only reads. Either a free or a store keeps the acquisition blocker. Neither, with the IRQ window included, is the first result that could support a later A2J-S1.

## Blockers the snapshot decision does not close

| Blocker | Relation to acquisition |
|---|---|
| Audio Lab session allocation concurrency | DTCM session chunk. Independent of the SDRAM frames |
| Native allocator access from interrupt context | Same DTCM question. The audio IRQ matters here as a sample reader, not as a malloc caller |
| Empty native allocator locks | Unchanged. Not a PCM-lifetime proof |
| Vectors 116, 128, and 129 | Still the over-approximate allocator edges. Not a sample-buffer owner |
| Early warm reset | Can leave a stale session pointer. Reset must invalidate snapshot state. Does not free the frames during a live run |
| Persistent pointer initialization | The session pointer in `cfw_ram`. Unsafe across a boot that did not clear the heap |
| Heap reset ordering | DTCM heap. Not the SDRAM pool |
| Millis rollover | Treated as reset. Orphans the session. Not a frame free during `GA_RUN` |
| Long-uptime allocation leakage | Unchanged. Not this read |
| Physical Audio Lab allocation | Still untested. P1B-R was a diagnostic image |
| Playback coexistence | This is the acquisition dependency. The voice alias is why |
| P2 readiness | BLOCKED. Unchanged |

No decision in this phase authorizes implementation or hardware testing. A2J-B and A2J-C stay unauthorized. P2 stays blocked.
