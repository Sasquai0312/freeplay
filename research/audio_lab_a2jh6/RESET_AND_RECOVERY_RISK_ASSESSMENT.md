# Ownership, reset and recovery

**Decision [I23–I30].** Preserve separate lifetime boundaries. Ordinary time rollover and project replacement must retain valid owners. A fresh allocator lifetime must abandon old roots before use. Whether all relevant physical restarts cross the demonstrated boundary remains open.

## Why startup owns initialization

In H1G a matching layout and short retained alive_ms could survive a rebuilt heap because the first runtime check saw a later tick. A planted magic or equal pointer value does not prove ownership in the new lifetime [Y23]. H1G1 found no authorized, independently resettable spare word. The apparent stock .bss gap was live, and bytes inside CFW RAM could survive the same reset [S24]. The rejected writable marker remains rejected.

With a retained seed, the verified path runs stock .bss initialization, executes the patched BL at 0x600303a0, clears exactly 256 bytes at 0x20002700–0x200027ff and tail-continues to the original CRT target 0x6015091c exactly once. The original continuation is 0x600303a4. The guarded trace found no out-of-window stub writes or stale heap dereference/free [Y26]. This establishes a fresh CFW root **only for startup through that boundary**. It says nothing about reliable restoration of earlier project contents.

| Event | Evidence | Owner and recovery implication |
|---|---|---|
| Same-lifetime wrap | [C28, C29, C30] | The old condition could abandon 6,560 B and replace a locked UI with an unlocked one. Play+ now uses layout and continues stamping alive_ms. No backward-time ownership reset. |
| Ordinary leave / project change | [N21, N22, N07, C07] | Retire snapshot and preview. The old session can remain allocated. Back cancels pending replacement. Gamma/Delta and dirty Save operated after leave. An injected lock persisted across replacement. |
| Genuine startup through BL | [Y26] | Clear stale roots rather than free old objects. Fresh UI cannot establish whether a prior edit completed. |
| AIRCR and rear reset | [U23, S25] | Authentic behavior unmeasured for both. An architectural expectation does not identify actual board paths or retention. |
| Alternate restart | [H29] | A heap rebuild that skips the wrapper while preserving layout and roots could expose a different or freed object to Pages, UI or Audio. No reachable example established. |
| Reset during acquisition | [H19, U25] | Fresh ownership alone cannot prove controller termination. Retiring before load limits ordinary stale publication but cannot reconcile in-flight storage or previously unsaved work. |

## Strength and limits of the correction

H2A followed cfw_ram.pages → Pages.genesis → UI → session and recorded no rollover-triggered replacement allocations. The lock stayed one and Apply stayed blocked. In its four controlled cycles free heap remained 56,984 B with largest block 54,108 B. H5 E25–E27 recorded four cycles at 56,972 B and 55,300 B on its own fixture. These are separate flat series, not one hardware endurance measurement [C29, C02]. Shared Play RT source retains the backward-time fallback without CFW_STARTUP_OWNERSHIP. That is a source finding, with no H6 rebuild [S29].

The unchanged mod_live time comparison can inhibit modulation between a backward time change and restamping. The probe is synthetic. Actual preemptive audio behavior remains M04 [C29]. No new lock or interrupt mask follows from it.

A successful Fail-4 restore preserved the destination digest and sentinel. Fail-7 deliberately demonstrated the opposite outcome, retained writes and a same-lifetime LOCK [C07, C08]. A new allocator lifetime does not carry a durable recovery record. A fresh unlocked screen cannot clear uncertainty about earlier data. R06 therefore needs an explicit evidence-based owner decision on reconciliation before reliance on affected projects. R02, R03 and R05 independently remain open. No cross-reset waiver is implied.
