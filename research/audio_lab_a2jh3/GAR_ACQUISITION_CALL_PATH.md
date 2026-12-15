# A2J-H3 GAR1 acquisition call path (hybrid A2J-H1)

Documents the current hybrid device path that reads one 80-byte GAR1 record plus a 1-byte trailing check. Source of truth is the research tree; `apply_candidate.py` copies it into a worktree as `cfw/src/`.

## Source and link path

| Role | Path |
|---|---|
| Session / load / retire | `research/audio_lab_a2jh1/src/genesis_audio.c` |
| Session layout | `research/audio_lab_a2jh1/src/genesis_audio.h` |
| Native open/read/close + checker | `research/audio_lab_a2jh1/src/snapshot_load.c` |
| Apply into CFW worktree | `research/audio_lab_a2jh1/tools/apply_candidate.py` → `cfw/src/genesis_audio.{c,h}`, `cfw/src/snapshot_load.c`, plus `snapshot_load.c` on the Play+ target source list |
| Emulator harness | `research/audio_lab_a2jh1/tools/a2jh1_emu.py` |
| Lifecycle evidence | `research/audio_lab_a2jh1/SNAPSHOT_LIFECYCLE_VALIDATION.md` |
| Failure / FIL free | `research/audio_lab_a2jh1/FAILURE_AND_CLEANUP_REPORT.md` |
| Blockers (DMA still open) | `research/audio_lab_a2jh1/REMAINING_DEPLOYMENT_BLOCKERS.md` |
| Linked symbols (prototype image) | `research/audio_lab_a2jh1/evidence/emu_rows.json` |
| Inlined call sites (H1E) | `research/audio_lab_a2jh1e/CHECK_TO_ALLOCATION_INTERVAL.md` |

Linked prototype symbols (from `emu_rows.json`):

| Symbol | Address |
|---|---|
| `genesis_heap_fits` | `0x6019a74c` |
| `genesis_audio_get` | `0x6019a7b4` |
| `genesis_audio_retire` | `0x6019a800` |
| `genesis_audio_load` | `0x6019a8a8` |
| `genesis_audio_begin` | `0x6019aa7c` |
| `genesis_audio_event_word` | `0x6019ab22` |

`a2jh1_read_rhythm` is compiled into the same translation unit / inlined into `genesis_audio_load` in the measured image (`RESOURCE_MEASUREMENTS.md`: load is 468 bytes with file calls inlined). Observed inlined sites from H1E:

| Site | Address | Note |
|---|---|---|
| `mov.w r0, #0x250` + `bl genesis_heap_fits` | `0x6019a904` / `0x6019a908` | ret `0x6019a90c` |
| `bl fw_file_open` | `0x6019a916` | path `/AudioLab/source.gar`, mode 1 |
| Stock `fw_file_open` | `0x600aa8d0` | unchanged stock |
| Stock `fw_file_read` | `0x600aa920` | unchanged stock |
| Stock `fw_file_close` | `0x600aa894` | unchanged stock |

## Exact acquisition sequence

Order below is the **source order** in `genesis_audio_load` → `a2jh1_read_rhythm`. (Some narrative docs say “check then close”; the code **closes, then checks**.)

### A. `genesis_audio_load` (`genesis_audio.c`)

1. **Guard** — reject null / bad magic → `GA_ERR_READ`.
2. **Retire** — `genesis_audio_retire(a)`: phase `GA_CANCELLED`, clear steps/pad/bpm/pos/limit/velocities. Prior snapshot cannot survive a failed reload.
3. **Request bounds** — `steps` 1..64, `bpm_x10` 200..4000, `sens_pct` ≤ 100; else return current phase (`GA_CANCELLED`).
4. **Acquire** — `a2jh1_read_rhythm(vel, &got_bpm, &got_steps, &got_sens)`. On 0, return phase (`GA_CANCELLED`); no publish.
5. **Identity match** — require `got_steps == steps`, `got_bpm == bpm_x10`, `got_sens == sens_pct`. Else `GA_ERR_CHANGED` and return (grid still empty from retire).
6. **Publish** — copy `vel[]`, set `steps`, `pad` (sensitivity), `bpm_x10`, `src = 0`, `pos = limit = 80` (`RHYTHM_POS`), `phase = GA_DONE`.

`genesis_audio_begin` converts float BPM/sensitivity to tenths/percent, then calls `genesis_audio_load`.

### B. `a2jh1_read_rhythm` (`snapshot_load.c`)

Constants: `FIL_PAYLOAD = 0x250` (592), `RHYTHM_BYTES = 80`, `GAR_PATH = "/AudioLab/source.gar"`, mode `FA_READ = 0x01`.

