# Recovery-lock lifecycle across rollover

## Finding (secondary; established)

When millis rollover invalidates CFW ownership while a Genesis UI is recovery-locked, a **newly allocated** Genesis UI in the **same native allocator lifetime** starts with `recovery == 0` (unlocked). The abandoned locked object remains allocated with `recovery == 1` but is unreachable from `cfw_ram.pages`.

This is a **recovery-lifecycle defect**, distinct from ordinary byte leakage.

## Evidence (H2-09)

1. Fail-7 style lock: diag poke `7` + Apply → `view.recovery == 1`, `st == 2`.
2. Near-wrap + SysTick wrap → CFW roots cleared; old UI `0x2004d670` still has recovery byte `1`.
3. Re-open Genesis → new UI `0x2004fe98`.
4. Pointer-chain read (`pages → genesis + OFF_RECOVERY`) on the **new** UI: **`recovery == 0`**.
5. Harness `lab.view()` magic-scan can prefer the abandoned `GEN1` still in RAM and report `recovery == 1` — that is a **locator artifact**, not production ownership. Production uses the pages slot.

See `evidence/H2-09.json` (`new_chain.recovery` vs `new_view.recovery`).

## Distinctions required by brief

| Event | Allocator lifetime | Recovery expectation |
|---|---|---|
| Genuine startup via `cfw_reset_init` | New (`.bss` heap reset) | Fresh UI; prior lock not meaningful |
| Normal Genesis leave | Same | Policy as implemented (leave/cancel paths) |
| Project replacement | Same | Separate policy |
| **Counter rollover without reset** | **Same** | **Lock must not silently disappear for a replacement UI if policy requires it** — currently it does |

## Policy

Do not silently redefine recovery policy. This phase documents the defect; it does not change firmware.

## Classification

Supports primary decision toward correction feasibility: any ownership-preserving wrap fix also prevents this unlock-by-abandonment path. A recovery-only patch without fixing wrap abandonment would be incomplete.
