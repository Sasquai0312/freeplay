# Project lifecycle audit

Stock Play+ 1.3.0, disposable card, boot snapshot from A2J-S0B. Commands are in `EVIDENCE_INDEX.md`. Times below are America/Phoenix.

The runs that produced the tables finished between 4:47 PM and 5:01 PM on 13 December 2026.

## How a PCM span is chosen

Import selects the first pool slot whose channel-vector begin equals its end, then `0x600ca5fc` writes the sample at the internal cursor.

Observed:

| Import | Slot | Pointer | Bytes | Internal cursor after | Outer cursor |
|---|---|---|---|---|---|
| bb_long, 1500 frames | 0 | `0x804d900c` | 3000 | `0x804d9bc4` | `0x81ffee80` |
| cc_new, 400 frames | 1 | `0x804d9bc4` | 800 | `0x804da204` | `0x81ffee80` |
| cc_new, second copy | 2 | `0x804d9ee4` | 800 | `0x804da204` | `0x81ffee80` |

The second sample got its own span, directly after the first. It did not overwrite bb_long. bb_long's hash stayed `2f6e1596bd5ded49dbadd6a3744f8f5be82eea660e2c09edeab51c06a369557e`. The outer cursor did not move. The internal cursor did.

The file browser lists `/Samples` alphabetically. With `aa_short.wav`, `bb_long.wav`, `cc_new.wav`, and `probe.wav` present, browser index 1 is bb_long, index 2 is cc_new, and index 3 is probe. The on-card directory order is not the browser order.

One Load Wav gesture created one pool entry the first time and two entries on the later two gestures. Both copies hashed to the source file and occupied adjacent spans. This phase did not isolate which UI edge fired the second placer call. Both copies are real pool entries, not a display duplicate.

## Delete of an actual unused sample

Before Delete Unused the pool held bb_long plus two cc_new tails. After it, only slot 0 remained. The toast "Deleting samples" was drawn, and the pool change is separate from the toast.

| | Internal cursor | Slot 1 and 2 | bb_long hash | PCM stores |
|---|---|---|---|---|
| Before | `0x804da204` | present | `2f6e1596…` | |
| After | `0x804d9bc4` | gone | `2f6e1596…` | 0 |

The cursor moved back by 1,600 bytes, the size of the two deleted tails. Nothing stored into the sample buffer during the delete, so the freed bytes were not erased. The next import, probe, was placed at `0x804d9bc4`, the address the deleted cc_new had used. That is reuse of the reclaimed tail. bb_long was not relocated.

The deleted slots were the tail. The instruction path that slides a later sample down (`0x600ca034`) was not executed. Slot 0 remained. This phase did not read the pattern's sample index, so it does not say whether slot 0 was kept because the pattern references it or because Delete Unused keeps the first occupied slot. It does say an unused tail sample was removed from the pool and its address was given to a later import.

## The project load

A project with no imported sample opens the browser without the save question. After bb_long is imported, File > Open Project draws "Do you want to save the current project?" with Yes on the upper key beside the screen (button 0) and No on the lower key (button 3).

Button 3 clears that question and leaves the browser open. The right soft key (button 9) is Open when a project row is highlighted. Button 0 does not activate Open. Highlighting `/Gamma` and pressing Open produced:

| | Before | After |
|---|---|---|
| Project name at `project+0x2c` | Project | Gamma01 |
| Screen title | Project | Gamma01 |
| Log text | save question | "Opening project" |
| Slot 0 | bb_long, 1500 frames, `0x804d900c` | gamma, 800 frames, `0x804d900c` |
| Hash of the named span | `2f6e1596…` (3000 bytes) | `a0aa500f…` (1600 bytes) |
| Internal cursor | `0x804d9bc4` | `0x804d964c` (base + 1600) |
| Outer cursor | `0x81ffee80` | `0x81ffee80` |
| Bump allocate / reset | none | none |
| Placer | | one call, `0x600ca5fc`, slot 0 |

Gamma's WAV is the 800-frame `aa_short` payload, under the name gamma. The hash matches that payload. The pointer value did not change. The bytes did. The internal cursor moved backward. The outer cursor did not.

Writes during the load: 576 CPU bytes and 1,024 host SD bytes, totaling the new 1,600-byte span. The watch covered 16,384 bytes from the base. No write past the new span was counted. The old tail, bytes 1600 through 2999, was not hashed after the pool stopped naming it.

A second successful load was not run. New Project, attempted while the save question was still up, did not change the pool.

## Playback

Starting Play and running the host audio callback for 316 blocks stored nothing into the sample buffer. The named hashes were unchanged. The emulator invokes that callback with `call_fn`, so the processor does not enter an IRQ. This is not a hardware playback result, and it does not say a voice pointer survived the later project load. No voice was active during the load.

DTCM words that hold the channel pointer, including `0x200402cc` and `0x200403d8`, were not shown to be `RD_DATA`. The channel vector itself also holds the pointer. A stored copy is not an active reader.

## What the outer cursor cannot say

Across import, delete, playback, and the Gamma load, the outer cursor stayed `0x81ffee80` and the remaining capacity stayed `0x1180`. During that same interval the internal cursor advanced, rewound, and the bytes at `0x804d900c` changed from bb_long to gamma. A stable outer cursor is not a stable sample.
