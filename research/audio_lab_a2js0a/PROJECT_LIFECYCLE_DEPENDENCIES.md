# Project lifecycle dependencies

Only the parts that can invalidate an acquisition or a published snapshot.

| Question | Result |
|---|---|
| Can a project operation invalidate an active PCM buffer? | The bump reset would, by moving the cursor to `0x80000000` and allowing reuse. Its only direct caller is boot. A project load was not executed, so an indirect call is not excluded |
| Can it bypass the Genesis leave tick? | A load that replaces the project without leaving the view would not run the leave path that retires `GA_DONE`. No such load was executed. UI interception covers the panel gestures that were tested. It does not cover a path that never enters that panel |
| Can an invalid completed snapshot survive? | The specified contract invalidates on a project change. The live image does not, because the load cannot be hooked until it has been seen. A2J-S0 left this open |
| Can it invalidate the destination binding? | The destination hash is session state. A new project that keeps the same native addresses would pass an address check and fail a project-identity check. Address reuse is what the bump reset allows |
| Can it reuse native addresses? | After a reset, the next bump starts at `0x80000000` again. Without a reset, the next bump continues from `0x81ffee80` in the snapshots in hand. Which of those a project load does is the open question |

The harness limitation is unchanged. There is no project-open gesture. `load_samples` imports into the project that is already open. `delproj` deletes folders under `/Projects` and does not install a different `/workspace`. A cursor read across a real load is the experiment. It cannot be run until that gesture exists.

UI interception is not project-lifecycle closure.
