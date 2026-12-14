# Acceptance gates

Decision: `A2JH1_HYBRID_INTEGRATION_PARTIAL`

The loader, the checker, and the event helper ran under controlled emulator invocation. Generate's preview builder and native Apply did not. That is why the decision is partial rather than offline-validated. Nothing in this matrix authorizes physical execution.

| Gate | Result | Why |
|---|---|---|
| HJ01 Reproducible baseline | PASS | A2J-A relink matched span 63,284 and the four H0 hashes. See `BASELINE_PROVENANCE.md` |
| HJ02 Record contract | PASS | Checker rejects magic, version, length, tail, velocity above 127, range errors, and a bad hash. Host self-test and HJ5–HJ10 |
| HJ03 Host fixture exporter | PASS | Deterministic GAR1 files, hashes recorded, unsupported configuration rejected |
| HJ04 Native file acquisition offline | PASS | Controlled invocation only. HJ1 opened, read 80, rejected a trailing byte on the bad files, checked, closed, and published. Not stock `disk_read` and not hardware |
| HJ05 Failure cleanup | PASS | Failed loads leave `GA_CANCELLED` or `GA_ERR_CHANGED` and an empty grid. HJ12's injected close failure does not publish. `operator new` failure was not run and is not called a pass |
| HJ06 Snapshot publication | PARTIAL | Publication, retire-on-reload, mismatch, and explicit retire were executed. The UI function that builds the preview was linked and not called. Project transition was not run |
| HJ07 Obsolete native PCM dependencies | PASS | No PCM pointer, no engine, no 1,024-byte buffer, no sample-rate binding. Sample-knob caption still calls `cfw_sample_get` |
| HJ08 Musical equivalence | PARTIAL | Grid, step, root, and clamp matched on the executed helper. Tick and duration are assigned by the linked caller and were not read back. Full preview was not built |
| HJ09 Destination and recovery | PARTIAL | `hash_dest` is still 128 bytes. Preflight still checks the destination hash, pattern id, and recovery. None of those branches were executed |
| HJ10 Seven Genesis labs | PASS | `do_generate` remains 5,392 bytes. Labs were not removed. Their suites were not re-run |
| HJ11 Production verifier | PASS | `check_code` reported 0 errors. Production `verify.py` SHA-256 unchanged. This is not native integration |
| HJ12 Full reserve | PASS | Ceiling stays `0x601a0300`. Reserve accounting is the existing 63,488-byte ceiling. It was not reduced |
| HJ13 Prototype fits | PASS | Span 62,832. Margin 656. Ceiling not raised |
| HJ14 Deployment blockers | PASS | Open blockers are listed. The ones this architecture removes are listed separately. None were closed only because the session is 84 bytes |

## Scenario classes

Controlled native invocation: HJ1–HJ10, HJ15–HJ20, and the HJ19 mismatch loads. The disk hook filled sectors.

Controlled injection: HJ11 (`disk_read` result 4) and HJ12 (second `f_close` forced to 9).

Synthetic: HJ13, `genesis_heap_fits` of an oversized request returned 0. The malloc-null path was not entered.

Unsupported, and not scored as pass: HJ14 native FIL allocation failure, HJ23 project transition, HJ24 native Apply, the production emulator slice, and the historical PCM acquisition suites.

Source inspection only: HJ21 destination hash, HJ22 recovery lock.
