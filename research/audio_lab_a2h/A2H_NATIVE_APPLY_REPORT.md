# Audio Lab A2H: native Apply validation and final offline safety closure

**Evidence scopes:**
- **S:** static analysis of the stock v1.3.0 code and the CFW build;
- **E:** firmware-backed emulator, i.e. the virtual Play+ running the real stock and CFW machine code;
- **H:** host;
- **D:** physical device.

**A2H has no D evidence.** No emulator result is promoted to device behaviour, and emulator instruction
counts are not converted to device times.

## A. Phase status and decisions

| Item | Value |
|---|---|
| Phase | A2H complete; stopped for owner review |
| Native Apply | **`AUDIO_LAB_NATIVE_APPLY_OFFLINE_VALIDATED`**: pattern-data level, emulator, F6g. MIDI transmission NOT_TESTED |
| Offline safety | **`AUDIO_LAB_OFFLINE_SAFETY_PARTIAL`**: H6, H8 and H9 are PARTIAL. The Apply results do not offset them |
| Hardware readiness | **`READY_FOR_P1_DIAGNOSTIC_BUILD_REVIEW`**: owner review of a proposed read-only diagnostic only. Nothing is built, flashed or run. **P2 and the device allocation gate stay BLOCKED** |
| Hardware deployment | None (§V) |

The gate-by-gate basis is in `ACCEPTANCE_GATE_MATRIX.md`.

## B. Git provenance

| Reference | Full commit |
|---|---|
| A2G (A2H base) | `aa2d33c9cfb0c33fb8059f1c4666a7b7aa23e72c` |
| G6D | `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c` |
| A0 | `e46de7a442afc7cb4e66a64c8a73ca2c29e9328f` |
| A1 | `76eeccabbd41d41d4f08aec8c37acb3d0e93b744` |
| A2A | `3fb8eebbda5086cd9c3d50512826ba16d6d576cb` |
| A2B | `a0fbf7113f4e51def88ff405f9e43fb60d768ad4` |
| A2C-R | `16034d6daacf069a0a7217c195cfc9a4c504535b` |
| A2D-R | `7ddb777ae8d8a8881b05cd9f1835afd88725e9e2` |
| A2E-R | `4ce029d3573c98c3805248879a33974b8027f1af` |
| A2F | `601e9a8bbb68842e299307f2f0ed576d3cb1b029` |

- **A2H branch:** `cursor/audio-lab-a2h-native-apply-validation`.
- **Worktrees:** isolated, detached at G6D, under `/tmp/a2h-wt/` (F6g; F6h at a second, deeper path;
  F1a).
- **G6D clone:** clean before and after (`results/baseline/g6d_tree_status_after.txt`).
- No unrelated Genesis branch was merged.

## C. Frozen baseline results (§5)

| Item | Result |
|---|---|
| F6g and F6h (C1, two paths) | Byte-identical, SHA-256 `0aea6919…5e6e`, the same as A2G; 63 256 B, +232 B above reserve |
| F1a | `774de1e7…`, the same as A2G; 60 840 B, +2 648 B |
| `verify.py` | Unchanged (`30019d8d…`); PASS 43/43 on all three |
| Frozen A1, A2C, A2D (host) | Pass; reports differ only in timing lines (`frozen_rerun_timing_diff.txt`) |
| Genesis host suite (G6D) | Pass |
| A2E firmware-backed | 33/33, identical to the committed A2E results |
| A2G heap check / session | 26/26 / 29/29 |
| S1 equivalence / ARM differential | 3 125 cases identical / 324/324 |
| Genesis emulator suites | F6g seven-lab 81/84, with the 3 expected lab-cycle failures, identical to A2G; F1a 84/84; scale/seed 44/44 on both; eight-lab 85/85 |
| A2G R2 | 31/31 |

**Harness-change review.** A2G made two changes to its emulator harness.

1. **Remembered menu position.** The stock menu reopens on its last row. Navigation therefore first
   turns 24 single detents up to reach the top, then counts down. This is a precondition step, not an
   assertion. If navigation lands wrongly, the following checks fail (drawn text, pool contents), so
   the change cannot hide a failure.
