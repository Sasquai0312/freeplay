# C2-A closeout: controlled capacity baseline adoption

## A. Status and primary decision

| Item | Value |
|---|---|
| Primary decision | **`C2A_BASELINE_ADOPTED_OFFLINE`** |
| Selected baseline | **c2noj_keep** — `irint` + global `-fno-jump-tables` + Audio Lab `gc_keep` |
| Linked size | **63 056 B** (margin **+432**) |
| Rejected for baseline | c2noj (62 984 B) — Apply **261/263** |
| C1 reference | Preserved (63 468 B) |
| Production verifier | Unchanged; no `cmp.w` |
| Scope | Offline development branch only — **no** package/flash/main/A2J/P2 |

## B. Git provenance

| Ref | Value |
|---|---|
| Branch | `cursor/audio-lab-c2a-controlled-adoption` |
| C2-S tip | `de6c777f46ea665882e361c99cc2054a8bd6338e` |
| A2I C1 | `2e400d50024f0291aa9afc13631dd3b2134d3c8f` |
| Evidence | `research/audio_lab_c2a/` |
| Tip | `668bfff572776092262a5fc9296e409fa6932976` |
| PR | **Blocked** — GitHub “must be a collaborator”; branch pushed |

## C. Candidate differentiation

See `CANDIDATE_DIFFERENTIATION.md`. Sole intentional delta: five `genesis_audio_*` names in `gc_keep` (+72 B).

## D. Regression parity

See `REGRESSION_PARITY_MATRIX.md`. Newly executed on both candidates.

## E. Selection rationale

See `CANDIDATE_SELECTION.md`. Capacity subordinate to Apply coverage; keep wins.

## F. Reproducible build

See `REPRODUCIBLE_BUILD_CONFIG.md`, `BINARY_SIZE_HASH_MANIFEST.md`.

## G. Verifier

See `PRODUCTION_VERIFIER_RESULTS.md` — check_code 0; emu 43/43 both.

## H. Safety register

See `SAFETY_GATE_REGISTER.md` — toast FLUSH type-7, packaging, hardware, P2 unchanged.

## I. Development baseline

See `DEVELOPMENT_BASELINE.md`.

## J. P1A-S entry

See `P1AS_ENTRY_CONDITIONS.md`.

## K. Recommended next action

Use **c2noj_keep** as the offline F6 development image for subsequent authorised Audio Lab work. Do not package or flash. Await separate authorisation for P1A-S / A2J / packaging.

## L. Hardware deployment status

Nothing packaged, flashed, or merged to main. P2 **BLOCKED**. A2J not started.
