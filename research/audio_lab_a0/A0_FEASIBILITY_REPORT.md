# A0 — Audio-to-MIDI firmware feasibility audit

**Primary decision: `AUDIO_LAB_FEASIBILITY_PARTIAL`**

Research only. No production Audio Lab firmware was implemented. No hardware was flashed. `main` was not updated. Branch: `cursor/audio-lab-a0-feasibility`.

## A. Phase status

A0 is complete as an evidence-driven audit plus isolated host DSP proof. Native sample PCM read access is verified through existing FreePlay pool helpers. Host onset + monophonic YIN + Genesis-like event mapping works on synthetic fixtures (13/13). On-device runtime, watchdog, Thumb size of a full lab, real-sample accuracy, and chord/polyphonic transcription are not verified. Extension feature budget on the Genesis tip is only 2,212 bytes after the protected reserve — too tight to assume a full lab without a size spike or recovery pass.

## B. Provenance and baseline preservation

| Item | Value |
|---|---|
| Research branch | `cursor/audio-lab-a0-feasibility` |
| Branched from | `origin/cursor/g6d-scale-and-seed-f3f4` @ `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c` |
| Latest Genesis tip | G6D `1.3.0-FreePlay0.2h` (targeted owner retest) |
| Hardware-validated baseline | G6B.1 `1.3.0-FreePlay0.2g` @ `1feae3215eab36d51560b43e1d594f91a9695f59`, decision `READY_FOR_CONTROLLED_ALPHA2_HARDWARE_TEST_RESTRICTED` |
| `main` at start | `5835b33` FreePlay 0.1 beta (not used as base; would drop Genesis) |
| Production CFW changes in A0 | none |
| Hardware flash | none |

Alpha 2 remediation branches were left untouched aside from creating this research branch from the G6D tip.

## C. Sample subsystem discovery

See `SAMPLE_SUBSYSTEM_MAP.md`. Pool entries expose planar int16 channels, frame count, float rate, and name. Slice preview and export already consume that PCM read-only.

## D. Recommended audio data access route

**Route A — existing decoded pool PCM via `cfw_sample_get` / `cfw_pool_sample`.**

| Route | Classification |
|---|---|
| A Decoded PCM buffers | **VERIFIED** |
| B Native subsystem helpers | PARTIAL (metadata/playback; offline PCM is A) |
| C SD WAV bounded reads | SUPPORTED APIs; Audio Lab use UNVERIFIED |
| D Intermediate audio IR | UNSUPPORTED as input |

## E. Hardware resources

See `HARDWARE_RESOURCE_BUDGET.md`. Cortex-M7 hard-float VERIFIED. Extension free 4,260 on 0.2h tip; reserve 2,048; feature budget **2,212**. Cave free 474. Static CFW RAM full. Host/emulator timings are not device timings.

## F. Algorithm recommendations

See `DSP_ALGORITHM_EVALUATION.md`.

- **A1 rhythm:** energy / absolute-threshold onset.
- **A1 pitch:** chunked YIN (MPM backup).
- **Velocity:** onset energy → 1..127.
- **Defer:** chroma chords, multi-F0, ML, full-sample float buffers.

## G. Host experiment results

Repro: `python3 research/audio_lab_a0/host/run_host_tests.py` → `host/results/summary.txt`.

**13/13 passed** on synthetic fixtures (sines, bass, melody, percussion, silence, noise, harmonics, repeats, vibrato, short/long, stereo, 22.05/44.1/48 kHz). Fixed work buffers ≈ 1.5 MiB on host — illustrates algorithm, **not** an MCU allocation plan.

## H. Native MIDI compatibility

See `NATIVE_MIDI_COMPATIBILITY.md`. `gen_event` maps pitch/vel/onset/duration cleanly when quantized to the step grid. Destination is external MIDI only; MIDI channel is not stored by the adapter. Off-grid microtiming is rejected on Apply (`GEN_MIDI_ERR_TIMING`). Pattern lengths 16/32/64 and Apply policies are ready. Scale: no silent rewrite; respect G6D filter rules if chord ids are ever emitted later.

## I. Capability matrix

| Capability | Class | Scope |
|---|---|---|
| Raw sample access (pool PCM) | **VERIFIED** | Read-only via `cfw_pool_sample` |
| SD card WAV access | PARTIAL | open/read/close exist; no verified seek; CFW does not decode WAV |
| Rhythm extraction | PARTIAL | Host VERIFIED; device UNKNOWN |
| Monophonic pitch | PARTIAL | Host VERIFIED on synthetics; device UNKNOWN |
| Velocity extraction | PARTIAL | Host energy map |
| Groove extraction | PARTIAL | Timing/velocity derivable; Apply forces step quantize |
| Chord recognition | UNKNOWN | Not prototyped |
| Polyphonic transcription | UNSUPPORTED | Initial scope |
| Native MIDI integration | SUPPORTED | External MIDI + step-grid Apply; no microtiming |
| Resource feasibility (full lab) | PARTIAL | Access yes; size budget tight |
| Physical hardware readiness | BLOCKED | No device trial in A0 |

## J. Risks and open questions

See `RISK_REGISTER.md`. Top open questions: Thumb `-Oz` size of chunked YIN+UI; analyze duration on a 60 s sample with transport stopped; watchdog margin; real-sample octave error rate.

## K. Proposed A1 scope

See `A1_IMPLEMENTATION_PLAN.md`. Smallest stopped-transport monophonic Analyze → Preview → Apply using route A, with measured size gate and no reserve spending.

## L. Deliverables

| Path | Role |
|---|---|
| `A0_FEASIBILITY_REPORT.md` | This closeout |
| `SAMPLE_SUBSYSTEM_MAP.md` | Sample access |
| `HARDWARE_RESOURCE_BUDGET.md` | Resources |
| `DSP_ALGORITHM_EVALUATION.md` | Algorithms |
| `NATIVE_MIDI_COMPATIBILITY.md` | MIDI mapping |
| `AUDIO_LAB_ARCHITECTURE.md` | Architecture proposal |
| `RISK_REGISTER.md` | Risks |
| `A1_IMPLEMENTATION_PLAN.md` | Next phase gate |
| `EVIDENCE_INDEX.md` | Citations |
| `host/` | Fixtures generator, C proof, runner, README |

## M. Hardware deployment status

**Not deployed.** No `.ppf` built for Audio Lab. Owner working firmware was not modified.

---

Stop after A0. Do not begin A1 without owner approval.
