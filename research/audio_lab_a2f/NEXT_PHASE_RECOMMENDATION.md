# A2F next-phase recommendation

**Recommendation: a restricted follow-up (A2G) before any native preflight.** It needs two owner
decisions and one analysis task. The complete feature fits, but only on merged-IR codegen (C1). The
remaining allocation-safety question can only be closed by analysis, not by more code.

## Owner decisions needed

1. **Adopt C1 (merged-IR codegen) as the production build mode for the extension?**

   | Option | Complete Audio Lab (F6) | Without Audio Lab (G6D) | Cost / risk |
   |---|---|---|---|
   | Keep per-file codegen (today) | Does not fit: −408 B | +2212 B | Feature cannot ship without ≥ 408 B of source-level recovery or a feature trade-off; no trade-off was made |
   | **Adopt C1** | **Fits: +260 B** | +2648 B | Build-system change only (`src/patches/f1_build_ir_codegen.patch`). `verify.py` PASS; regression suites pass on F1 and F6. Every future build is one codegen unit, so a code change anywhere can change code layout anywhere |
   | Adopt C1 + C2 (internalize) | Fits: +1040 B | +3784 B | Also needs a change to `verify.py`'s jump-table sizing rule (it can't size one `tbb` in `cfw_lfo_input`). This modifies a safety tool, so it's the owner's call |

2. **Accept a 260 B margin for the Audio Lab?** Any later Audio Lab or Genesis change has to fit into
   it. The measured ways to widen it are below.

## A2G scope (restricted, emulator and static only)

1. **Close the allocation gate (S6).** Resolve the 40 indirect transfers in 18 interrupt handlers
   (`results/isr_alloc_reach.json`). Trace each callback registration site, walk every registered
   target, and confirm that no exception path reaches `fw_operator_new`, `operator new` or `_malloc_r`.
   If one does, move the single allocation under the stock interrupt mask
   (`fw_audio_irq_off`/`on`, as the Slice feature does) and re-measure.
2. **Widen the margin without touching features.** None of these has been attempted; each needs
   targeted and full regressions:
   - source-level consolidation in Genesis: the not-yet-measured candidates listed in
     `GENESIS_FOOTPRINT_RECOVERY.md` (shared parameter controls, repeated strings, dead branches);
   - hiding "seed 42" in the Audio preview header. This is a cosmetic issue found in R2. Fixing it
     costs a few bytes, so it is a trade-off for the owner.
3. **Keep F6 under regression.** R2, the 8-lab-adapted G5C-2 suite, the G6D scale/seed suite and
   `verify.py` on every candidate.

## Only after A2G: native preflight plan (not authorized now)

The physical-device questions that emulation can't answer:

- the wall time of one 4×256-frame slice on the device, and its effect on UI responsiveness and audio
  under load;
- the real heap state (largest free chunk) on a populated project;
- the confirmed Replace path with Audio Lab events. It is linked but was not executed; it is the G3A
  restore-verified path.

No flashing, release or merge is recommended by this phase.
