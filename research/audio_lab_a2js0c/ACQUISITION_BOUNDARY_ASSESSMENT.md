# Acquisition boundary assessment

Architecture B stays the approved shape: an analysis snapshot must hold its own bytes. This phase says why a live pointer is not that snapshot, and why the edit lock is the wrong tool.

## What can change a sample without moving the outer cursor

| Operation | Main thread | Outer bump | Internal cursor | Pointer value | Bytes |
|---|---|---|---|---|---|
| Import of a new tail sample | yes, ipsr 0 | not called | advances | new address | new bytes, previous sample's hash unchanged |
| Delete Unused of a tail sample | yes | not called | rewinds by the freed size | removed from the pool | no store into the buffer. The address is free for the next import |
| Import after that delete | yes | not called | advances from the rewound cursor | reused address | new payload at the old address |
| Project load of Gamma | yes | not called | rewound to base + new size | same `0x804d900c` | bb_long replaced by gamma |
| Playback of the named span | host callback, ipsr 0 | not called | unchanged | unchanged | unchanged in this emulator |

An operation can replace PCM without changing the slot index, the pointer word, or the outer cursor. The Gamma load did that. The hash was taken only while the pool still named the span: bb_long's 3,000 bytes before the load, gamma's 1,600 bytes after it.

## What the Genesis input boundary does and does not cover

| Mutation | Classification |
|---|---|
| Import, delete, and project load on the stock image | Main-thread UI. They run when the menu path runs. They are not audio-callback writes |
| Playback of a named span | Read, in this emulator. Not evidence that every native operation is safe beside analysis |
| Project load while Genesis is the input owner | Unresolved on this image. Prior phases describe an input swallow. This phase did not execute Genesis |
| A load that has already been confirmed | Not stopped by the outer cursor, and not stopped by the pointer still reading `0x804d900c` |
| Edit lock (`cfw_edit_lock`, depth `0x2001daf4`) | Masks the audio render IRQ only. It does not stop the main-thread placer. It was not taken. Holding it across analysis ticks would silence render for the whole analysis and would still not protect the sample bytes from a main-thread load |
| Interrupt masking | Not changed. The observed writers are main-thread stores and host SD reads. Masking the render IRQ does not cover them |

The existing input boundary can keep the Open Project menu from starting only while that boundary is actually swallowing input. That condition was not re-run. Even when the menu is swallowed, a snapshot that keeps the native pointer still aliases whatever the next load or the next reuse writes at that address.

## Envelope this evidence supports

Copy the PCM bytes at acquisition. Do not treat the pool pointer, the slot index, or the outer cursor as a substitute for those bytes. Do not take the edit lock across analysis ticks. Do not add interrupt masking for this purpose.

A stock project load is enough to show that a later native load invalidates a retained span. It is not enough to show that Audio Lab's own leave and cancel paths are safe, because those paths were not on this image.

Native voice playback and sample-storage mutation are different. Playback left the span alone. The load did not.
