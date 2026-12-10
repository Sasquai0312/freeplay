# R7 — Cooperative / incremental execution design

## Proposed lifecycle

`init → read → process_step → emit_events → finish`

Mapped in A2C experiments:

| Stage | Rhythm API | Pitch API |
|---|---|---|
| init | `alr_init` | `alp_init` |
| read | caller feeds PCM chunk | caller feeds mono chunk |
| process_step | `alr_process` | `alp_process` |
| emit_events | out[] / `*out_count` | out[] / `*out_count` |
| finish | (stream end) | `alp_finish` |
| cancel | `alr_cancel` | `alp_cancel` |

## Properties

- Caller-provided state (`sizeof` exported)
- Explicit memory: state bytes + caller event capacity
- Bounded work per call (chunk length chosen by caller)
- Progress: `frame` / `events_emitted` fields
- Cancellation: volatile flag checked each process
- Input exhaustion: caller stops feeding; pitch `finish` flushes
- Errors: `PARAM`, `CANCELLED`, `CAPACITY`
- Deterministic cleanup: no heap inside engines; caller frees its buffers

## Segmentation / quantization

Events emit incrementally — no full intermediate note list retained inside the engine beyond current open note (pitch) / none (rhythm).

## Native execution — evidence still required before approval

1. Safe pump context (candidate `cfw_app_update` — **not verified** safe for DSP)
2. Watchdog / max slice duration on hardware
3. Stack headroom for chunk + locals
4. Interaction with audio IRQ and UI draw
5. Acquisition generation checks while pumping (A2A)
6. No blocking `al_analyze`-style full-file call on device

**Do not** execute these engines inside production `cfw_app_update` or native audio callbacks in this phase.
