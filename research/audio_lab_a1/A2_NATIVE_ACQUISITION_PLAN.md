# A2 native acquisition plan (proposal only — do not start without owner approval)

## Goal

Feed the A1 `al_source` interface from verified Play+ sample PCM **without** changing DSP algorithms, and measure Thumb size / offline analyze behavior. Still no unsupervised flash.

## Recommended acquisition route

**Route A — decoded pool PCM** via `cfw_sample_get` / `cfw_pool_sample` (A0 VERIFIED read path).

Implement `al_pool_source` that:

- Resolves sample index from step `PARAM_SAMPLE` or explicit pool index
- Exposes rate/channels/frames from `struct sample`
- Sequentially copies/converts planar int16 into the `read` buffer within Start/End
- Never writes pool memory
- Re-resolves pointers each chunk; abort if entry changes
- Does not run on audio IRQ; prefer stopped transport for long jobs (design choice; Apply-while-playing is a separate concern)

## Explicitly out of A2 default

- `fw_audio_out` as PCM source
- Unverified native function calls
- Claiming Route C seek
- Chord / polyphonic transcription
- Spending the 2 048-byte extension reserve without measurement
- Merging to main / flashing without new preflight

## Acceptance sketch

1. Size spike: Thumb `-Oz` of A1 core + thin UI stub; free extension − Δ ≥ 2 048 reserve.
2. Emulator: preview-no-write, cancel, empty sample, silence.
3. Host A1 eval still green.
4. Owner hardware checklist separate; physical readiness remains gated.

## Integration with Genesis labs (future, not A2-required)

Mapped `gen_event` streams remain ordinary Genesis events for optional later Melody / Euclidean / Mutation inputs after Apply — no private IR required.
