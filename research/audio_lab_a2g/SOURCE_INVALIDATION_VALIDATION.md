# A2G §14: genuine source lifecycle

**Result: established for every pool change the panel can make, and explicitly constrained during an
analysis (static, emulator).**

Two authentic stock-firmware pool changes were driven through the real UI of the virtual Play+ while
an Audio Lab session existed:
- a sample import;
- "Delete Unused Samples".

In both, the cancelled session neither ran nor read PCM. Every later analysis bound to the current pool
entry: it either matched the reference or reported "No sample" before any PCM access.

A change to the pool *during* an analysis cannot be made from the panel. The cases that remain
unreproduced are listed in §4.

Only synthetic fixtures on the virtual SD card were used (the A2E fixtures, from
`make -C research/audio_lab_a2e fixtures`). No owner sample or project was touched. Evidence:
`results/r2_audio_lab_vdev/` (31/31), `tools/a2g_audio_lab_vdev.py`.

## 1. The guard (static, `src/genesis_integration/genesis_audio.c`)

- **`genesis_audio_begin`.** Reads the current pool entry through `cfw_sample_get` (the G6D reader).
  It stores the entry's identity: both channel pointers, channel count and frame count. It refuses an
  empty or invalid entry ("No sample") before the engine is initialised.
- **`genesis_audio_step`.** Calls `same_source` before **every** chunk, that is, before each
  `alr_process` and before the stereo interleave copy. `same_source` re-reads the entry and compares
  the stored identity. A mismatch sets `GA_ERR_CHANGED` and returns before any PCM access.
- **Phases.** The step function runs only in `GA_RUN`. `CANCELLED`, `DONE` and the `ERR_*` phases
  never read PCM.

## 2. Panel reachability during an analysis (emulator, static)

| Question | Answer | Evidence |
|---|---|---|
| Can the source be replaced during analysis? | Not from the panel. While `ST_RUN`, `cfw_genesis_input` swallows every input except Back, and Back cancels | R2 "input other than Back is swallowed while running" (Click, Lab+, Bottom, turns: no change); static |
| Can it be deleted during analysis? | Not from the panel. The Samples menu is reached only by leaving Genesis, and `cfw_genesis_tick` cancels a running analysis as soon as the view is no longer Genesis, before the next step | R2 "exit during analysis" (phase CANCELLED); static |
| Does UI navigation permit these actions with a session alive? | Yes, while the session is cancelled or idle with Genesis closed. Both were exercised | §3 |

## 3. Authentic native pool changes (emulator, stock code)

**Sample import** (Menu → Samples → Load Files or Folders → `a2e_rhy_clean.wav` → new folder → Auto Name).
The session was cancelled mid-analysis on `a2e_rhy_st` (position 5120), then Genesis was closed.

| Observation | Result |
|---|---|
| Stock UI path taken | Drawn: "Load Files or Folders", "SD/Samples", the fixture list, "Load Wav", "Select Sample Folder", "<Add New Folder>", "Loading samples" |
| Pool | Entries 11 and 12 added (both named `a2e_rhy_clean`; the importer creates two entries per load, as in the initial import). Entry array not moved (`0x804d52b4`) |
| Existing entries | Identity of all six fixture entries unchanged |
| Session during the import | Phase CANCELLED → CANCELLED, position 5120 → 5120 (no step ran), no allocation |
| After re-entry | Same session pointer. All six fixtures and the new entry 11 analysed and matched the reference (new entry: 7 events = `a2e_rhy_clean`) |

**Delete Unused Samples** (Menu → Samples → Delete Unused Samples; no confirmation, "Deleting samples"
drawn). This ran after the PCM integrity audit, with the session cancelled again on `a2e_rhy_st`.

| Observation | Result |
|---|---|
| Pool | Entries before: 0–12. After: 0. Removed: 1–12, including slot 9, the cancelled session's source. Nothing changed in place |
| Session during the deletion | Phase CANCELLED → CANCELLED, position frozen, no allocation |
| After re-entry, every former fixture slot (0, 1, 3, 5, 7, 9, 11, 12) | Slot 0 (kept, `a2e_imp_mono`): analysed, "No onsets", as its reference. Every removed slot: "No sample", ERR, no RUN tick, no PCM access |
| Session | Same object; no allocation; all allocator entries in thread mode |

## 4. Brief items

| §14 item | Status |
|---|---|
| Source replacement possible during analysis | No, from the panel (constraint above) |
| Source deletion possible during analysis | No, from the panel |
| UI navigation permits these actions | Only with Genesis closed, which cancels a running analysis; both actions were then performed |
| Sample identity or generation information changes | The pool has no generation counter that the session uses. Identity is (channel pointers, channels, frames). The import left existing identities unchanged; the deletion emptied the entries (frames 0) |
| Invalidation checks run before subsequent PCM access | Yes. Before each chunk (static). Injected mid-analysis change → "Sample changed", `ERR_CHANGED` (R2). After a native deletion, `begin` refuses before any access (R2) |
| Cancellation prevents stale reads | Yes. Position frozen across both native changes (R2) |
| Session cleanup remains correct | Yes. Same object and reset in place; analyses after both changes are correct; one allocation in the whole run |

**Not reproduced; limitations preserved:**
- **Pool changes made by native code other than the panel**, if any exist (for example, deferred
  loading work after the browser closes). These are not investigated. The per-chunk identity check still
  applies to them.
- **Identity reuse (ABA).** A new sample allocated at exactly the old channel addresses with the same
  channel and frame counts would pass `same_source`. Reads would then stay inside a valid buffer of the
  same size, so memory safety is kept, but the content would be the new sample. This was not observed
  and cannot happen while an analysis runs from the panel (§2).
- **Owner projects and device timing.** Not observed (no device evidence).
