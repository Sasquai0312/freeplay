# Architecture comparison

None of these designs is adopted. The owner has to approve any change to the validity contract. Sizes below are marked measured or estimated. Nothing in this phase was linked, so every new footprint is an estimate.

## Architecture A — live-bound analysis

This is the firmware that exists. A finished analysis may be consumed only while the slot, length, sensitivity, pool tuple, and tempo formula still match. Apply repeats the tuple check and the destination check. PCM bytes are outside the check.

To make A detect the demonstrated byte edits, the program would need a native revision that A2J-A2 did not find, or a content read. The content read was refused: `same_source` only proves the pool entry still stores the same address, and a scan of that address is not an atomic snapshot. Coverage of a partial hash would still miss an arbitrary edit.

A does not become safe by more of the same tuple check. The tuple check is already present and the SI2–SI4 misses went through it.

## Architecture B — immutable analysis snapshot

Once phase is `GA_DONE`, `vel[]` is the analysis. Preview events are built from it. Later Generate and Apply would not ask the live sample to still be the same object. Destination staleness stays mandatory.

This fits the object that already exists. `alr_state` does not hold a PCM pointer. No extra session RAM is required to stop consulting the pool after `GA_DONE`. Executable size was not measured. The change is a policy at the two call sites that re-read the pool (`audio_binding_ok` and `source_matches` on Apply), so it is unlikely to need a large addition. That sentence is an estimate, not a link map.

B does not make acquisition safe. The frames must still stay mapped and be the frames the engine reads during every chunk of `GA_RUN`. A cancelled or partial `vel[]` must not be published. B does not say the snapshot survives Genesis exit, a project change, or a reset. Those are separate policy choices. A2J-A already drops the preview on leave. Keeping that drop does not require the snapshot to outlive the visit.

## Architecture C — single-visit transcription

Require a new `GA_RUN` for every Generate, and allow Apply only for the preview just built in that visit. A2J-A already enforces the visit boundary for leave. C would also drop the same-visit reuse that SI11 still allows.

C shrinks how long a preview is retained. It does not shrink the acquisition window. If the frames can change during `GA_RUN`, a fresh analysis has the same exposure. Workflow cost is re-analysis on every Generate, including a second click in the same visit. The musical result can still be a transcription, with no held preview across clicks.

No extra RAM. Code size unmeasured and likely small, because `audio_retire_done` already exists.

## Architecture D — restricted alpha envelope

An alpha may ship only if the program refuses the unsafe cases, not if the manual tells the player to avoid them.

What the program can already refuse: empty slot, bad rate, bad tempo, a tuple change between chunks, a destination edit, a leave, a cancel. What it cannot refuse: a byte edit under a stable tuple, a project load that never closes the view, a voice that shares the frames, an early warm reset.

D as a tightening of A does not exclude the demonstrated stale Apply. An alpha that claimed “the notes match the sample” would be false under SI3. An alpha that claimed “these notes are the transcription we finished, and the sample may change afterwards” is Architecture B, and it needs an owner decision rather than a restriction hidden inside A.

Continued deployment blocking is the recommendation until that decision exists. D does not open a safe envelope on the current contract.

## Comparison

| Question | A live-bound | B snapshot after GA_DONE | C fresh every Generate | D restricted A |
|---|---|---|---|---|
| PCM lifetime | Through Apply, for the tuple. Bytes unenforced after `GA_DONE`. | Through the last chunk of `GA_RUN` only. | Same acquisition window as A, no held reuse. | Same as A. |
| Source mutation | Tuple edits detected. Byte edits demonstrated as missed. | Byte edits after `GA_DONE` would be allowed on purpose. Byte edits during `GA_RUN` still missed. | Same miss during the run. Later edits cannot hit a held preview. | Does not close the demonstrated miss. |
| Cancellation | Phase gate. Pointers remain stored and are not loaded. | Same gate. Partial `vel[]` stays unpublished. | Same gate. | Same gate. |
| Project transition | Untested. A load that skips leave can leave a stale pool. | Still untested during `GA_RUN`. After `GA_DONE`, Apply would not follow the sample. The session object can still dangle across a reset. | Same acquisition exposure. | Cannot be enforced. |
| Allocator concurrency | Unchanged stock residual. One malloc. | Same. Snapshot does not allocate. | Same. | Same. |
| Reset | Session trust fails on an undetected early warm reset. | Same, if the snapshot lives in the session. | Same. | Same. |
| Extra RAM | 0 measured. A content scan would add code, not a second object, and was not designed. | 0. `vel[64]` is already in the 1,256-byte object. | 0. | 0. |
| Executable footprint | Current image 63,284 measured. A new check is unmeasured. | Unmeasured. Estimate: a small edit at two checks, not a scan. | Unmeasured. Estimate: small. | 0 if no new code. Then the hole remains. |
| Further allocation | None in the current image. | None. | None. | None. |
| Workflow | Same-visit reuse, Apply of a held preview, leave drops it. | Apply of the finished transcription even if the sample later changes. Leave policy stays a choice. | Every Generate analyzes again. | Current workflow, with a claim the program cannot keep. |
| Musical usefulness | Transcription tied to a live sample it cannot actually watch. | A finished transcription can be applied as notes. It is not a live monitor of later edits. | Same transcription, more waiting, no held preview. | Same as A, plus an overstated promise. |
| Native reverse engineering still required | A revision id or a safe content read. The id was not found. | Who can free or write the frames during one `GA_RUN`. Not a post-completion id. | The same acquisition question. | Nothing new, and the hole stays. |
| Regression risk | Further checks can disturb SI11 and the 204-byte margin. | Changing Apply’s source check is a contract change. Destination tests must stay. | SI11 would fail on purpose. | Shipping A as an alpha repeats SI3. |
| Hardware still required | Heap under playback, voice coexistence, real import. | Same, scoped to the acquisition window and to reset. | Same. | Does not remove the hardware gate. |

A is not selected by inertia. B is not selected because the content scan is hard. B is the design that matches the data the engine already keeps, and it still leaves acquisition, reset, and the allocator residual open. The owner has to choose it before any of those residuals are researched under a new contract.
