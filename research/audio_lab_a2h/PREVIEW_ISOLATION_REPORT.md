# A2H §10: preview isolation

**Result: H4 PASS (emulator).** No operation before the explicit confirmation changed any pattern data.
After every operation listed below, the harness compared a full snapshot of all 16 tracks × 64 steps
(on-state, note, velocity, duration, chord) with the state before. Each comparison showed zero changes,
zero calls of the native writer `genesis_midi_apply_ex` and zero native edits (`cfw_edit_begin`). The
single confirmation performed exactly one Apply.

One limitation is reported as a finding. The preview's staleness check records **occupancy only**. A
note-only edit inside the confirmed region, made after the preview and before Apply, is not detected
(`stale_note_only`).

## 1. Operation-by-operation (`isolation` case, 32-step destination, `a2h_edges`)

| # | Operation | State after | Pattern unchanged | Apply calls | Native writes |
|---|---|---|---|---|---|
| 1 | Select source | CFG | yes | 0 | 0 |
| 2 | Configure Phrase, Root, V.min, V.max, Gate % and Sens | CFG | yes | 0 | 0 |
| 3 | Analysis started (paced so that progress is visible) | RUN | yes | 0 | 0 |
| 4 | Analysis progress | RUN | yes | 0 | 0 |
| 5 | Analysis cancelled (Back) | CFG | yes | 0 | 0 |
| 6 | Re-analysis to preview | PREV | yes | 0 | 0 |
| 7 | Preview page 2 | PREV | yes | 0 | 0 |
| 8 | Preview page 1 | PREV | yes | 0 | 0 |
| 9 | Parameter change after the preview (drops the preview) | CFG | yes | 0 | 0 |
| 10 | Analysis again, then the confirmed Apply (empty region) | CFG | changed, as confirmed | 1 | yes |
| 11 | Rapid navigation (12 alternating page turns), leaving Genesis and re-entering after Apply | — | identical to after Apply | still 1 | no further write |

Evidence: `results/apply/final/case_isolation.json` (`ops`).

## 2. The other §10 situations

| Situation | Case | Result |
|---|---|---|
| Exit with a preview pending (Back) | A2G R2, rerun in A2H (`results/baseline/r2/`) | "Back leaves the preview without modification" (snapshot) |
| Source invalidated during analysis | `failed_analysis` | "Sample changed"; Bottom does nothing; zero changes |
| Empty or unreadable source | `failed_analysis` | "No sample"; zero changes |
| Empty transcription | `empty_result` | "No onsets", error state; Bottom does nothing; zero changes |
| Destination is not a MIDI track | `invalid_destination` | "Need MIDI track" before analysis; zero changes |
| Parameter change after preview | `invalid_destination` and `isolation` | Preview dropped; Bottom then gives "Generate first"; zero changes |
| Destination occupancy changed after the preview | `stale_destination` | "Stale preview"; preview dropped; no native write |
| Destination note changed after the preview, occupancy unchanged | `stale_note_only` | **Finding: not detected.** The confirmed replace overwrites that step, as the confirmation said. Occupancy-only fingerprint (`capture_fp` / `fp_same`) |
| Confirmation rejected | `policy_cancel_repeat` | Bottom → "Replace? Apply again", Back → "Replace cancelled", state PREV; zero changes |
| Repeated or bounced confirmation | `policy_cancel_repeat`, `bounce_empty` | Exactly one Apply; the second press gives "Generate first" |
| Bottom after a completed Apply | `policy_cancel_repeat` | "Generate first"; zero changes |
| Source changed after the preview | `source_changed_after_preview` | **Finding: Apply is not blocked.** It writes the previewed events; no PCM read (`SOURCE_IDENTITY_VALIDATION.md`) |
| After a `fw_millis` wrap | `rollover_wrap` | Bottom does not reach the old preview; zero changes |
| Recovery lock after an unrestored failure | `partial_failure` | "Recovery required"; no Apply entry; zero changes |

## 3. Scope

- **Emulator only (E).** The UI, the Genesis code and the native writer are the real firmware code in
  F6g. The input events are injected.
- Unrelated tracks: a second MIDI track and a sample track were pre-filled with disposable content. Both
  are checked in every Apply case (15 tracks × 64 steps unchanged) and in the isolation snapshot.
- No owner project or sample was involved. The project is a disposable emulator project.
