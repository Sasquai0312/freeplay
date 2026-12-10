# A1 implementation plan (proposal — do not start without owner approval)

## Goal

Ship the smallest firmware path that: reads a pool sample read-only, runs chunked monophonic onset+pitch offline while stopped, previews Genesis events, and Applies through existing transaction safety.

## Out of scope for A1

- Chord / polyphonic transcription.
- ML models.
- Spending the 2,048-byte extension reserve.
- Flashing without a new preflight decision.
- Merging into `main`.
- Silent scale rewriting.
- G7A or unrelated Alpha 2 work.

## Acceptance criteria

1. **Source:** Selecting a sample step resolves PCM via `cfw_sample_get`; Start/End bound the region.
2. **Safety:** Analyze/Preview write no pool bytes, no pattern bytes; cancel restores config with pattern unchanged.
3. **DSP:** Energy onset + YIN (or measured alternative) on chunked windows; confidence floor configurable.
4. **MIDI:** Destination external MIDI only; onsets quantized to `ticks_per_step`; events validate through `genesis_midi_preview_build` / Apply empty-only→replace; no off-grid microtiming Apply.
5. **Scale:** Detected pitches unchanged unless user enables Snap to scale; project scale/root/filter untouched.
6. **Resources:** Linked extension growth measured; free extension − growth ≥ 2,048 reserve; static RAM still 256; no new cave hooks unless justified.
7. **Tests:** Host fixtures still pass; new emulator cases for preview-no-write, cancel, empty sample, silence; no test marked pass if unrun.
8. **Hardware:** Separate owner checklist; physical readiness remains gated until that checklist runs.

## Suggested work breakdown

1. Size spike: compile candidate DSP + stub UI behind `CFW_DIAG` or a branch flag; report bytes.
2. If over budget: cut UI to a submenu under Genesis or require a measured recovery pass first.
3. Source adapter + Analyze state machine with cancel.
4. Preview/Apply wire-up reusing Chord/Melody paths.
5. Emulator harness + host regression.
6. Owner hardware plan (stopped transport, known sine on card, MIDI monitor).

## Exit decision options after A1

- Proceed to owner hardware trial.
- Iterate DSP/budget.
- Park Audio Lab if size or accuracy fails gates.
