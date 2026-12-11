# A2H §17: linked resource recheck

**Result: unchanged. A2H accepted no firmware change, so no capacity was consumed.** The A2G candidate
F6g stays at **63 256 B**, **+232 B** above the full 2 048 B reserve. It was rebuilt in A2H from two
isolated worktrees: `/tmp/a2h-wt/F6g`, and F6h at a different path. Both builds are byte-identical to
the A2G reference.

| Build | Configuration | Image SHA-256 | Extension | vs reserve | `verify.py` | Same as A2G |
|---|---|---|---|---|---|---|
| F6g | A2G candidate, C1 | `0aea6919…5e6e` | 63 256 B | +232 B | PASS 43/43 | yes |
| F6h | A2G candidate, C1, second path | `0aea6919…5e6e` | 63 256 B | +232 B | PASS 43/43 | yes |
| F1a | G6D, C1 | `774de1e7…be7e` | 60 840 B | +2 648 B | PASS 43/43 | yes |

Evidence:
- `results/baseline/image_sha256.txt` and `results/baseline/build_provenance/`;
- `verify.py` run by `build.py` (report `.md`) and again standalone (`results/baseline/verify_*.txt`).

Overhead and runtime budget, unchanged from A2G:

| Item | Value |
|---|---|
| Audio Lab overhead | F6g − F1a = 2 416 B |
| Static RAM | `cfw_ram` layout `0xcf080100` is unchanged; no new static data |
| Heap | One 1 256 B request (a 1 264 B chunk) per `cfw_ram` lifetime. Every A2H Apply case observes exactly this one allocation in thread mode |
| Stack | No new frames; A2H added no code |

`verify.py` is unchanged (`30019d8d…`) and the reserve is unchanged. C2 was not used, and no feature was
removed.

## Changes considered in A2H and their capacity

| Candidate change | Accepted | Capacity effect |
|---|---|---|
| Rollover correction (§15, options A, B1, B2, C) | No: none is safe without unverified assumptions (`SESSION_ROLLOVER_REPORT.md`) | 0 B |
| Source generation counter (§16) | No: forbidden to invent or appropriate one | 0 B |
| Native-scale refusal outside the Chord lab (§9) | No: that is new behaviour beyond A2H's scope, so it is reported instead | 0 B |
| Preview fingerprint widened to notes (§10) | No: that is new behaviour, so it is reported instead | 0 B |
| Interrupt masking, heap lock (§13) | Forbidden by §24 | — |
| P1 probe (§19) | Specification only. It would go into the F1a configuration, which has 2 648 B above the reserve, never into F6g, which has 232 B; its size is to be measured in a P1 build review | not built |

The 232 B margin is therefore still the whole remaining budget for any later Audio Lab change. Any
fix that a later phase accepts for the findings above must be measured against it.
