# Risk register

| ID | Risk | Severity | Likelihood | Mitigation |
|---|---|---|---|---|
| R1 | Extension feature budget only 2,212 B on 0.2h tip | High | High | Size-gate A1; recover bytes or ship analyzer without full UI first |
| R2 | Whole-sample buffers will not fit MCU RAM | High | High | Chunked streaming analysis only |
| R3 | Analysis starves UI (watchdog unconfirmed in tree) | High | Unknown | Cooperative chunks on `cfw_app_update`; prefer stop-transport; measure on HW |
| R4 | Holding edit lock / touching IRQ path | High | Medium | Never analyze under `cfw_edit_lock`; no ISR work |
| R5 | Pool PCM invalidated mid-analyze | Medium | Low | Re-check entry pointers each chunk; abort if changed |
| R6 | Silent scale quantization conflicts with G6D filter | Medium | Medium | No silent snap; explicit option; never write project scale |
| R7 | Microtiming Apply unsupported (`GEN_MIDI_ERR_TIMING`) | Medium | High | Quantize onsets to step grid on Apply; keep groove as preview metadata only |
| R8 | Polyphonic samples mis-read as monophonic | Medium | High | Confidence gates; label lab Monophonic; defer chords |
| R9 | Host accuracy ≠ real samples | Medium | High | A1 hardware fixture pack; do not claim VERIFIED on-device from host |
| R10 | SD WAV fallback lacks seek; card latency | Medium | Medium | Prefer route A; sequential reads only if Route C needed |
| R11 | Interfering with Alpha 2 remediation / flashing | High | Low | Research branch only; no merge to main; no HW flash in A0 |
| R12 | Unrestorable velocity 7600 on destination | Medium | Medium | Reuse G6B.1 preflight |
| R13 | Emulator pass mistaken for device pass | High | Medium | Explicit UNKNOWN for physical readiness |
| R14 | Third-party DSP license contamination | Medium | Low | Keep original compact C; review before import |

## Blockers for declaring full native feasibility

1. No on-device measurement of analyze time, stack, or watchdog.
2. No Thumb size measurement of the proposed DSP in the extension.
3. No real-sample accuracy set on hardware.

These keep the primary decision at **PARTIAL**, not SUPPORTED/VERIFIED for the full Audio Lab product.
