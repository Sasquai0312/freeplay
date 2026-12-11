# A2H §16: source lifetime and identity

**Result: H9 PARTIAL.** Memory safety of PCM access holds in every tested pool change:
- every chunk revalidates the identity tuple before reading;
- an invalidated source stops the analysis before any read;
- a new analysis binds to the current entry.

Two limits remain, and both are reported rather than fixed:
1. **Identity is a tuple, not a generation.** `same_source` compares the pool entry's channel pointers,
   channel count and frame count. A different sample that lands at the same PCM address with the same
   shape would pass the check. A2H tried to construct that case with the stock importer and did **not**
   reproduce it: the importer gave the re-imported sample a new address. This shows ABA is not trivially
   reachable through Delete Unused followed by a re-import. It does not show ABA is impossible.
2. **The preview is not bound to the source.** Apply writes the preview events and does not revalidate the
   source. A source change after the preview does not block Apply (finding below). That is memory-safe,
   since Apply reads no PCM, but the written notes describe audio that is no longer in the pool.

No native generation counter was invented or appropriated, and no source PCM was modified. The ABA
experiment changed only a synthetic WAV on a private copy of the disposable emulator card.

## 1. Identity mechanism (unchanged since A2G)

`genesis_audio.c` `same_source()` reads the pool entry through `cfw_sample_get(ctx, src, &s)` and compares
`s.ch[0]`, `s.ch[1]`, `s.channels` and `s.frames` with the values captured at `genesis_audio_begin`. The
check runs before every PCM chunk. A mismatch ends the analysis with "Sample changed" before any read.

## 2. Experiments (emulator; F6g; disposable synthetic project)

| Case | Pool change | Result | Evidence |
|---|---|---|---|
| `failed_analysis` (part 1) | Source invalidated while the analysis runs: the harness writes the pool entry's frame count to frames − 1 for 200 ms, then restores it. This is injected entry metadata; the PCM is untouched | "Sample changed", state ERR; no PCM read after the change; Bottom writes nothing | `results/apply/final/case_failed_analysis.json` |
| `failed_analysis` (part 2) | Empty pool slot selected | "No sample" before any PCM access; Bottom writes nothing | same |
| `source_changed_after_preview` | Source entry changed after the preview, before Apply. The same injected frame-count change is held across the Apply press. The PCM hash is unchanged | **Finding:** Apply is not blocked. It writes the previewed events. No PCM read, no session use and no allocation at Apply | `case_source_changed_after_preview.json` |
| `identity_aba` | On a private card copy, `/Samples/a2h_multi.wav` is overwritten in place with the `a2e_rhy_clean` bytes (same size, same 345 clusters). Then the stock "Delete Unused Samples" runs, then the stock importer reloads the fixture names | See §3 | `case_identity_aba.json` |
| A2G R2, rerun in A2H | A stock import and a stock deletion while a session exists | Unchanged from A2G: the frozen session stays frozen; later analyses bind to the current entry | `results/baseline/r2/` (31/31) |

## 3. ABA attempt in detail

| Step | Observation |
|---|---|
| Before | Slot 17 = `a2h_multi`, identity (`0x80ac2f7c`, 1 channel, 88 200 frames), PCM = `a2h_multi` |
| Card | The file now holds `a2e_rhy_clean` (identical length 176 444 B; same cluster chain) |
| Delete Unused | Every fixture entry is removed. Slot 0 (`a2e_imp_mono`) is kept: it is used by the project |
| Re-import | Every fixture name is back. `a2h_multi` is now in **slot 19**, identity (**`0x80ae043c`**, 1, 88 200); its PCM is the `a2e_rhy_clean` bytes |
| Identity reuse | Only slot 0 has the same tuple before and after, and it holds the same sample (it was never deleted). No old tuple designates different PCM |
| ABA | **Not reproduced.** The re-imported sample got a new PCM address, and the identity tuple differs |
| New analysis of the re-imported entry | Binds to its current content: the preview equals the reference for `a2e_rhy_clean` (7/7 events) |

Observation (not a guarantee): in this sequence the stock pool placed new PCM after the old address instead
of reusing it. A2H did not analyse the pool allocator. Reuse after other sequences, such as heavy deletion
or a project reload, is not excluded.

## 4. Coverage of the §16 list

| Pool event | Status | Evidence |
|---|---|---|
| Sample replacement (same file name, different bytes) | Tested: the stock importer loads the new bytes into a new location | `identity_aba` |
| Sample deletion | Tested: stock "Delete Unused Samples" (A2G R2 and A2H) | `identity_aba`, R2 |
| Sample re-import | Tested: the stock importer, same names and order | `identity_aba` |
| Pool slot reuse | Observed: entries shift; `a2h_multi` moved from slot 17 to 19. The Audio Lab selects by slot, so a reused slot holds a different sample. The analysis binds to it correctly, and an existing session for the old slot is invalidated by the tuple check | `identity_aba`, R2 |
| Descriptor reuse (same PCM address) | Not observed in the tested sequence. The only tuple present both before and after is slot 0, which was never deleted and holds the same sample | `identity_aba` |
| Sample metadata change (frame count) | Tested by injection: detected before the next read | `failed_analysis`, `source_changed_after_preview` |
| Project loading and project switching | **NOT_TESTED** in A2H. Leaving Genesis cancels an analysis (A2G), and the menu path to project load leaves Genesis, so an analysis cannot span a project load from the panel. The identity of a preview across a project load is not examined | — |
| Native background activity | **NOT_TESTED.** No native background task that modifies the pool was identified statically, but none was searched for exhaustively | — |
| Native generation or identity information | None found in the pool entry used by `cfw_sample_get`: channel pointers, channel count, frame count and name only. None invented or appropriated | S |

Conservative restrictions that would prevent unsafe access without a generation counter:
- (a) cancel any analysis on every exit from Genesis, which is already done;
- (b) check the identity tuple before every PCM chunk, which is already done;
- (c) bind Apply to the tuple at confirmation time, which is not done and would be new behaviour;
- (d) a cheap content fingerprint of the first and last PCM chunk, which is not done and would be new
  behaviour.

Items (a) and (b) are what keep the current design memory-safe. Items (c) and (d) are owner decisions
against the 232 B margin.

## 5. Residual risk and what would close it

| Residual | Effect if hit | Closure (not done in A2H) |
|---|---|---|
| ABA at the identity level: same address, same channel count and frame count, different PCM | An analysis that spans the change would mix old and new audio. That is memory-safe: the pointers are valid and the lengths equal. A pool change during an analysis is impossible from the panel (A2G: input is swallowed; leaving Genesis cancels). Native pool changes outside the panel were not investigated | A content check, such as a hash of the first and last chunk, would detect it. But that is new behaviour and costs capacity (232 B margin). Owner decision |
| Apply after a source change | The written notes describe the old audio | Binding the preview to the identity tuple at Apply time would be new behaviour, also within the 232 B margin. Owner decision |

## 6. Gate H9

**PARTIAL.** Source lifetime is memory-safe in every tested case (E). Identity is a tuple, not a
generation. ABA was attempted and not reproduced, but it is not excluded. The preview is not bound to its
source at Apply.
