# Computational cost report

## Methodology

Host `CLOCK_MONOTONIC` around frozen `al_analyze` / `al_pitch_yin` (`tools/cost_runner.c`). **Not** Play+ wall time. Emulator instruction counts: not collected (PPF/unicorn missing).

## Results (`results/cost_report.txt`)

| Case | host_ms (illustrative) | Notes |
|---|---:|---|
| 1 s percussion rhythm | ≪1 | Pitch skipped |
| 4 s bass E2 melody | ~400 | YIN-dominated |
| 8 s C4 | ~796 | ~linear in duration |
| 16 s A2 | ~1596 | ~linear |
| 2 s C1 sustained | ~197 | |
| 2 s dense transients rhythm | ≪1 | |
| YIN 2048 × 200 calls | ~0.81 ms/call | Microbench |

Rough host melody cost ≈ **2.2 µs/frame** here — **not transferable** to M7.

## Complexity

- Energy/onset: O(N)
- YIN per probe: O(W²) with W≤4096
- Map: O(K notes)

## Device timing

**UNKNOWN.** Watchdog UNKNOWN. Do not schedule from audio IRQ.
