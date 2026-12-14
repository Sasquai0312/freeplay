# Correction

The installer that writes `generate_audio` into the prototype worktree now retires the preview on the failed-acquisition return. The editable source is `research/audio_lab_a2jh1/tools/apply_candidate.py`. The worktree `genesis_ui.c` is a build product.

## Change

```c
if (!a || a->phase != GA_DONE) {
    /* The snapshot was retired above. invalidate drops the preview,
     * its event count, and the destination binding. State is already
     * ST_ERR, so this does not return the UI to configuration. */
    invalidate(g);
    g->st = ST_ERR;
    return GEN_AUDIO_STARTED;
}
```

Previously this branch was `return GEN_AUDIO_STARTED` with no preview update.

## What the call clears

| Field | After a failed acquisition |
|---|---|
| `prev.valid` | 0 |
| `n_ev` | 0 |
| `applied` | 0 |
| `confirm_replace` | 0 |
| `page` | 0 |
| `dest_fp_hash` | 0 |
| UI state | `ST_ERR` |
| `events[]` | left as stored |
| `prev.event_count` and the rest of the preview header | left as stored |
| Snapshot phase | unchanged by this call; already retired by `genesis_audio_load` or `genesis_audio_retire` |
| `recovery` | unchanged |
| Native pattern | unchanged |

Event storage is not wiped. Bottom, the Apply preflight, and the Apply caption all require `prev.valid` and a live event count, or `confirm_replace` while the state is `ST_CONFIRM`. Those are clear, and the state is `ST_ERR`, so the stored words are not eligible. Zeroing them would not change a consumer.

## What was not changed

GAR1, the file reader, the host exporter, event construction, regeneration, destination hashing, native Apply, the recovery lock, session allocation, the 592-byte FIL request, `operator new`, and interrupt masking. `genesis_audio.c` and `snapshot_load.c` hashes are the A2J-H1 hashes.

## Linked result

Corrected relink, after the installer edit:

```bash
C2A_KEEP_PPF=1 STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf \
  G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh1/tools/a2jh1_build.sh \
  /tmp/a2jh1b-fix-wt /tmp/a2jh1b-fix-out
```

Finished `2026-12-14T04:28:35Z` (9:28 PM America/Phoenix, December 13, 2026).

The link map records one new call: `generate_audio` at `0x6019c492` calls `invalidate` at `0x6019acb5`. The next instructions store `ST_ERR` (2) at offset 4 of the UI object and return 1 (`GEN_AUDIO_STARTED`).

`generate_audio` grew from 340 bytes to 348 bytes. Its prologue is the same two pushes as the baseline. There is no added `sub sp`. No other section changed size. Sections that follow `generate_audio` moved by 8 bytes. `hash_dest` is still 128 bytes. `genesis_audio_load` is still 468 bytes. `genesis_audio_get` still requests 84 bytes.
