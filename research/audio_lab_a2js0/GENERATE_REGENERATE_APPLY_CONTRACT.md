# Generate, Regenerate, and Apply

Checks below are the proposed contract. None were removed from the image.

## Generate

Require a valid completed snapshot, published at the boundary in `CANCELLATION_AND_PUBLICATION_ORDERING.md`.

- If no snapshot is published, start a new analysis. Do not read `vel[]`.
- If a snapshot is published and the source slot, length, sensitivity, and captured tempo grid are unchanged, build the preview from `vel[]`, `root`, `vmin`, `vmax`, and `gate`. Do not call `cfw_sample_get`. Do not load `ch0` or `ch1`.
- If the user selected a different slot, or changed length or sensitivity, drop the snapshot and the preview and start a new analysis.
- If project tempo changed and the project object is still the one captured for this visit, drop the snapshot and start a new analysis. Detect that from the captured `step_frames` and the current project tempo only when that project read is the same visit. Do not re-read the pool rate to discover it.
- A PCM edit or a same-slot replacement after publication does not start a new analysis and does not change `vel[]`.

## Regenerate

Reuse the published snapshot. Do not enter `GA_RUN`. Rebuild the preview from the same `vel[]` with the current root, gate, and velocity range. Shift-click today calls the same `do_generate` as Generate, and the current consume path stores `GA_IDLE`, so the next call starts a new analysis. That is the behavior this contract replaces. The source slot and the analysis parameters still invalidate, as they do for Generate.

## Apply

Require all of the following. A snapshot alone is not enough.

- A preview built from the published snapshot (`prev.valid`, `n_ev`, and `events` agree).
- The preview configuration still matches that preview (length, track, the event count).
- The destination binding still matches (`pattern_id`, `track`).
- The existing destination-pattern staleness check (`dest_fp_hash` against the current pattern steps).
- The existing recovery lock. Apply stays blocked while `recovery` is set.

Apply does not read PCM under this contract, and it already does not read PCM on the current image.

## Checks that exist for historical source-content identity

These become unnecessary for the product once the snapshot contract is implemented. They stay in the image until that implementation.

| Check | Where | Why it is content identity |
|---|---|---|
| `audio_binding_ok` calling `genesis_audio_source_matches` and `cfw_sample_get` after `GA_DONE` | `a2ja_session.patch`, consume path | Refuses a finished analysis when the pool tuple or the tempo formula no longer matches. Under the snapshot contract a later PCM change must not refuse the transcription |
| `genesis_audio_source_matches` in the Apply preflight | `a2i_hardening.patch` | Refuses Apply when the pool tuple changed after the preview. Destination safety does not depend on it |

`audio_binding_ok` also compares `src`, `steps`, and `pad` with the UI. Those three comparisons are analysis-parameter checks, not pool-content checks. They stay, in spirit, as the invalidation rules above. The pool re-read beside them is the part that is content identity.

## Checks that protect memory safety or the destination

| Check | Role | Under the snapshot contract |
|---|---|---|
| `cfw_sample_get` and `same_source` inside `GA_RUN`, before each chunk | Avoid loading after the pool entry's pointers change | Keep. This is acquisition, not snapshot identity. It still does not prove the frames are mapped or unchanged |
| `begin` refusing a bad rate, tempo, or slot | Do not start a run with no readable entry | Keep |
| `dest_fp_hash`, `pattern_id`, `track`, preview length, `prev.valid`, `n_ev` | Destination write | Keep |
| Recovery lock | Do not Apply after a failed native edit | Keep |
| Leave and reset clearing the preview and the snapshot flag | Do not consume a result from a dead visit | Keep. The snapshot flag is not in the image yet |

Do not follow `ch0` to decide that a project is still the same project.
