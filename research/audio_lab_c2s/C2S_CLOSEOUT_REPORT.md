# C2-S closeout: conservative firmware capacity recovery

## A. Status and primary decision

| Item | Value |
|---|---|
| Primary decision | **`C2S_CONSERVATIVE_COMPATIBILITY_VALIDATED`** |
| Candidate | `irint` + global `-fno-jump-tables` on CFLAGS (**c2noj**) |
| Linked size | **62 984 B** (−484 vs C1); margin **+504** |
| Adoption | **Not authorized** — separate approval required |
| C1 reference | Preserved (63 468 B, sha `6caa65a6…`) |
| Production verifier | Unchanged; no `cmp.w` experiment |
| P2 | **BLOCKED** |

## B. Git provenance

| Ref | Value |
|---|---|
| Branch | `cursor/audio-lab-c2s-conservative-capacity` |
| Base A2I | `2e400d50024f0291aa9afc13631dd3b2134d3c8f` |
| C2-R | `04fd1e9f…` / evidence tip `0213dc7…` |
| PR | **Blocked** — GitHub “must be a collaborator”; research branch pushed |

## C. Frozen baseline results

C1 rebuild: **63 468 B**, ppf sha `6caa65a6…` (A2I F6i identity). verify.py `30019d8d…`.

## D. Investigation results

See `COMPILER_FLAG_MATRIX.md`, `PRODUCTION_VERIFIER_RESULTS.md`, `BINARY_SAFETY_COMPARISON.md`, `REGRESSION_RESULTS.md`.

## E. Experimental changes

Research-only worktree hooks (`inject_nojumps.py`, `c2s_build.sh`). No production tree adoption. Optional `gc_keep` for Apply testability (+72 B).

## F. Tests

- emu_slice **43/43** (C1, c2noj, c2noj_keep)
- check_code **0** errors (same three)
- Apply hard **49/49**; Apply full **263/263** (c2noj_keep)

## G. Resources

Headline candidate **62 984 B** / **+504** margin. Keep variant 63 056 / +432.

## H. Gates

`ACCEPTANCE_GATE_MATRIX.md`.

## I. Remaining blockers / limits

- Adoption not automatic.
- Apply automation on symbol-stripped irint needs `gc_keep` or harness soft-bind.
- Device allocation concurrency / warm-reset remain A2I blockers (out of C2-S).
- Performance not cycle-quantified.

## J. Artifacts / hashes

Under `research/audio_lab_c2s/results/`. Key ppf prefixes: C1 `6caa65a6…`, c2noj `85611cd2…`, c2noj_keep `4485aa14…` (shredded after record).

## K. Reproduction

```bash
bash research/audio_lab_c2s/tools/c2s_build.sh c1 /tmp/c2s-wt-c1 /tmp/c2s-out-c1
bash research/audio_lab_c2s/tools/c2s_build.sh c2noj /tmp/c2s-wt-c2noj /tmp/c2s-out-c2noj
C2S_KEEP_AUDIO_SYMS=1 bash research/audio_lab_c2s/tools/c2s_build.sh c2noj /tmp/c2s-wt-keep /tmp/c2s-out-keep
# reconstruct from patch.json only if needed; shred ppf
python3 cfw/tests/emu_slice.py <ppf> cfw/targets/playplus-1.3.0/target.json rt1062
python3 research/audio_lab_a2i/tools/a2i_native_apply_vdev.py <keep.ppf> --a2e-fixtures … --a2h-fixtures … --out …
```

## L. Recommended owner action

Review **c2noj** for possible separate adoption approval as a capacity path toward A2J. Until approved, **retain C1**. Do not package/flash from this branch.

## M. Hardware deployment status

Nothing packaged, flashed, merged, or adopted. P2 BLOCKED. A2J not started.