2. **Display-command log cap.** The cap was raised from 20 000 to 2 000 000. At the old cap the
   emulator silently stopped recording display commands. Positive text checks would then fail, and any
   "text absent" check would falsely pass. R2 records 42 631 commands, so the old cap would have
   blinded its later checks. The new cap was reached to about 2 %. The A2H cases make no "text absent"
   assertions.

Both changes improve reliability without weakening an assertion.

## D. Native Apply implementation and test results (§6, §8)

- **Implementation:** unchanged since A2G; no firmware code changed in A2H.
- **Test path:** Genesis → Audio lab → Sample → analysis → preview → Bottom → confirm → real
  `genesis_midi_apply_ex` → stock step setters with one undo edit → readback through stock accessors.
- **Harness:** `tools/a2h_native_apply_vdev.py` and `tools/a2h_cases.py` hook and observe only. The
  writer is never mocked.
- **Destination track:** MIDI track 9.
- **Unrelated content:** another MIDI track and a sample track.

**Final run: 263/263 checks passed across 27 cases plus setup, with 0 failures.**
- **Host time:** 34 min. This is the host's wall-clock time, not device time.
- **Allocation:** every case makes exactly one thread-mode 1 256 B `_malloc_r`. The rollover case makes
  a second one after reopening.
- **Interrupt words:** none of the watched interrupt words is written. Details: `NATIVE_APPLY_TEST_MATRIX.md`, `PATTERN_READBACK_RESULTS.md`,
`results/apply/`.

**Channel preservation (§6).** The adapter `genesis_adapt.c` contains no channel or CC writes; its only
native calls are the step accessor and setters, `fw_step_toggle`, the edit lock and the undo edit (S).
The write audit in every case records only note, velocity, duration, chord and on-state writes inside
the region of the destination (E). Mixed-channel event sets are refused (`GEN_MIDI_ERR_CHANNEL`).

**Edit policy (§8).**
- EMPTY_ONLY on an occupied region returns OCCUPIED. "Replace?" is then confirmed as REPLACE_REGION.
- Cancel changes nothing. Double confirmation and bounce give exactly one Apply.
- Re-applying over its own notes gives an identical pattern.
- On an injected partial failure, the native snapshot restore returns the identical pattern, including
  across the page edge.
- If the restore fails, "Pattern may differ" leads to the recovery lock. **No transactional guarantee is
  claimed.**

## E. Pattern length and readback results (§7)

Readback equals the oracle for:
- lengths 16, 32 and 64;
- first, last, adjacent and middle steps, and steps at the page boundaries 15/16/17, 31/32/33 and
  47/48;
- the 64-event maximum;
- several transients in one step (one event);
- a source longer than the destination (nothing past the end).

The steps outside the region, the other 15 tracks and every track length are unchanged.

There is no 128-step support (by design) and no microtiming. The grids are in
`PATTERN_READBACK_RESULTS.md`.

## F. Edit-policy and collision results (§8, §10)

See §D. In addition:
- an invalid destination (a sample track) is refused before analysis;
- an occupancy change after the preview gives "Stale preview" with no write.

**Findings, reported and not fixed:**
1. The preview fingerprint covers occupancy only, so a note-only change after the preview is not
   detected.
2. Apply is not bound to the source, so after a source change the preview's events are written. No PCM
   is read.

Both are new behaviour against a 232 B margin; owner decision (`PREVIEW_ISOLATION_REPORT.md`).

## G. Preview isolation results (§10)

**H4 PASS (E).** Before the confirmation, nine kinds of operation made zero pattern changes, zero
writer calls and zero native edits, verified against full 16 × 64 snapshots. One confirmation performs
one Apply. Navigation after Apply writes nothing (`PREVIEW_ISOLATION_REPORT.md`).

## H. Scale and chord compatibility (§9)

**H5 PASS.**
- Scale off: written unchanged.
- In scale: written unchanged.
- Out of scale: **written unchanged, not refused.** This is the existing G6D policy for single-note
  output; the native scale filter is not applied by the step data. Owner finding.
- Chord field on the destination: written None with the lock; latent ids in the region are cleared.
- The Genesis Melody lab scale does not affect Audio Lab output.
- No combination produced an unrepresentable value (`SCALE_CHORD_COMPATIBILITY.md`).

