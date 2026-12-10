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
- Start/End: params 10/11 normalized 0..32767 (`PARAM_POS_MAX`); export converts to frame range.

## Consumers proving PCM is real audio

| Consumer | Use |
|---|---|
| `cfw_draw_wave` | Waveform columns from `ch[]` |
| `export.c` `write_wav` | Writes planar `ch[c][frame]` as PCM WAV then `fw_import_files` |
| `mod.c` heads overlay | Playhead vs sample |
| Start/End page | Timing display |

## Invalidation / lifetime

- Empty slot: frames==0 or null channel → `cfw_pool_sample` returns 0.
- Import/`fw_import_files` may allocate/replace buffers — **re-resolve pointers** after any import (A0).
- CFW heap in `cfw_ram` boot-scoped (`slice.h` comments).
- Transport / voice readers (`RD_*`) move playheads — **not** an offline analysis source.
- `fw_audio_out` @ `0x2000281c` is post-mix — **forbidden** as sample PCM.

## Contiguity

Each channel is a contiguous `s16` vector (planar). Stereo = two planes. Export interleaves on write (`CHUNK` 128 frames).
