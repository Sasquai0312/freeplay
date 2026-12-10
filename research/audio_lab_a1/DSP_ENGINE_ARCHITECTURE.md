# DSP engine architecture

## Separation of concerns

```
Acquisition (host WAV / future native)  →  al_source (sequential)
        ↓
Preprocess / envelope / onset / pitch / segment / velocity / confidence
        ↓
al_note[] (source timing preserved)
        ↓
al_map_to_genesis → al_gen_event[] / gen_event (host SMF / future Apply)
```

Core (`src/`, `include/audio_lab.h`) has no `stdio`, no malloc, no firmware symbols.
Host (`host/al_wav.c`, `host/al_cli.c`) owns files and CLI.

## Modules (logical → files)

| Concern | Implementation |
|---|---|
| audio_source | `al_source` / `al_mem_source` / `al_wav_source` |
| wav_reader | `host/al_wav.c` |
| preprocess / envelope / onset | `src/al_analyze.c` |
| pitch | `src/al_pitch.c` (YIN, NACF) |
| segment / velocity / confidence | `src/al_analyze.c` |
| timing / quantize / genesis adapter | `src/al_map.c` |
| event structs | `audio_lab.h` (`al_note`, `al_gen_event`) |

## Bounded processing

- Caller provides `al_scratch` (≥ `al_scratch_bytes()` ≈ 41 280).
- Caller provides `al_note` / `al_gen_event` capacity (≤ `AL_NOTES_MAX` 256).
- Streaming window ≤ `AL_WINDOW_MAX` 4096; hop ≤ 1024; read ≤ 2048 frames/call.
- Optional `max_input_frames` config cap.
- Cancellation via source `cancelled` hook → `AL_ERR_CANCELLED`.

## Determinism

Same PCM + config → same notes (verified in `tests/test_audio_lab.c`). No wall-clock or RNG in the analysis path.

## Modes

- **Melody:** monophonic pitch notes; low-confidence frames do not emit.
- **Rhythm:** unpitched onsets → configurable MIDI note (default 36). No drum kit classification.

## Error codes

`al_status` in `audio_lab.h`: param, format, IO, truncated, unsupported, capacity, cancelled, empty, overflow, internal.
