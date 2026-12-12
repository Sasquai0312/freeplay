# P1A closeout: allocation-free diagnostic preparation

## A. Status and decisions

| Item | Value |
|---|---|
| Phase | P1A offline preparation complete for owner review |
| Diagnostic decision | **`P1_DIAGNOSTIC_OFFLINE_PARTIAL`** |
| Readiness | **`READY_FOR_RESTRICTED_FOLLOWUP`** (packaging/flash still not authorised; P0 baseline passed) |
| P0 | **`P0_OWNER_HARDWARE_PREFLIGHT_PASSED`** (availability ≠ hash) |
| Last hardware-validated firmware | **`1.3.0-FreePlay0.2g`** |

## B. Git provenance

| Ref | SHA |
|---|---|
| A2H tip | `48fcd3805feb358a4def8fafae7f547401e98cad` |
| G6D | `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c` |
| A2G | `aa2d33c9cfb0c33fb8059f1c4666a7b7aa23e72c` |
| Branch | `cursor/audio-lab-p1a-diagnostic-preparation` |

## C. Frozen baseline

A2H F6g hash reproduced in the sibling A2I track (`0aea6919…`). P1A builds F1a+probe only; does not modify Audio Lab.

## D. Implemented changes

- `src/genesis_heap_probe.c` / `.h` — bounded fail-closed walk
- `src/p1a_probe_ui.patch` — provisional Shift+Top toast
- `src/p1a_symbols.patch` — heap symbols + probe in target.json
- `tools/p1a_build_elf.sh` — C1 build; **moves any `.ppf` to `FORBIDDEN_PPF/`**

## E. Validation evidence

- Host: `tests/test_heap_probe_host.py` PASS
- Firmware-backed build exit 0; extension 61 416 B
- No flashable artifact retained in the review tree

## F. Resources

| Item | Value |
|---|---|
| Extension | 61 416 B (+576 vs F1a 60 840) |
| Margin above 2 048 reserve | +2 072 B |
| Dynamic alloc from probe | 0 |
| `.bss` in extension | none (static toast counter removed) |

## G. Gates

See `ACCEPTANCE_GATE_MATRIX.md`.

## H. Blockers / limits

- Toast redraw virtual calls unresolved
- Final trigger review
- Emulator unicorn `verify.py` hang in this environment (build used `--no-verify`)
- No physical execution

## I. Artifacts

Build outputs under `/tmp/p1a-build/F1p/` (local): `FORBIDDEN_PPF/*.ppf` must not be flashed; hashes in build md `82aaeb20…`. Source and patches in `research/audio_lab_p1a/`.

## J. Reproduction

`bash research/audio_lab_p1a/tools/p1a_build_elf.sh WORKDIR OUTDIR`

## K. Next owner action

Review toast/trigger residuals; if accepted, authorise a **packaging review** only after independent SHA-256 of the exact artifact. Do not flash from this phase.

## L. Hardware deployment status

Nothing flashed. No diagnostic PPF packaged for distribution.
