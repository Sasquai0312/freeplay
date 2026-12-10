# Native MIDI compatibility

## Genesis event model — VERIFIED

```c
typedef struct gen_event {
    uint32_t tick;     /* absolute start tick */
    uint8_t  note;     /* 0..127 */
    uint8_t  velocity; /* 1..127 */
    uint8_t  channel;  /* 0..15 */
    uint8_t  _pad;
    uint32_t duration; /* ticks > 0 */
} gen_event;
```

Source: `genesis/include/genesis.h`. Portable `GEN_TPS` used by labs is 480 ticks per step (`genesis_adapt.c` / UI).

## Property mapping

| Extracted property | Representation | Fit |
|---|---|---|
| MIDI pitch | `note` | Clean |
| Velocity | `velocity` 1..127 | Clean (energy mapped) |
| Onset | `tick` | Clean if quantized to step (`tick % ticks_per_step == 0`) |
| Duration | `duration` | Clean; native dur = `round(ticks * 60 / tps)`, clamp 0..3840 (`GEN_NATIVE_DUR_MAX`) |
| Channel | `channel` | **Lossy** — adapter requires one channel for all events; the value is **not written** to firmware |
| Simultaneous notes | root + stock chord id **or** one voice | **Partial** — one note per absolute step; free polyphony rejected (`GEN_MIDI_ERR_MONO`) |
| Microtiming | sub-step ticks | **Unsupported on Apply** — nonzero tick remainder → `GEN_MIDI_ERR_TIMING`; `GEN_MIDI_CAP_MICROTIMING` is off |
| Pattern length | 16 / 32 / 64 | Clean — native length knob verified in G5A |
| Quantization | optional pre-Apply | Clean as UI option |

## Pattern lengths and preview

| Length | Support |
|---|---|
| 16 | Default labs; preview one page |
| 32 / 64 | Verified in prior Genesis phases; preview pagination exists |

Audio Lab should clamp or wrap events to the destination phrase length like other labs.

## Apply policies — VERIFIED

- `GEN_APPLY_EMPTY_ONLY` then confirm `GEN_APPLY_REPLACE_REGION`.
- Preview must not write (`genesis_midi_preview_build`).
- G6B.1: refuse unrestorable locked velocity (e.g. 7600) with `Can't restore` before mutation.
- Recovery lock still blocks Apply after failed restore.

Audio Lab must reuse the same Apply path; do not write steps ad hoc.

## Tracks

| Track type | Notes |
|---|---|
| External MIDI (`track_type == 1` and instrument pointer 0) | **Only** destination `genesis_midi_validate_track` accepts |
| Internal synth / sample tracks | Rejected (`GEN_MIDI_ERR_BAD_TRACK`); sample tracks are audio **source** only |

## Tempo mapping

Project tempo: `float` at `project + PROJ_TEMPO` (`0x1f0`), read in `tap.c` / `mod.c`.

Two modes for A1 design:

1. **Preserve source timing** — map sample seconds → ticks at project BPM (may exceed phrase; truncate or extend length with user consent).
2. **Fit to pattern** — time-scale onsets into `steps` at project BPM (host proof default).

Neither mode may silently rewrite Play+ tempo.

## Scale and chord mode — VERIFIED interaction risk

G6D Chord Lab:

- Native Src inherits Play+ scale/root when masks match.
- With scale filter on, chords must pass `fw_chord_in_scale` or toast `Scale mismatch`.
- Audio transcription produces **absolute MIDI pitches**, not scale degrees.

Rules for Audio Lab:

- Default: emit detected pitches **without** silent re-quantization to the project scale.
- Optional user-facing “Snap to scale” may call `gen_scale_quantize` explicitly.
- Do not auto-enable Chord Lab Native Src behavior on monophonic audio results.
- Do not invent native chord ids from audio in A1.
- Do not change project scale, root, or filter bytes during Analyze/Preview/Apply.

## Transaction safety

Changing analysis parameters or cancelling must call the same invalidate semantics as other labs: drop preview, no native writes, no Turing/Markov commit. Seed-style rules from G6D apply by analogy.
