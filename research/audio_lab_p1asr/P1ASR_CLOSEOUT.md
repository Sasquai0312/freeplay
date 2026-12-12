# P1AS-R Closeout — Independent Diagnostic Image and Presentation Closure

## Decisions

| Kind | Value |
|---|---|
| Primary | **`P1ASR_DIAGNOSTIC_OFFLINE_PARTIAL`** |
| Readiness | **`DIAGNOSTIC_PACKAGING_BLOCKED`** |

P0 remains passed. Device allocation gate and P2 remain **BLOCKED**. No packaging, flash, or production merge.

## Git provenance

| Ref | Value |
|---|---|
| Working branch | `cursor/audio-lab-p1asr-independent-diagnostic-3a35` |
| Base | `cursor/audio-lab-a0-feasibility` / P1AS tip `d43c1e40510bdba7ad2318f25e35f041a1aad3d3` |
| P1AS decision | `P1AS_CAPTURE_VALIDATED_PRESENTATION_PARTIAL` |
| Independent P1A tip | `cf5d3b1827f489d1def066e000d2b0ba4a321247` |
| C2-A tip (frozen, unmodified) | `cf73079b8c874903039c9542d7430ddce1dce9f3` (`c2noj_keep`) |

## Measured resources (independent present)

| Metric | Value |
|---|---|
| Extension | **61436** B |
| Feature margin | **+2052** B (≥2048 reserve) |
| Capture-only | 61164 B (+2324) |
| Baseline | 60840 B (+2648) |
| tbb/tbh in extension .text | 19 (C1 Genesis labs; not C2 zero-tbb) |
| Verifier | `30019d8d…` unchanged |

## Firmware-backed activation

**14/14 PASS** — Shift+Top → capture → panel line `n17 f57048 L54108Y` → dismiss. No extension-LR malloc in capture phase.

## Regressions (diagnostic present image)

| Suite | Result |
|---|---|
| Production `check_code` | **0** (present + capture); verify.py `30019d8d…` |
| emu_slice | **43/43** |
| G5C-2 Genesis interaction | **84/84** |
| G6D scale/seed | **44/44** |
| Host heap probe | PASS |
| Audio Lab Apply | N/A on diagnostic-only image (frozen C2-A/P1AS prior evidence retained) |

## Presentation safety

On-panel values correct via `put_u` + `text_f`. Toast rejected. **FLUSH/type-7 residual remains open** → packaging blocked.

## Frozen baselines

- P1AS reconstructed ppf sha `d1d0c30e…` MATCH; size 63484; tbb 0 (C2-A image).
- C2-A keep reconstructed sha `4485aa14…` MATCH; size 63056.

## Acceptance

See `ACCEPTANCE_GATE_MATRIX.md` (R1–R12). Primary PARTIAL driven by R6 presentation transitive safety.

## Remaining limitations

1. FLUSH/type-7 not closed.
2. Floyd cycle detector removed for size (cycles → `ERR_LIMIT`).
3. Diagnostic heap ≠ Audio Lab heap.
4. Audio Lab Apply suites not run on diagnostic-only image (by design).
5. No physical hardware / packaging.

## PR restriction

Branch pushed: `cursor/audio-lab-p1asr-independent-diagnostic-3a35`.  
GitHub PR create failed: **must be a collaborator** (same restriction as P1A-S). Owner can open the PR from the GitHub UI or grant collaborator rights.

## Recommended owner action

1. Review this package under `research/audio_lab_p1asr/`.
2. Do **not** authorize packaging until FLUSH residual is closed or an alternative presentation without dirty/FLUSH is accepted.
3. Keep C2-A Audio Lab baseline frozen for any future Audio Lab work.
4. Optional follow-on: FLUSH-safe presentation research (not A2J/P2).
5. Open PR manually if desired (base `cursor/audio-lab-a0-feasibility`).
