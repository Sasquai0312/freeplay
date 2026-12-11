# Phase A2F: behavior-preserving capacity recovery and minimum production footprint

## A. Status and decision

- **Primary decision: `AUDIO_LAB_CAPACITY_RECOVERY_VALIDATED`, conditional on adopting merged-IR codegen (C1).**
  - The complete production-shaped Audio lab (F6) was built as a real image with the production
    linker: extension 63 228 B, feature budget +260 B. The 2048 B reserve is intact and every
    Genesis and FreePlay feature is present.
  - The F6 image passes `verify.py` and every existing emulator suite. The Audio lab demonstrated all
    ten UI-floor behaviors through the real UI in emulation.
  - Without C1, the same feature is 408 B over budget and only the core plus session fits. The result
    would then be `PARTIAL`. Adopting C1 is a build-mode decision for the owner.
- **Readiness: `READY_FOR_RESTRICTED_FOLLOWUP`.** Allocation safety (S6) is PARTIAL: 40 indirect
  transfers in 18 exception handlers are unresolved. The physical-device allocation gate therefore
  stays **BLOCKED**.
- Status: complete. Stopped for owner review. No hardware was used, nothing was flashed or released,
  and nothing was merged.

## B. Git provenance

| Item | Value |
|---|---|
| Branch | `cursor/audio-lab-a2f-capacity-recovery` (owner-specified name) |
| Base | A2E-R `4ce029d3573c98c3805248879a33974b8027f1af` |
| First A2F commit | `4878b05` (S1, measurement tools, A2E reproduction) |
| Integration reference | G6D `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c`, used unmodified in an isolated worktree; candidate changes are kept as patches under `src/` |
| Stock firmware | `PlayPlus_v1.3.0.ppf`, SHA-256 `535a903d…94876`; gitignored, never committed |

## C. Frozen regressions

The A2E baseline was reproduced: G6D image SHA `b2150ceb…`, `verify.py` PASS, Slice/menu 43/43;
AEABI corrected PASS and A2D FAIL; L4c +84 B; L5 −4 B; L5c −20 B; firmware-backed 33/33. A1, A2C, A2D
and the Genesis host suites are unchanged. No frozen reference was modified. Details are in
`FIRMWARE_BACKED_REGRESSION_RESULTS.md` §1–2.

## D. Arithmetic (S1)

The engine's 64-bit hop arithmetic was replaced with 32-bit arithmetic that is exact over the whole
accepted domain. The bounds proof gives a worst-case hop sum of 2 147 450 880, below \(2^{31}\).

- Host: 3125/3125 cases identical; 1 277 934 identity checks with no mismatch.
- ARM: 324/324 cases bit-identical; 64-bit helper calls dropped from 56 936 to 0.
- Firmware-backed: R1 33/33.
- Saving: **212 B** (harness 2666 → 2454 B).

See `ARITHMETIC_EQUIVALENCE_REPORT.md`.

## E. Individual linked results

| Change | Saving | Accepted |
|---|---|---|
| S1 32-bit arithmetic | 212 B | Yes |
| C1 merged-IR codegen, G6D (F0 → F1) | 436 B | Yes, pending the owner's build-mode decision |
| C1 on the complete feature (F6) | 668 B | Yes, as above |
| C2 internalize + globaldce | 1572 B on G6D; 780 B more on F6 | **No**: `verify.py` cannot size a `tbb` table in `cfw_lfo_input` |

Other candidates and their reasons for rejection are in `LINKED_OPTIMIZATION_RESULTS.md` and
`GENESIS_FOOTPRINT_RECOVERY.md`.

## F. Combined savings

The accepted changes recover **880 B** with no overlap (212 + 668). Against the objectives: 500 B is
met; 1024 B and 2048 B are not met with verifier-passing changes. C1 + C2 would reach about 1660 B,
but only if the verifier is changed.

## G. Shared infrastructure (S2)

Audio is the eighth Genesis lab. It produces Genesis events and reuses the existing preview,
destination, Apply confirmation and MIDI Apply path (`genesis_midi_apply_ex`), with no second
copy. See `SHARED_EVENT_INFRASTRUCTURE.md`.

## H. Minimum UI (S4 floor)

All ten behaviors are present in F6 and demonstrated by R2 (26/26):

1. select source
2. parameters
3. MIDI destination
4. bounded analysis
5. progress
6. cancel
7. read failure and invalidation
8. preview without modification
9. explicit Apply confirmation, tested up to an offline boundary only (no native Apply ran)
10. exit without modification

UI floor plus integration cost: 828 B on C1 (F3 → F6). That is 728 B for the UI and the preview/Apply hand-off, plus 100 B for the allocation pre-check. See `MINIMUM_UI_FOOTPRINT.md`.

## I. Complete footprint