1. Zero a **stack** wrapper `u8 fil[0x70]` (aligned 4).
2. Stack record `u8 rec[80]` and `u8 extra`.
3. **`genesis_heap_fits(FIL_PAYLOAD)`** — if 0, return 0 (no open). Does not make the later `operator new` atomic (H1E).
4. **`fw_file_open(fil, GAR_PATH, 0x01)`** — if 0, return 0. Internally: close-null, `operator new(0x250)`, `f_open`.
5. **`fw_file_read(fil, rec, 80)`** — require return `== 80`. Else `fw_file_close` and return 0 (truncation).
6. **`fw_file_read(fil, &extra, 1)`** — require return `== 0` (EOF). Any nonzero (including 1) → close and return 0 (trailing byte / longer file).
7. **`fw_file_close(fil)`** — require return `== 1`. Else return 0 (FIL still freed on the HJ12 injection path when `f_close` returned 9).
8. **`a2jh1_check_rhythm(rec, 80, …)`** — magic `GAR1`, version 1, length/sens/flags/tempo/velocity/tail/FNV-1a. On accept, fills out-params; return 1. On reject, return 0.

Publish into the session happens only in step A.6, after B returns 1 and the identity match passes.

### C. What is not on this path

- No PCM / `alr_process` / cooperative `genesis_audio_step` fill.
- No seek; two sequential reads then close.
- No native sample pointer; session is velocities only (84-byte session object).
- Destination is a **stack** 80-byte slot, not a DMA-proven buffer (`FAILURE_AND_CLEANUP_REPORT.md`, `RESOURCE_MEASUREMENTS.md`).
- Emulator replaces `disk_read` at `0x600bbcd0`; stock USDHC wait is not executed (same F0A limitation).

## Resource shape on this path

| Object | Size / location |
|---|---|
| Session (`struct genesis_audio`) | 84 bytes, heap via `fw_malloc_r` after `genesis_heap_fits` in `genesis_audio_get` |
| File wrapper | 0x70 on `a2jh1_read_rhythm` stack |
| Record buffer | 80 bytes on that stack |
| Native FIL | 592 bytes DTCM via `operator new` inside open; freed by close |
| Streaming buffer | **None** (removed vs PCM design) |

## Differences: historical PCM 1024-byte streaming vs current 80-byte GAR1

| Dimension | A2J-F0A PCM streaming (historical) | A2J-H1 GAR1 hybrid (current) |
|---|---|---|
| Artifact | WAV (`/Samples/…`) | GAR1 (`/AudioLab/source.gar`) |
| Payload | PCM16 frames, ≤ **1024** bytes/read | Fixed **80** bytes + **1**-byte EOF probe |
| Reads per acquisition | Many (header + chunked data) | Exactly two (`80`, then `1`) |
| Engine | `alr_process` on device | Host exporter; device only checks/stores grid |
| Session buffer | `buf[GA_CHUNK*2]` (1024) | No PCM buffer; `vel[64]` |
| Publish unit | After full declared data length | After close + checker + request match |
| Stepping | Cooperative multi-tick reader design | One-shot synchronous load; `genesis_audio_step` does not read |
| FIL | Same 592-byte `operator new` | Same 592-byte `operator new` |
| Wrapper | 0x70, proposed session/static | 0x70 stack local for the one-shot call |
| Completion evidence | F0A static wait; emulator hook for bytes | Same dependency; H1 still lists physical DMA open |
| Trailing data | Implicit via declared length / short read | Explicit second read must return 0 |

Shared native dependencies that H3 must not forget:

- `fw_file_open` / `read` / `close` at `0x600aa8d0` / `0x600aa920` / `0x600aa894`
- 592-byte FIL allocation and close-time free
- Emulator `disk_read` hook vs unproven physical completion-event producer and DMA quiescence (`HISTORICAL_STORAGE_EVIDENCE.md` findings 5–7)

## H3 runtime verification (H2A image)

| Site | Verified |
|---|---|
| Stock wrappers / FatFs / disk / wait / cache addresses | Present (Thumb prologues on PPF) |
| `genesis_audio_load` | `0x6019a8a9`; BL open/read/read/close at `0x6019a916` / `928` / `93c` / `944` |
| Logical 80 B / 1 B destinations | Stack DTCM (e.g. `0x2005f43c` / `0x2005f43b`) |
| `disk_read` destinations during GAR1 | FS window `0x200062c0` + `FIL+0x50` (e.g. `0x2004e358`) — not the stack record |
| Same-visit reuse | H3-08/H3-09: one open/FIL across repeated Generate while snapshot remains valid |

## Acceptance touchpoints (H1, storage-relevant)

| Gate | Result | Note |
|---|---|---|
| HJ04 Native file acquisition offline | PASS | Open, read 80, trailing reject, check, close, publish — emulator hook, not stock `disk_read` |
| HJ06 Snapshot publication | PARTIAL | Retire/publish/mismatch executed; project transition not run |
| DMA / physical storage | Open blockers | `REMAINING_DEPLOYMENT_BLOCKERS.md` |
