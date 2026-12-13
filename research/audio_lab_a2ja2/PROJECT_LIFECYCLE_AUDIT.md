# Project lifecycle audit

SL5 stays `BLOCKED`. Authentic project-load testing is not available in this harness, and no project-load hook was added.

## What is verified

The open project lives in `/workspace`. Saved copies live in `/Projects/<name>/`. Stock Save copies stock project files. FreePlay side files sit beside them. Source: `docs/FIRMWARE_NOTES.md` and `research/g0/02_architecture_map.md`.

`cfw_sample_get` reads `project + 0x418`, the pool. The project pointer is `ctx + MENU_CTX_PROJ`. The open name is `project + 0x2c` (`PROJ_NAME`). The folder string is `project + 0xe4` (`PROJ_DIR`).

`Menu > File > Delete Project` (`cfw/src/delproj.c`) deletes a folder under `/Projects`. The comment and `cfw/tests/vdev_delproj.py` both say `/workspace` is untouched. Deleting the saved copy of the open project is allowed. That path does not replace the pool and does not, by itself, invalidate an Audio Lab session.

`cfw/vdev/flows.py` can open the sample browser and load wavs into the open project. It has no project-open gesture.

## Can a project load skip the Genesis leave tick?

Not observed. The leave tick runs from `cfw_genesis_tick` when `wmode` is no longer Genesis or the view is dead. A stock project load that closes the pattern screen would pass that tick. A load that swaps the project object while `wmode` stays Genesis would not. No such load was executed, so neither ordering is a measurement.

The `genesis_ui` object and the 1,256-byte session live in `cfw_ram.pages` and the heap, not in the project object. They remain reachable after the widget is destroyed. They are not keyed by a project id. If a future load frees the pool and keeps the session, the channel pointers captured at `begin` dangle. Comparing a project name after following those pointers is the unsafe order. This phase does not do that.

## Earliest verified invalidation point

For transitions that leave the Genesis view, the earliest verified point is the leave tick: it cancels `GA_RUN`, retires `GA_DONE`, and clears the preview. That point has been measured for Back and for the menu-close style leave in the SL harness. It has not been measured for a project load.

While the view stays open, the earliest verified invalidation of a finished analysis is `audio_binding_ok` on the next Generate, or `genesis_audio_source_matches` on Apply. Both use the pool tuple. Neither knows which project owns the pool.

## Evidence a later phase would need

A trace of one authentic project load, or a named stock function with its address, showing in order: whether the Genesis view closes, whether `cfw_genesis_tick` runs while `wmode` is not Genesis, whether the project object pointer changes, whether the pool pointer changes, and whether old channel pointers remain mapped. Until that trace exists, project replacement with the same sample indices is `BLOCKED`, not a passing identity claim.
