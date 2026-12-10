# A1 Implementation Report

## A. Phase status and primary decision

**Phase A1 complete (host-only).**

Primary decision: **`AUDIO_DSP_HOST_VALIDATED`**

Declared hard acceptance targets on clean synthetic development fixtures all passed (`results/eval_report.json`). The engine is bounded, deterministic, cancellable, and reproducible on host. This does **not** establish native Play+ feasibility, sample acquisition, or firmware size fit.

## B. Git provenance and baseline preservation

| Item | Value |
|---|---|
| A0 branch | `cursor/audio-lab-a0-feasibility` |
| A0 commit (full) | `e46de7a442afc7cb4e66a64c8a73ca2c29e9328f` |
| A0 decision | `AUDIO_LAB_FEASIBILITY_PARTIAL` |
| A1 branch | `cursor/audio-lab-a1-portable-dsp` |
| A0 docs | Preserved under `research/audio_lab_a0/` |
| Production CFW | Unmodified |
| Merge to main | Not done |

Mandatory A0 constraints honored: Route C PARTIAL / no seek claim; no `fw_audio_out`; no native microtiming Apply; external MIDI destination scope only; channel not native-persisted; watchdog unknown; no native function invocation.

## C. Implemented architecture

Portable C11 modules under `research/audio_lab_a1/`:

- Sequential `al_source` + memory source + host WAV reader
- Preprocess (downmix, DC mean removal, silence/energy)
- Energy onset + YIN (default) / NACF pitch
- Note segmentation, velocity, confidence, warnings
- Genesis `al_gen_event` mapper (16/32/64, preserve/fit, quantize)
- Host CLI + SMF audition via existing `genesis_smf`

See `DSP_ENGINE_ARCHITECTURE.md`.

## D. Audio source interface

Sequential frame reads only in the DSP path. Host WAV may seek while skipping RIFF header chunks; PCM payload is read sequentially. Not a claim of native SD access. See `AUDIO_SOURCE_INTERFACE.md`.

## E. Algorithm comparison and selection

**Default: YIN.** On clean sine fixtures YIN hit rate 11/11; NACF failed several bass/low tones. See `PITCH_ALGORITHM_COMPARISON.md`.

## F. Accuracy results (summary)

Hard acceptance (dev):

| Target | Actual | Pass |
|---|---|---|
| Clean-tone pitch ≥ 98% | 100% (11/11) | Yes |
| Melody F1 ≥ 90% (50 ms) | 1.0 | Yes |
| Rhythm F1 ≥ 95% (20 ms) | 1.0 | Yes |
| Silence → 0 notes | Yes | Yes |

Challenging / holdout (honest): vibrato over-segments; holdout melody F1 ~0.67; low bass sometimes splits into 2 notes with correct pitch still present; polyphonic is soft/monophonic-only. Details in `DSP_ACCURACY_REPORT.md`.

## G. Resource measurements

Caller scratch ≈ **41 280 bytes** (`al_scratch_bytes`). Host object text (x86_64 `-O2`, not Thumb): analyze≈6529, pitch≈2269, map≈1301, total core ≈11.4 KB text. See `RESOURCE_PROFILE.md`.

## H. Genesis event compatibility

Step-quantized mapping to `gen_event`-compatible records; duration clamped ≤ one step for native-compatible gates; channel filled for host SMF only. Microtiming / synth destinations / per-event native channel storage **not** claimed. See `GENESIS_EVENT_MAPPING.md`.

## I. Regression

| Suite | Result |
|---|---|
| `make test` (Audio Lab) | Pass |
| `make asan` (gcc ASan/UBSan) | Pass |
| clang ASan | **Skipped** — `libclang_rt.asan` missing on this host |
| `make genesis-regression` | Pass (test_genesis, test_evolution, test_evo_session) |
| CFW / hardware | Not run (out of scope) |

## J. Acceptance criteria results

All provisional hard targets passed on clean synthetics. Challenging cases reported separately; not hidden in aggregates.

## K. Known limitations

See `KNOWN_LIMITATIONS.md`. Top: monophonic-only; vibrato segmentation; host≠device; no native acquisition; extension size budget still tight per A0.

## L. Deliverables and reproduction

Paths listed in README. `make fixtures && make eval`.

## M. Recommended A2 scope

See `A2_NATIVE_ACQUISITION_PLAN.md` — Route A pool PCM feeder only; size spike; no flash without owner approval.

## N. Hardware deployment status

**No hardware deployment. No firmware flash. No production CFW modification.**

## Capability matrix

| Capability | Class | Notes |
|---|---|---|
| Rhythm extraction | **VALIDATED** (host synthetics) | Energy onset |
| Monophonic pitch | **VALIDATED** (host synthetics) | YIN default |
| Bassline transcription | **PARTIAL** | Clean bass OK; splits/octave risk on edge cases |
| Note segmentation | **PARTIAL** | Strong on clean phrases; vibrato weak |
| Velocity estimation | **SUPPORTED** | Audio-derived energy map |
| Timing preservation | **SUPPORTED** | Source frames retained; map can quantize |
| Genesis event mapping | **VALIDATED** (host) | 16/32/64 + SMF audition |
| Host MIDI export | **VALIDATED** | Audition only |
| Resource characterization | **SUPPORTED** | Host measurements; Thumb unknown |
| Native audio acquisition | **UNKNOWN** / unresolved | A2 |
| Physical hardware readiness | **BLOCKED** | No device trial |
