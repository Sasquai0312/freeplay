# A2B implementation plan (proposal — do not start without owner approval)

## Goals

1. **Firmware-backed PCM identity:** run `vdev` pool dump vs deterministic WAV once PPF+unicorn available; record bit/tolerance results.
2. **Size path:** measure linked Thumb size with libm/aeabi; evaluate profile cuts or deferred features vs 2 048-byte reserve — no reserve spend without measurement.
3. **Scratch placement evidence:** locate a verified RAM region or redesign scratch bounds with measurements — no speculative claims.
4. Still **no** native Apply, Audio Lab UI production integration, or flash without a new owner gate.

## Non-goals

- Pitch/onset/vibrato remediation (A1 accuracy debt)
- Route C seek invention
- Using `fw_audio_out`
- Merging to main

## Exit options

- Proceed to controlled vdev-validated acquisition + size spike decision
- Park Audio Lab if size/RAM cannot clear gates
- Request owner hardware trial only after offline gates pass
