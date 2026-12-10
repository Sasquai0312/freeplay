# R8 — Genesis executable footprint recovery

## Constraint

Do not remove Genesis labs/features. Do not modify production baseline in A2C. Do not weaken Alpha 2 hardening. Any cut needs independent regression.

## Prior measured recovery (historical — G5E)

From `research/g5e/03_optimization_experiments.md` / accepted opts:

- Already on `-Oz`, function/data sections, custom `link.py` GC of unreachable extension sections
- Outlining + dead-section removal recovered thousands of bytes in that era
- LTO ~−308 B past outlining — **rejected** (complexity)
- `-Os`/`-O2` caused cave overflow — rejected
- Tip feature budget at G6D: **2212 B** after 2048 reserve

## A2C actions

- No production CFW edits
- No new Genesis size campaign in this branch
- Projection: reclaiming enough tip space for full A1 (5686+ B) would need **>3.4 KiB** beyond current feature budget — larger than typical micro-opts left after G5E/G6D, without feature removal

## Thumb measurement status here

Host lacks ARM `ld.lld`; cannot re-measure linked Genesis delta in this environment. Object-level A1/A2C sizes recorded under `results/`.

## Verdict

Further Genesis shrinkage is **possible in principle** but **not evidenced as sufficient** for complete A1 without feature removal or reserve policy change (both disallowed as silent A2C moves). Prefer compact engines over hoping for large Genesis recovery.
