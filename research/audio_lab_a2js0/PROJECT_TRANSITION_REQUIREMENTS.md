# Project transition requirements

## What the contract requires

A project transition invalidates the snapshot and the preview. A completed snapshot does not keep a destination valid. `dest_fp_hash`, `pattern_id`, and `track` name a pattern in the project that was open when the preview was built. Apply across a project change must fail closed even if the snapshot transcription is still meaningful.

The first release does not retain snapshots across projects and does not add a snapshot store.

## What was verified

The leave tick in `cfw_genesis_tick` runs when `v->magic != VIEW_MAGIC`, `v->wmode != WMODE_GENESIS`, or `cfw_view_alive` fails. On that path A2J-A cancels `ST_RUN`, retires `GA_DONE`, clears `prev.valid` and `dest_fp_hash`, and moves `ST_PREV` or `ST_CONFIRM` back to `ST_CFG`. Emulator leaves (SI9, SI10, SL1, SL6) observed the preview drop and no extension allocation. That is coverage for a transition that drops the Genesis view.

## What is not verified

A project load that keeps the Genesis view alive, or that replaces the pool without failing the view check, was not executed. SI5 and SL5 are BLOCKED for that reason. The harness loads WAVs into the already open project (`load_samples` in the flows). `delproj.c` deletes folders under `/Projects` and does not replace `/workspace`. There is no project-open button sequence in the Audio Lab harness.

So:

| Question | Result |
|---|---|
| Are such bypass transitions possible? | Not shown, and not shown to be impossible. The view check is the only implemented boundary |
| Can acquisition stay active across one? | Not tested. If the view stays Genesis and `st` stays `ST_RUN`, the next tick will call `step` |
| Can a completed snapshot survive? | The current image has no snapshot flag. A held `GA_DONE` survives until leave, a parameter change, or a failed binding check. A load that skips leave would leave it |
| Can destination bindings survive incorrectly? | Yes, on any path that does not clear `prev.valid`, `dest_fp_hash`, and `pattern_id`. Leave clears the first two. A skipped leave would not |
| Is leave handling sufficient? | Sufficient for exits that fail the view check. Not a proof about loads that do not |
| Which native boundary could invalidate Audio Lab? | The verified one is the view check at the start of `cfw_genesis_tick`. A pool rebuild that does not pass through it is untraced |

## Tooling limit

Authentic native project loading cannot be exercised with the current harness. The missing fixture is a gesture that opens a different project the way the stock File menu does, against a card that contains two projects, while Audio Lab is in `GA_RUN` and again while a snapshot or preview is held. The emulator can mount an SD image. It has not been given that gesture. This phase does not add one.

Until that trace exists, project invalidation stays specified and unimplemented. Do not follow `ch0` to test a project identity.