| Config | Per-file codegen | C1 |
|---|---|---|
| F3 core + session (core-only fit) | +652 B | +1088 B |
| F6 complete | **−408 B** | **+260 B** |

The reserve is 2048 B in every row. The F6 dependencies are the stock allocator, the existing G6D
sample accessor, three new read-only heap symbols and a 16 B `memset`. There are no placeholders and
no 64-bit helpers. See `COMPLETE_FEATURE_RESOURCE_BUDGET.md`.

## J. Memory and ownership (S5)

- The session object is 1256 B (heap chunk 1264 B). It is allocated once, on first use, after the
  pre-check, and owned by `genesis_ui.audio`. It is reused in place and never freed.
- Genesis UI object +4 B. CFW RAM +0 B. `.data`/`.bss` 0 B. Stack 232 B.
- Work per tick: 4 × 256 frames. Chunk sweep, in emulator instructions per 1024 frames: 64 → 47 884,
  256 → 46 588, 1024 → 46 264. 256 frames was kept: the session object grows by 1 KB per doubling of
  the chunk size for a saving of under 0.5 %.

See `SESSION_OWNERSHIP_REPORT.md`.

## K. Fatal allocation (S6)

- **Unchanged firmware behavior.** The stock allocator's out-of-memory path is fatal; that was not
  changed or bypassed.
- **Pre-check.** A read-only first-fit scan, `genesis_heap_fits`, runs immediately before the single
  allocation. It succeeds only if a free chunk of at least `((n+3)&~3)+8` bytes exists, which
  guarantees the allocation succeeds. If no chunk is large enough, the lab shows "No memory" and does
  not allocate.
- **Remaining race.** An exception handler could still allocate between the check and the
  allocation. Of the 161 vector-table handlers, none reaches the allocator through direct calls or
  through the 29 resolved indirect transfers. However, 40 indirect transfers in 18 handlers are
  unresolved.
- **Emulator evidence.** All 901 allocator calls observed in emulation ran in thread mode.
- **Gate status.** S6 is **PARTIAL**; the device gate is **BLOCKED**.

See `ALLOCATION_SAFETY_REPORT.md`.

## L. Firmware-backed regressions

| Image | `verify.py` | Slice/menu | G5C-2 | G6D scale/seed | Other |
|---|---|---|---|---|---|
| F1m | PASS | 43/43 | 84/84 | 44/44 | |
| F6m | PASS | 43/43 | 85/85 (eighth-lab adaptation; 81/84 unadapted, cycle-position checks only) | 44/44 | R2 26/26; session ARM 29/29 |

See `FIRMWARE_BACKED_REGRESSION_RESULTS.md`.

## M. Gates

| Gate | Result |
|---|---|
| S1 Arithmetic equivalence | PASS |
| S2 Executable recovery | PASS |
| S3 Existing functionality | PASS |
| S4 Complete production footprint | PASS on C1; FAIL on per-file codegen |
| S5 Runtime ownership | PASS (emulator) |
| S6 Allocation safety | **PARTIAL**; device gate BLOCKED |
| S7 Acquisition and DSP | PASS (emulator) |
| S8 Cooperative execution | PASS (emulator) |
| S9 Regression | PASS |

Evidence scopes are in `ACCEPTANCE_GATE_MATRIX.md`.

## N. Readiness

`READY_FOR_RESTRICTED_FOLLOWUP`. Native preflight needs S6 resolved and an owner decision on C1.

## O. Blockers and measured alternatives

| Blocker | Measured alternatives (owner decision; none applied automatically) |
|---|---|
| The complete feature fits only with C1 | (1) adopt C1: +260 B; (2) keep per-file codegen: −408 B, so it cannot ship without a feature or reserve trade-off; (3) C1 + C2 with a verifier change for `tbb` sizing: about +1040 B |
| Unresolved ISR indirect transfers | Resolve the 40 sites statically; or bracket the check and the allocation with the existing `fw_audio_irq_off`/`fw_audio_irq_on` (audio IRQ only; still needs the remaining handlers resolved) |
| 260 B margin is thin | Use C2 after a verifier review; or apply further UI text consolidation in A2G (not measured) |
| PR creation | Possibly blocked by repository permissions; the result of the attempt is reported at closeout |

## P. Next phase

A2G restricted follow-up: owner decision on C1/C2, resolution of the ISR allocation reachability, then
native preflight. See `NEXT_PHASE_RECOMMENDATION.md`.

## Q. Deliverables and reproduction

All deliverables, sources, tests, logs and reproduction commands are listed in `EVIDENCE_INDEX.md`.
Machine-readable summary: `results/a2f_measurements.json`.

## R. Hardware status

No physical hardware was used. Nothing was flashed. No owner-flashable build exists. No native Apply,
pattern write or sample write ran. Every runtime result is from emulation of the real stock image,
and instruction counts are not device times.
