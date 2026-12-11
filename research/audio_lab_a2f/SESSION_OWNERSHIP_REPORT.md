# A2F S6: session ownership and cooperative execution

**Result:** in emulation, the integrated session keeps every A2E property:

- one persistent allocation, reused in place;
- bounded processing and cancellation;
- source invalidation and explicit errors;
- read-only Route A PCM.

Evidence comes from ARM unit tests of the session object (29/29) and from the full UI workflow on the
F6 image (R2). No instruction count is converted into device time. Nothing runs from an audio
callback.

## Object and ownership

| Item | Value |
|---|---|
| Object | `struct genesis_audio` (`src/genesis_integration/genesis_audio.h`), 1256 B; nano-malloc chunk 1264 B |
| Contents | magic, source identity (pool slot, channel pointers, channel count, frame count), window (`pos`, `limit`, `step_frames`), phase, 64 per-step velocities, engine state `alr_state`, 4-event buffer, 256-frame stereo interleave buffer |
| Owner | `struct genesis_ui::audio`, the Genesis UI object, which is itself allocated once and kept |
| Allocation | Lazily, on the first Click in the Audio lab, through the pre-check (`ALLOCATION_SAFETY_REPORT.md`). Zero-filled, magic set |
| Reuse | Every later analysis re-initializes the object in place in `genesis_audio_begin`. It is never freed |
| PCM access | Read-only through `cfw_sample_get` (the G6D slicer accessor, Route A, validated in A2E). Mono uses the channel pointer directly; stereo copies 256 frames into the object's buffer. Nothing writes to sample memory, and `fw_audio_out` is not used |
| Execution context | `cfw_genesis_tick`, which runs in the stock main loop through `cfw_app_update`. It never runs from an interrupt or audio callback |

## Bounded processing

- Each `cfw_genesis_tick` processes at most 4 chunks of 256 frames (`GA_CHUNK`).
- The window is `limit = min(frames, step_frames·Phrase)`. Phrase is at most 64 steps and the tempo is
  at least 20 BPM, so the worst case is 192 kHz, 20 BPM and 64 steps. The window is then clamped to
  the sample length (ARM test).
- `begin` refuses before any engine work, with "No sample": rate outside 8000..192000, tempo outside
  20..400 or NaN, steps outside 1..64, empty slot.
- At most 4 events per chunk can be produced. With the default hop (`rate/100`, at least 80 frames)
  a 256-frame chunk crosses at most 4 hop boundaries, and the engine emits at most one onset per hop.
  This matches the event buffer `GA_EV = 4`.

## Invalidation, cancel and errors

| Case | Behavior | ARM unit test | R2 on F6 (UI) |
|---|---|---|---|
| Source entry replaced, frame count changed, or sample removed mid-run | Checked before every chunk (`same_source`): `ERR_CHANGED`, toast "Sample changed" | PASS ×3 | PASS (frame count fault injection) |
| Empty or invalid slot | `ERR_READ` at begin: "No sample", no engine work | PASS | PASS |
| Cancel | Back: `CANCELLED`; later ticks consume no PCM | PASS (`pos` frozen) | PASS (at frame 8192 / 88 200) |
| Leaving Genesis while running | Back cancels, Back again exits; if the view disappears, the tick cancels | — | Real UI path PASS. The view-teardown branch is reviewed in code only: an emulator fault injection of the view mode produced a state the firmware cannot reach, so it was dropped |
| Restart after cancel or error | Same object re-initialized | PASS | PASS (repeated analyses) |
| Engine error | `ERR_ENGINE`: "Analysis failed" | covered by status mapping | not reachable with valid input |

## Repeated sessions

- **ARM unit test.** 24 analyses × 3 slice sizes (1, 2 and 4 chunks per tick), plus cancel, restart
  and invalidation runs, with one `fw_operator_new` call in total. Per-step onsets equal the direct S1
  reference in every analysis.
- **R2.** One Audio-lab allocation over the whole experiment: progress, cancel, invalidation, exit and
  re-entry, and repeated analyses of all six fixtures. Re-entering Genesis keeps the same object.

## Chunk size versus instruction count

Unicorn ARM; driver + session + engine; 1024 stereo frames per slice. The A2E reference stays the
frozen 55 065 instructions per 4×256 step (A2E harness). The same harness with the S1 engine gives
51 891 (R1).

| Chunk (frames) | Chunks per 1024 | Instructions / 1024 frames | Session object | Heap chunk | Stack |
|---|---|---|---|---|---|
| 64 | 16 | 47 884 | 488 B | 496 B | 232 B |
| 128 | 8 | 47 020 | 744 B | 752 B | 232 B |
| **256 (chosen)** | 4 | 46 588 | 1256 B | 1264 B | 232 B |
| 512 | 2 | 46 372 | 2280 B | 2288 B | 232 B |
| 1024 | 1 | 46 264 | 4328 B | 4336 B | 232 B |

Above 256 frames the per-chunk overhead stops mattering: 512 saves 0.5 % of instructions for
+1024 B of heap. 256 keeps the slice the same as A2E. Stack use is 232 B, against 13 668 B between
the main-loop stack pointer at `cfw_app_update` and the heap limit (A2E measurement, unchanged).

These are emulator instruction counts. How long a slice takes on the device, and how it interacts with
the audio engine's real-time load, remains a physical-device question.
