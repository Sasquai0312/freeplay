# GNI-0 Audio Lab and CAP2B overlap

Read-only comparison. Neither Audio Lab nor any CAP2B track was modified, merged, or closed.

## Audio Lab baseline used

Preserved research on `cursor/audio-lab-a2jh5a-acceptance-gap-closure-3a35` (`0091111`), including A0's sample-subsystem map and the H5A closeout. H5A decision remains `A2JH5A_INTEGRATED_OFFLINE_ACCEPTANCE_PARTIAL`. That decision is unchanged by this audit.

A0 recorded that FreePlay already exposed decoded pool PCM, and that this was the safer offline read path. That observation was made on the older FreePlay line.

## USB audio recording

1.0.2 `usbaudio.c` records the computer's audio input to `/Samples/USB Takes/Take NN.wav` and then imports that folder into the pool. The Play+ already had USB audio; FreePlay adds meters, computer input mixed to the outputs, and this record-to-sample path. The audio half runs in the audio interrupt.

Overlap with Audio Lab: both want a captured waveform in the pool. They are not the same function. USB recording creates a new sample from the computer. Audio Lab analyses a sample that is already on a track and proposes notes. A later Audio Lab could analyse a USB take after it is in the pool. It should not implement a second USB recorder.

Conflict: recording, pool import, and analysis must not run as one uninterruptible action. The H5A residuals on storage completion remain deferred. They were not re-tested here.

## Sample streaming

`stream.c` keeps only the head of a long sample in the pool and reads the rest from the card. The pool entry still reports the full length. Streaming state occupies `CFW_STREAM_RESERVE` (0x130000 bytes on the Play+) above the 64 KiB arena.

Overlap: Audio Lab analysis that assumes the whole decoded sample is resident will be wrong for a streamed sample. A0's route A reads pool PCM. For a streamed sample, that PCM is only the resident head unless the reader path is used.

Reusable mechanism: the stream reader and the workspace copy are upstream property. Audio Lab should call a bounded read, not copy the streamer.

## Sample-pool management

Upstream pool UI (`pool.c`) redraws the stock pool browser. It does not replace the pool object. FreePlay lowers pool capacity once per boot to reserve the arena and the stream block. If the pool is already too full, state falls back to the stock heap.

Conflict with Audio Lab: the H4/H5 line used a checked allocator and a session allocation. On 1.0.2 the same pool is also the home of FreePlay state and of streamed heads. A pool read must tolerate a lower capacity and must not assume the pre-1.0 free space. Ownership of `cfw_pool_sample` and of any new reader needs a fresh map on 1.0.2 addresses. The 0.2h addresses do not apply.

## Redesigned Slicer

The 1.0 Slicer stores cuts per track, auditions slices on the pads, and writes steps only on PLACE. Engines are One Shot and Slice. The 0.1 Slice menu was removed.

Overlap: a future sample-to-pattern tool could propose slice points. The Slicer already owns cut editing and pattern placement. Audio Lab onset maps are a different output: notes and timing, not necessarily slice cuts. If Audio Lab ever writes slices, it should feed the Slicer cut list or PLACE, not a second slicer.

## Native MIDI and synth arpeggiators

`midifx.c` arpeggiates held MIDI notes, and Play+ synth notes, in the audio callback. Modes are Up, Down, Up-Down, and Random. Settings are stored per MIDI channel and per synth in `mod_save`.

This overlaps the real-time interpretation of "arpeggiator". It does not overlap the offline Genesis Arp lab, which writes a pattern. See the portability matrix. No Audio Lab dependency on the arp was found.

## Memory and reader ownership

| Owner on 1.0.2 | What it owns |
|---|---|
| Stock pool | Sample entries, resident PCM, capacity after FreePlay lowers it |
| FreePlay arena | Boot state for pages, MIDI FX, USB audio, and similar |
| `stream.c` | Rings, trig starts, and card reads for long samples |
| `cfw_reader_gain` hook | Per-block gain, modulation, and silence for a streamed block with no frames |
| USB audio state | Recording and input mix, allocated from the arena |
| Audio Lab H4 session | Its own snapshot and allocation rules on the frozen Genesis image |

A 1.0.2 Audio Lab must not take the arena, the stream reserve, or the reader hook without a new ownership review. H5A did not qualify those 1.0.2 owners.

## CAP2B

No file, branch, tag, commit message, or research directory named CAP2B was found in this repository's local and remote refs, in the upstream 1.0.2 tree, or in the available agent stores. GitHub code search for `CAP2B` in this repository returned no hits.

CAP2B comparison status: `INSUFFICIENT_EVIDENCE`. There is no CAP2B artifact here to compare with upstream. This audit does not invent a CAP2B scope.

## Duplication to avoid

- A second USB recorder.
- A second sample streamer.
- A second pool browser.
- A second slicer.
- A second real-time arp for the modes MIDI FX already plays.
- Reuse of 0.2h pool and reader addresses on a 1.0.2 image.

## What remains independent

Audio Lab analysis, its acceptance residuals, and H5A stay on their own branches. GNI-0 does not authorize Audio Lab work on 1.0.2.
