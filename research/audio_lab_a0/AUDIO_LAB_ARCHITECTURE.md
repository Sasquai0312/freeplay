# Audio Lab architecture (proposal only)

A0 proposal. No production firmware code for this lab was added.

## Workflow

`Select Source → Configure → Analyze → Preview → Apply`

| Stage | Behavior |
|---|---|
| Select Source | Pool sample from step (`PARAM_SAMPLE`) or explicit pool index; region from Start/End |
| Configure | External MIDI destination track, phrase length, BPM mapping mode, step quantize (required for Apply), confidence floor, optional snap-to-scale |
| Analyze | Read-only PCM; chunked onset + pitch; build internal note list; cancellable |
| Preview | `genesis_midi_preview_build` only; pattern unchanged |
| Apply | Existing empty-only / replace confirm path |

Failed analysis, cancel, and unsupported input leave source sample and destination pattern unchanged.

## Components

```
┌──────────────────┐
│ Source adapter   │  cfw_sample_get + start/end → frame range
└────────┬─────────┘
         ▼
┌──────────────────┐
│ Bounded PCM      │  planar int16 cursor; no whole-sample CFW copy
│ reader           │
└────────┬─────────┘
         ▼
┌──────────────────┐
│ Preprocess       │  mono downmix; optional DC block; hop energy
└────────┬─────────┘
         ▼
┌──────────────────┐
│ Onset detector   │  energy / absolute threshold; min separation
└────────┬─────────┘
         ▼
┌──────────────────┐
│ Pitch detector   │  chunked YIN/MPM; confidence; octave guard
└────────┬─────────┘
         ▼
┌──────────────────┐
│ Segmentation +   │  note on/off; velocity; drop low confidence
│ confidence filter│
└────────┬─────────┘
         ▼
┌──────────────────┐
│ Timing mapper    │  preserve vs fit-to-pattern; step-grid quantize for Apply
└────────┬─────────┘
         ▼
┌──────────────────┐
│ Genesis adapter  │  gen_event[]; external MIDI only; preview / Apply APIs
└──────────────────┘
```

Do not source PCM from `fw_audio_out`. Prefer Route A (`cfw_sample_get`); Route C is sequential SD read only (no verified seek).

## Resource budgeting

- Scratch: fixed few KiB in the lab object or stack chunk, not `cfw_ram`.
- Extension: only after measured size; respect 2,048-byte reserve.
- No audio-buffer writes; no pool mutation; no SD writes during Analyze/Preview.
- Analyze yields to UI between chunks; refuse when USB storage active or (recommended) when transport is playing.

## Error handling

| Condition | Result |
|---|---|
| Empty pool slot | toast; stay config |
| Too short / silent | toast; no preview |
| Cancel mid-analyze | discard partial; config |
| Preview build fail | existing Generate failed paths |
| Apply occupied | existing Replace? flow |
| Scale snap requested + empty | no silent pitch rewrite |

## Integration opportunities (future, not A0)

| Lab | Possible input from Audio Lab |
|---|---|
| Melody | transcribed phrase as seed material |
| Euclidean | onset grid → pulse count / rotation hints |
| Chord | later chroma → progression (after polyphony research) |
| Arp | pitch set from detected notes |
| Turing / Markov | learn from transcribed sequence after Apply |
| Mutation | mutate transcribed phrase on MIDI track |

Keep Audio Lab output as ordinary `gen_event` streams so later labs consume Apply results, not a private IR.
