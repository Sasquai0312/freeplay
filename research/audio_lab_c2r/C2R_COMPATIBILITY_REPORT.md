# C2-R closeout: compiler / verifier compatibility research

## A. Status and primary decisions

| Item | Value |
|---|---|
| C2 decision | **`C2_COMPATIBILITY_PARTIAL`** |
| Recommendation | **Retain C1**; optionally **review a separately validated verifier extension** (cmp.w TBB sizing) — does **not** authorize adoption |
| C2 adoption | **Not authorized / not performed** |
| Production verifier | **Unchanged** |

## B. Git provenance

| Ref | Value |
|---|---|
| Branch | `cursor/audio-lab-c2r-verifier-compatibility` |
| Base A2I tip | `2e400d50024f0291aa9afc13631dd3b2134d3c8f` |
| A2H | `48fcd380…` |

## C. Frozen baseline

A2I F6 C1 rebuild: **63 468 B**, sha `6caa65a6…` (byte-identical to A2I F6i).

## D. Investigation results

1. **Reproduced A2F F1int failure:** `0x601959e6: tbb table could not be sized` on `cfw_lfo_input`; root cause = production `sweep` ignores Capstone `cmp.w` while a correct `cmp.w sl, #4` / `bhi` bound exists.
2. **Jump table validation (F1int):** five targets in-ext, Thumb-aligned, valid instructions (`JUMP_TABLE_VALIDATION.md`).
3. **A2I F6 irint:** **62 648 B** (−820 vs C1). LFO TBBs use plain `cmp` and size under production rules in isolation. Full-image verify/emu **hung** in this environment (same class of blocker as A2I I1).
4. **Experimental verifier:** `tools/experimental_verify_tbb.py` accepts `cmp.w` for sizing only; no blanket LFO whitelist; production file untouched.

## E. Experimental changes

Research-only build wrappers + experimental verify helper. No production tree edits for C2.

## F. Tests / evidence

Static disassembly + sweep; linked size from reports; F1int historical sha `9f0dd602…` reproduced. Native Apply 263/263 **not re-run** on C2 (C2 not a ship candidate). LFO behavioural suite **NOT_TESTED** on F6int.

## G. Resources

See `LINKED_RESOURCE_MEASUREMENTS.md`.

## H. Acceptance gates

See `ACCEPTANCE_GATE_MATRIX.md`.

## I. Remaining blockers

- Production-verifier-clean C2 path not closed for ship
- Full F6int verify/emu incomplete offline
- Even with capacity, A2J safety work still required before deployment

## J–K. Artifacts / reproduction

```bash
bash research/audio_lab_c2r/tools/c2r_build.sh F0 irint /tmp/c2r-wt-F0 /tmp/c2r-out-F0
bash research/audio_lab_c2r/tools/c2r_a2i_build.sh irmerge /tmp/wt-c1 /tmp/out-c1
bash research/audio_lab_c2r/tools/c2r_a2i_build.sh irint /tmp/wt-c2 /tmp/out-c2
# reconstruct from patch.json only as needed; shred all ppf
```

## L. Recommended owner action

Retain C1 as approved reference. If capacity for A2J is required, review experimental `cmp.w` verifier extension under a **separate** safety review — not a silent production swap. Do not adopt C2 from this phase.

## M. Hardware deployment status

Nothing flashed or merged. P2 BLOCKED.
