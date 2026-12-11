# A2H native Apply test matrix

**Harness:** `tools/a2h_native_apply_vdev.py` with the cases in `tools/a2h_cases.py`.
- **Image:** F6g (`0aea6919…5e6e`), the A2G candidate, unchanged.
- **Project:** a disposable emulator project on a fresh virtual SD card that holds only the synthetic
  fixtures (`tools/gen_a2h_fixtures.py`; A2E fixtures). Each case starts from the same post-import snapshot.
- **Destination:** MIDI track 9 (index 8). Unrelated content is a second MIDI track and a sample track.

Every Apply case runs the full production path:
1. Open Genesis on the Audio lab, then select the source (`Sample`) and configure.
2. Analyse; check the preview against the S1 reference; check that the preview made zero pattern changes.
3. Press Bottom, and confirm when the region is occupied.
4. The **real `genesis_midi_apply_ex`** runs and makes native writes through the stock step setters, with
   an undo edit.
5. Read the destination back through the stock step accessors and compare it with an oracle built from
   the documented EMPTY_ONLY and REPLACE_REGION semantics.

The writer is not mocked. The harness only observes it: hooks on `genesis_midi_apply_ex`,
`cfw_edit_begin`, the stock step setters, `_malloc_r` and `operator new`.

**Standard checks in each Apply case:**
- the destination length, set with the stock Track Length knob;
- configuration;
- preview equals the reference;
- the preview made zero changes;
- the "Applied N" toast and state CFG;
- readback equals the oracle;
- 15 unrelated tracks × 64 steps unchanged;
- destination steps outside the region unchanged;
- track lengths and source PCM unchanged;
- write audit: only the destination, only inside the region, only note, velocity, duration and chord;
- entry through `genesis_midi_apply_ex` with one undo edit "Genesis";
- the only Audio Lab allocation is the thread-mode 1 256 B session;
- no emulator fault.

| Case | Brief | Fixture → length, policy | Specific checks | Result (final run) |
|---|---|---|---|---|
| `l16_edges` | §6, §7, §11 | `a2h_edges` → 16, empty | Steps 0, 1, 7 and 15 (first, adjacent, middle, last); playback capture | PASS |
| `l32_edges` | §7 | `a2h_edges` → 32, empty; Root 48, V 105..120, Gate 50 % | 7 events across the page boundary (15/16/17, 31); preview paging | PASS |
| `l64_edges` | §7 | `a2h_edges` → 64, empty | 13 events at 0, 1, 7, 15, 16, 17, 31, 32, 33, 47, 48, 62, 63 | PASS |
| `l64_dense_max` | §7 | `a2h_dense` → 64 | Maximum: 64 events, every step on | PASS |
| `l16_multi` | §7 | `a2h_multi` → 16 | Several transients in one step become one event per step | PASS |
| `l16_long_capacity` | §7 | `a2h_long` (9 s) → 16 | Source longer than the destination: nothing beyond step 15 | PASS |
| `l64_long_capacity` | §7 | `a2h_long` → 64 | Transients at steps 64 and 70 produce no event | PASS |
| `empty_result` | §8, §10 | `a2e_imp_mono` (A2E impulse fixture; the engine finds no onsets) → 16 | "No onsets"; Bottom does nothing | PASS |
| `policy_replace` | §8 | `a2h_multi` → 16 over existing notes | EMPTY_ONLY returns OCCUPIED, then "Replace?", then confirmed REPLACE_REGION. Readback equals the replace oracle | PASS |
| `policy_cancel_repeat` | §8, §10 | same | Back cancels with zero changes; a double confirmation gives one Apply; Bottom after Apply gives "Generate first"; re-applying over its own notes gives an identical pattern | PASS |
| `bounce_empty` | §8 | empty region | Two Bottom presses 50 ms apart give one Apply | PASS |
| `failed_analysis` | §10, §16 | `a2h_multi`; then an empty slot | "Sample changed" (injected identity change); "No sample"; zero changes | PASS |
| `invalid_destination` | §9, §10 | sample track 1 | "Need MIDI track" before analysis; a parameter change drops the preview | PASS |
| `stale_destination` | §10 | occupancy change after the preview | "Stale preview"; no native write | PASS |
| `stale_note_only` | §10 | note-only change after the preview | **Finding:** not detected (occupancy-only fingerprint) | PASS (finding confirmed) |
| `source_changed_after_preview` | §10, §16 | source change after the preview | **Finding:** Apply not blocked; writes the preview events; no PCM read | PASS (finding confirmed) |
| `partial_failure` | §8 | replace over existing notes; `diag_fail_at` stages 4, 5, 13, 7 | Stages 4/5/13: writes, then the snapshot restore ("GenesisRestore"); pattern identical; "Apply failed"; preview kept. Stage 7 (restore fails): "Pattern may differ", recovery lock, "Recovery required"; **no transactional rollback claimed** | PASS |
| `partial_failure_page_edge` | §8 | 64 steps, failure at the first write at step ≥ 16 | Writes on page 0, then restore; identical | PASS |
| `scale_off` | §9 | filter off, Root C#4 | Written unchanged | PASS |
| `scale_match` | §9 | scale 1 on C, filter on, Root C4 | In scale (stock `fw_chord_in_scale`); written unchanged | PASS |
| `scale_conflict` | §9 | scale 1 on C, filter on, Root C#4 | **Finding:** out of scale, not refused, stored as 61 | PASS (finding confirmed) |
| `chord_destination` | §9 | destination steps with chord ids, plus a latent id | Written chord None, locked; latent ids in the region cleared | PASS |
| `genesis_scale_ignored` | §9 | Genesis Scale 3 set in the Melody lab | Audio Lab events unchanged | PASS |
| `isolation` | §10 | `a2h_edges` → 32 | 9 pre-confirmation operations with zero changes; one Apply; navigation after Apply makes no write | PASS |
| `rollover_wrap` | §15 | `a2h_multi` → 16 | Wrap: `cfw_ram` zeroed; 6 objects (7 728 B) leaked, not freed; no dangling reference; reopen re-allocates; analysis and Apply correct | PASS |
| `rollover_forward_jump` | §15 | same | Control: a jump to 2³¹ keeps everything | PASS |
| `identity_aba` | §16 | `a2h_multi` replaced on a private card copy; Delete Unused; re-import | Importer loads the new bytes; ABA (identity reuse) observed or not; a new analysis binds to the current content | PASS (ABA not reproduced; observation) |

The final counts per case are in `PATTERN_READBACK_RESULTS.md` (generated by `tools/a2h_summarize.py`)
and `results/apply/final/a2h_native_apply.json`.

## Not covered

| Item | Why |
|---|---|
| 128-step destinations | Not supported, by design (brief §7); the eight-lab suite checks "native 128 unavailable" |
| Microtiming | Not supported: onsets are quantised to whole steps |
| MIDI note transmission | NOT_TESTED: the vdev does not emit step notes (`MIDI_OUTPUT_VALIDATION.md`) |
| Physical device | Not authorised |
| Native pool changes outside the panel during an analysis | Not investigated (A2G residual) |