## I. MIDI playback evidence and fidelity limits (§11)

| Item | Status |
|---|---|
| Pattern data (pitch, velocity, duration, on-state) | Established by native readback (E) |
| DIN MIDI on LPUART4 | Captured at the register (E, with the transmit model): only 16 × CC 123 at transport start/stop |
| Note messages | **None emitted** in the virtual Play+, for stock-written and Apply-written steps alike |
| USB MIDI | A stub (16 calls), not modelled |
| Physical transmission | **No successful physical MIDI transmission is claimed**; not tested |

See `MIDI_OUTPUT_VALIDATION.md`, which has the full §11 checklist.

## J. Remaining interrupt reachability (§12)

Three of the seven A2G partial sites are now closed exactly:
- the eDMA LPSPI completion (target {`0x600afe49`}, a leaf abort);
- the eDMA SAI TX completion (NULL callback);
- newlib `_raise_r` (the signal table is never written).

All eDMA vectors now reach no allocator. The first-level inventory is 34 resolved and 4 partial:
- vector 116: the GPT1 callable `0x200064c0` has no established writer;
- USB 128/129: first-level targets are exact, but about 100 class-layer sites are over-approximate.

The observed targets are not claimed to be exhaustive (`REMAINING_INTERRUPT_REACHABILITY.md`).

## K. Allocator concurrency assessment (§13)

**Not established; the device allocation gate stays BLOCKED.**
- The stock newlib lock hooks are a single `bx lr`, and nothing masks interrupts in the allocator.
- The Audio Lab's allocation is one thread-mode `_malloc_r` per `cfw_ram` lifetime (IPSR 0 in every
  case).
- NULL-on-failure is not protection against a mid-update interrupt allocation.
- Stock code enables the USB interrupt (NVIC ISER3 bit 17) while the sequencer sends MIDI.

No masking, lock or allocator change was made (`ALLOCATOR_CONCURRENCY_ASSESSMENT.md`).

## L. Heap safety regression results (§14)

The A2G heap-check oracle and session tests reproduce exactly (26/26, 29/29). The §14 items map to the
tests as follows:

| §14 item | Test |
|---|---|
| Signed size | Malformed size ≥ 2³¹, with the size minus the request negative and positive: refused. The A2F unsigned defect is reproduced as a control |
| Alignment | Misaligned pointer refused; the object is 8-byte aligned inside the fitting chunk |
| Block boundaries, arena | Pointer below the arena, at or after its end, and a chunk running past the end: all refused |
| Rounding | `sizeof` 1 256 gives a request of 1 264 |
| Fragmentation, contiguous detection | Differential against `_malloc_r` over 3 000 random heaps: "fits" exactly when one free chunk is at least 1 264 B. Refusals the allocator would serve come only from `sbrk` room (100). No chunk fits when 4 B short |
| Invalid metadata | Size below 12 or not a multiple of 4, descending, overlapping, cycle, next pointer outside RAM: refused. 193 injected walk corruptions are refused or allocated, with no fault |
| NULL allocation | Heap check and session: NULL gives "No memory", never the fatal `operator new` path |
| Injected capacity loss between check and allocation | Heap check: injected race gives NULL, handled |
| Single allocation | Session test, and every A2H Apply case: one 1 256 B thread-mode request |

No destructive exhaustion test was run, no native failure handling was bypassed, and the allocator
behaviour was not changed. **H7 PASS (offline).**

## M. Session rollover findings (§15)

**H8 PARTIAL.**
- **The wrap** (every 2³² ms, about 49.7 days of uptime) is treated as a reset. It zeroes `cfw_ram`.
- **The leak:** 6 CFW-owned heap objects become unreachable, 7 728 B in total (Audio Lab UI and session
  4 484 B). Nothing is freed, so there is no dangling reference.
- **After the wrap,** reopening re-allocates, and analysis and Apply work. A forward jump to 2³¹ keeps
  everything.
- **Alternatives A, B1, B2 and C** were evaluated. None is safe without unverified assumptions, and no
  deallocator was introduced.
- **Pre-existing residual:** an early warm reset, one whose previous `alive_ms` is below the new first
  check time (about 1.96 s virtual), is not detected.

See `SESSION_ROLLOVER_REPORT.md`, which also lists the owner decisions.

