# Defect reproduction

The historical failure was executed again on the relinked A2J-H1A image, before the correction was linked. The container hash is `02af177b161c4813e0edb4d7a5816abad207048d3c363b4f9167366dc9f8b6e8`, the same image recorded in A2J-H1A.

## Command

```bash
python3 -u research/audio_lab_a2jh1b/tools/repro_baseline.py \
  /tmp/a2jh1b-out/PlayPlus_FreePlay_01.ppf repro
```

The harness restores `/tmp/a2jh1a-vplay/proto.boot.snap`, opens Audio Lab through the menu, sets phrase 64 and sensitivity 55 with the Genesis knobs, and presses Click. That is `cfw_genesis_input` for button 6. Apply is button 3. Back is button 7. The harness does not call `genesis_audio_load`.

Evidence class: actual UI dispatch on the emulator. The card is filled by the emulator `disk_read` hook. That is not USDHC and not a physical card.

Trace: `evidence/repro.json`.

## State trace

Starting point after Click on the reference record: snapshot `GA_DONE`, `prev.valid` 1, event count 7, destination hash 882377695, destination empty, caption `Bottom: Apply`. One open, two reads, two closes, one 592-byte FIL allocation and its free.

The reference events, read from the preview:

| Step | Tick | Note | Velocity | Duration |
|---|---|---|---|---|
| 2 | 960 | 60 | 127 | 240 |
| 4 | 1920 | 60 | 126 | 240 |
| 6 | 2880 | 60 | 126 | 240 |
| 8 | 3840 | 60 | 126 | 240 |
| 10 | 4800 | 60 | 126 | 240 |
| 12 | 5760 | 60 | 126 | 240 |
| 14 | 6720 | 60 | 126 | 240 |

The project tempo float was then set to 110 so the next Click could not reuse the snapshot, and `/AudioLab/source.gar` was removed. Click again.

| After | UI state | `prev.valid` | `n_ev` | Snapshot | Destination hash | Destination | File |
|---|---|---|---|---|---|---|---|
| First Generate | `ST_PREV` (1) | 1 | 7 | `GA_DONE` | 882377695 | empty | open 1, read 2, close 2, FIL 592 freed |
| Failed acquisition | `ST_ERR` (2) | 1 | 7 | `GA_CANCELLED` | 882377695 | empty | open 1, read 0, close 2, FIL 592 freed |
| Bottom | `ST_ERR` (2) | 1 | 7 | `GA_CANCELLED` | 882377695 | empty | no file operation |
| Back | `ST_CFG` (0) | 0 | 0 | `GA_CANCELLED` | 0 | empty | no file operation |

The failed Click showed `ERR`. The seven events were still readable from the preview. Bottom did not write a step. Back is what cleared `prev.valid`, `n_ev`, and the destination hash. `prev.event_count` was still 7 after Back, which is the existing `invalidate` behavior: it clears the flag and the live count, not the stored event words.

This is the defect. A failed acquisition retires the snapshot and does not offer Apply, and it does not write the destination, but the previous preview stays valid until Back.
