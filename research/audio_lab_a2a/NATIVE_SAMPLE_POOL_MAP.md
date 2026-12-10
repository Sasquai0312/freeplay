# Native sample pool map (Play+ 1.3.0)

## Pool organization

| Item | Offset / symbol | Evidence |
|---|---|---|
| Project object | menu ctx `MENU_CTX_PROJ` `0x04` | `target.h` |
| Sample pool | `project + PROJ_POOL` `0x418` | `target.h`; `vdev_export.py` `pool_of` |
| Entries pointer | `pool + POOL_ENTRIES` `0x04` | |
| Entry stride | `POOL_ENTRY_SIZE` `0x38` | |
| Slots | `POOL_SLOTS` 255 | |
| Folder meta | `pool + POOL_META` `0x08` | |

## Entry fields

| Field | Offset | Meaning |
|---|---|---|
| `ENT_CH_BEGIN` | `0x00` | `std::vector<s16*>` begin — planar channel buffers |
| `ENT_CH_END` | `0x04` | vector end |
| `ENT_FRAMES` | `0x0c` | frame count |
| `ENT_RATE` | `0x10` | `float` Hz |
| `ENT_NAME` | `0x14` | NUL-terminated name |

## Access API (FreePlay)

```c
// cfw/src/sliceview.c
int cfw_pool_sample(void *pool, u32 idx, struct sample *out);
int cfw_sample_get(void *ctx, u32 idx, struct sample *out); // via PROJ_POOL
```

`struct sample` (`slice.h`): `const s16 *ch[2]; u32 channels, frames; float rate; const char *name;`

Validation inside `cfw_pool_sample`: idx &lt; 255; channel count 1..2; frames≠0; `b[0]` non-null.

## Selection

- Step param `PARAM_SAMPLE` (9) = pool index (`target.h`).
- `cfw_steps_sample` resolves first selected sample-track step’s pool sample.
- Start/End: params 10/11 normalized 0..32767 (`PARAM_POS_MAX`).

Frame mapping used by slicer/export/Start–End UI:

```c
frame = (u32)(((u64)pos * smp->frames) >> 15); /* pos in 0..32767 */
```

Export last-slice end uses `PARAM_POS_MAX + 1` so the shift can reach `frames` (`export.c`). Start/End UI may allow End < Start (reverse playback display) — analysis should still treat the ordered region explicitly.

## Consumers proving PCM is real audio

| Consumer | Use |
|---|---|
| `cfw_draw_wave` | Waveform columns from `ch[]` (`smp->ch[ch][f]`) |
| `export.c` `write_wav` | Writes planar `ch[c][frame]` as PCM WAV then `fw_import_files` |
| `mod.c` / `RD_DATA` | Live voice left pointer equals `smp->ch[0]` for that reader — same buffer, not a second copy |
| Start/End page | Timing display |
| `vdev_export.py` | When PPF+unicorn available: stock-load then byte-compare pool PCM to source slices |

`RD_POS` / `RD_START` / `RD_END` are playhead cursors into that buffer — useful for viz, **not** a stable offline analysis cursor while transport runs.

## Invalidation / lifetime

- Empty slot: frames==0 or null channel → `cfw_pool_sample` returns 0.
- Import/`fw_import_files` may allocate/replace buffers — **re-resolve pointers** after any import (A0).
- CFW heap in `cfw_ram` boot-scoped (`slice.h` comments).
- Transport / voice readers (`RD_*`) move playheads — **not** an offline analysis source.
- `fw_audio_out` @ `0x2000281c` is post-mix — **forbidden** as sample PCM.
- Step param writes use `cfw_edit_lock` (audio IRQ off while depth &gt; 0). Analyze must not run under that path’s assumptions as a writer; heavy DSP stays on the UI/`cfw_app_update` path (`docs/DEVELOPING.md`: no FS/alloc in audio IRQ).

## Contiguity

Each channel is a contiguous `s16` vector (planar). Stereo = two planes. Export interleaves on write (`CHUNK` 128 frames).