## N. Source identity and lifetime findings (§16)

**H9 PARTIAL.**
- **Memory safety:** in every tested pool change (replacement, Delete Unused, re-import, slot shift,
  metadata change), invalidation precedes any further PCM read.
- **ABA:** not reproduced. After the re-import the sample moved from slot 17 to slot 19 at a different
  address. ABA is not excluded, because the identity is a tuple, not a generation; none was invented.
- **NOT_TESTED:** project load or switch, and native background activity.
- **Apply binding:** Apply is not bound to the source.

See `SOURCE_IDENTITY_VALIDATION.md`.

## O. Updated executable and runtime budget (§17)

Unchanged:
- F6g is 63 256 B, +232 B above the 2 048 B reserve;
- F1a is 60 840 B, +2 648 B;
- the Audio Lab overhead is 2 416 B;
- no new static, heap or stack use;
- one 1 264 B heap chunk per lifetime;
- `verify.py` PASS;
- no C2;
- nothing removed.

**No change was accepted** (`LINKED_RESOURCE_RECHECK.md`).

## P. Full regression results (§18)

**H11 PASS.** See §C, plus every A2H Apply case. The three seven-lab failures on F6g are the A2G-known
lab-cycle expectations, which assume seven labs.

## Q. Acceptance gate matrix

| Gate | Result |
|---|---|
| H1 baseline | PASS |
| H2 native Apply | PASS (E) |
| H3 lengths/policies | PASS (E; MIDI tx NOT_TESTED) |
| H4 isolation | PASS (E) |
| H5 scale/chord | PASS |
| H6 interrupts/concurrency | **PARTIAL**: device allocation gate BLOCKED |
| H7 failure handling | PASS (offline) |
| H8 rollover | **PARTIAL** |
| H9 identity | **PARTIAL** |
| H10 placement | PASS |
| H11 regressions | PASS |
| H12 P1 design | PASS (specification only) |

Full basis: `ACCEPTANCE_GATE_MATRIX.md`.

## R. P1 diagnostic specification and recovery plan (§19)

- **Base and probe:** read-only, bounded (1 024 nodes) and fail-closed, on the F1a base with no Audio
  Lab.
- **Reports:** chunk count, total free, largest chunk, `sbrk` headroom, `errno` and the OOM flag, over
  two toasts. A malformed list reports "heap ?".
- **Trigger:** owner action only.
- **Allocation:** none. The 12 virtual calls in the toast redraw must be resolved in review.
- **Recovery:** reinstall 0.2g, or stock through the bootloader.
- **Built:** nothing (`P1_DIAGNOSTIC_SPECIFICATION.md`).

## S. Hardware readiness decision (§22)

**`READY_FOR_P1_DIAGNOSTIC_BUILD_REVIEW`.** The reasons and the rejected alternatives are in
`NEXT_PHASE_RECOMMENDATION.md`.

## T. Remaining risks and recommended next phase

| Risk | Status |
|---|---|
| Interrupt-context allocation (vectors 116, 128, 129) vs thread-mode `_malloc_r` | Open; blocks P2 |
| Rollover leak of 7 728 B per wrap | Open; owner decision |
| Early warm reset not detected (pre-existing) | Open; owner decision |
| Source ABA; Apply not bound to the source; occupancy-only staleness | Open; new behaviour needed |
| Out-of-scale single notes written | Policy finding |
| MIDI transmission unverified | NOT_TESTED offline |
| Real-device heap state | Unknown; P1 would measure it |

Recommended next step: the owner reviews the P1 build, while restricted offline follow-up continues on
H6 (`NEXT_PHASE_RECOMMENDATION.md`).

## U. Deliverables and reproduction

See `EVIDENCE_INDEX.md` for every file, and `results/README.md` for the commands.

## V. Hardware deployment status

Nothing was flashed, installed or run on hardware.

| Image | Status |
|---|---|
| Any owner-flashable image | None produced |
| Candidate `.ppf` | Emulator-only, never committed or uploaded, deleted at the end of A2H |
| Owner samples or projects | Not used or modified |
| Native pattern writes | Only in disposable emulator projects |

The last hardware-validated image remains `1.3.0-FreePlay0.2g`.
