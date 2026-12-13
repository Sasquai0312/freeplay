# Snapshot semantics proposal

Status: not adopted. This file is the owner-review text Architecture B needs. Implementing it would change the validity contract.

## The proposal

A run that reaches `GA_DONE` has already folded the frames into `vel[64]`. Those bytes, plus the root, velocity range, and gate captured when the preview is built, are the transcription. Generate and Apply would use that result without requiring the live pool tuple to still match.

Source and configuration must still be valid through acquisition: `begin` refuses a bad slot, rate, or tempo, and `same_source` still runs before every chunk. A phase other than `GA_DONE` is not a snapshot. `GA_CANCELLED`, `GA_ERR_*`, and a `vel[]` from a run that never finished are not publishable.

Apply would still reject a stale destination: pattern id, track, length, and `dest_fp_hash` stay mandatory. The notes are independent of the sample. They are not independent of the pattern they were aimed at.

## What the existing object already contains

No second buffer is required. `vel[]` is inside the 1,256-byte session. `alr_process` does not keep the PCM pointer. The session would still contain `ch0` and `ch1` as historical copies. Under this proposal those copies would not be loaded and would not be consulted at Apply.

## Policy choices that are not implied

| Question | This proposal does not decide it |
|---|---|
| May the snapshot survive a sample replacement after `GA_DONE`? | That is the point of B. Applying the notes after the sample changes would be allowed. |
| May it survive leaving Genesis? | A2J-A currently destroys the preview on leave. Keeping that rule is compatible with B and limits the snapshot to the visit. |
| May it survive a project change? | No evidence says the session is safe across a project load. A snapshot should not be defined as project-durable until that load is traced. |
| May it survive a reset? | No. An undetected early warm reset can leave a stale object. Publication still requires a session created in this boot after a successful `cfw_ram_check`. |

## What B does not fix

- A byte change, a free, or a voice read during `GA_RUN`, especially between `same_source` and the load, or across later ticks.
- The empty malloc locks.
- The early warm-reset gap.
- Project load during the run.

If the owner wants the notes to remain a promise about the live sample, B is the wrong product, and the demonstrated SI3 miss stays open with no verified detection mechanism.
