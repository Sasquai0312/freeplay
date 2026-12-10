# Sample subsystem map

## Summary

The stock Play+ sample pool already exposes **decoded planar int16 PCM** to FreePlay through `cfw_pool_sample`. That is the same read-only path the Slice waveform preview and Slice → To Folder exporters use. It is the safest verified access route for an offline Audio Lab.

## Organization

| Item | Location | Notes |
|---|---|---|
| Project / sample manager | menu ctx `MENU_CTX_PROJ` (`0x04`) | `target.h` |
| Sample pool object | `project + PROJ_POOL` (`0x418`) | |
| Entries | `pool + POOL_ENTRIES` (`0x04`), 255 slots × `0x38` | `POOL_SLOTS` 255 |
| Folder index table | `pool + POOL_META` (`0x08`) | |
| Channel vectors | entry `ENT_CH_BEGIN`/`ENT_CH_END` | `std::vector<s16*>` planar |
| Frame count | `ENT_FRAMES` (`0x0c`) | |
| Sample rate | `ENT_RATE` (`0x10`) float Hz | |
| Name | `ENT_NAME` (`0x14`) | |
| Step → sample | step param `PARAM_SAMPLE` (9) | pool index |

## Access routes

### A. Existing decoded PCM buffers — VERIFIED

`cfw_pool_sample` / `cfw_sample_get` fill:

```c
struct sample {
    const s16 *ch[2];
    u32 channels, frames;
    float rate;
    const char *name;
};
```

Evidence: `cfw/src/sliceview.c` lines 75–90; `cfw/src/slice.h` 162–170. Callers: waveform draw, Start/End page, `export.c` `write_wav`, `mod.c` playhead overlay.

Ownership: buffers are stock pool memory. FreePlay must treat them as **read-only**. Invalid when the pool slot is empty (`frames==0` or null channel pointer). Lifetime follows the loaded project / pool; heap CFW pointers are boot-scoped (`slice.h` CFW RAM comment).

### B. Native sample subsystem functions — PARTIAL

Verified CFW-facing helpers: pool lookup, step sample selection (`cfw_steps_sample`), slice apply, import (`fw_import_files`, `fw_pool_add_folder`). No separate public “get PCM” beyond the pool entry vectors. Playback reader fields (`RD_DATA`, `RD_POS`, `RD_START`/`RD_END` in `target.h`) are for the sounding voice in the audio path (`mod.c`). Useful for live visualization; **not** a stable offline analysis source while transport may move the playhead.

### C. Bounded SD WAV reads — PARTIAL

Stock/CFW already open card files with `fw_file_open` / `fw_file_read` / `fw_file_close` (`symbols.ld`: `0x600aa8d1` / `0x600aa921` / `0x600aa895`). `export.c` writes 16-bit PCM WAVs and reimports them via `fw_import_files`. CFW itself does **not** decode WAV; stock import does.

No `f_lseek` (or equivalent) appears in the CFW Play+ symbol set, so random-access bounded WAV reads from the card are not established — sequential reads only unless a seek API is later verified. Card latency, USB-storage remount, and path resolution for pool vs `/Samples/...` remain risks.

Prefer route A when the sample is already loaded. Route C is a fallback research path, not the A1 default.

### D. Intermediate representation — UNSUPPORTED as a primary path

No compact analysis IR (onset list, pitch track) exists in firmware today. Genesis `gen_event` is the **output** IR after analysis, not an audio intermediate.

## Slicer and start/end

- Equal or hand-placed slice cuts write `PARAM_SAMPLE_START` / `PARAM_SAMPLE_END` (0..32767 normalized).
- Export re-reads pool PCM by frame range `[f0, f0+n)`.
- Analysis should honor the **selected region** (full sample or start/end) the same way export does.

## Sample rates / formats observed in CFW usage

| Property | Verified usage |
|---|---|
| Bit depth in pool | int16 planar |
| Channels | 1 or 2 (`cfw_pool_sample` rejects other counts) |
| Rate | float Hz on entry; export falls back to 44100 if `rate <= 0` |
| Max pool slots | 255 |

Host fixtures additionally exercised 22050 / 44100 / 48000 mono and stereo WAV → mono downmix.

## Safest viable read-only mechanism

**Route A:** resolve the source step’s `PARAM_SAMPLE` index (or an explicit pool index), call `cfw_sample_get`, analyze `ch[]` within `[start_frame, end_frame)` derived from start/end params, never write pool memory, never call import/replace during Analyze/Preview.

Do **not** analyze `fw_audio_out` (post-master DMA mix at `0x2000281c`): it is multi-track and post-FX, not a single sample. Do **not** run heavy analysis inside `cfw_reader_gain` / audio IRQ paths (`docs/DEVELOPING.md`: quick only; no FS; no alloc). Re-resolve pool pointers after any stock import that may reallocate sample memory.

## Invalidation rules (from existing CFW comments)

- CFW heap pointers in `cfw_ram` are valid for one boot only.
- Pool entries become empty when frames are 0 or channel pointers are null.
- USB storage / remount can disturb the card; analysis should refuse to run if USB storage mode is active (future A1 check via existing USB state if present).
