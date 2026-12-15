# Ownership invalidation analysis

## Question A — Does unsigned millis rollover clear persistent CFW ownership?

**Yes**, on the unchanged H1G3 corrected image.

Controlled near-wrap + SysTick advancement causes `cfw_ram_check` to observe `now < alive_ms`, zero the 256-byte `cfw_ram` window, re-publish `CFW_RAM_LAYOUT` (`0xCF080100`), and stamp a new `alive_ms`. The pages root at `cfw_ram+0xfc` is cleared; Genesis UI and Audio Lab session pointers become unreachable from CFW roots.

Forward-jump control (H2-15) keeps the same pages/UI chain, proving the effect is wrap/backward-time detection, not “large timestamp” alone.

## Question B — Which live allocations become unreachable?

At full Audio Lab DONE state (inventory + H2-05/06/12), **six** CFW-owned heap objects remain allocated and unreachable:

| Magic | Object | Chunk size |
|---|---|---|
| `PTS1` | Slice points | 148 |
| `PAG1` | Pages state | 212 |
| `COL1` | Colors | 1 956 |
| `MOD1` | Mod | 928 |
| `GEN1` | Genesis UI | 3 224 |
| `GAA1` | Audio Lab session (hybrid 84 B payload) | 92 |
| **Total** | | **6 560 B** |

Historical A2H PCM-era total was **7 728 B** (session chunk 1 264). Hybrid session shrinks the leak by ~1 168 B. **Do not reuse A2H session sizes as current measurements.**

Objects still pass the newlib-nano in-use test after wrap (no CFW free). Pages/mod/colors are often re-created during the same `run_ms` window by ordinary owners; Genesis UI/session are re-created only on reopen/generate.

## Question C — Replacement allocations?

**Yes.** After wrap, a new pages object appears at a new address during idle main-loop activity. Re-entering Genesis allocates a new `GEN1`; first Generate allocates a new `GAA1`. H2-12 shows Generate after wrap reaches `DONE`, `nev=7`, hash `882377695`.

## Non-rollover control

H2-01 idle without wrap: same pages pointer, ownership retained.

## Evidence class

Actual UI emulator execution with controlled timer seed. Not authentic 49-day hardware. Native allocator lifetime continuous across the wrap (no Reset_Handler).
