# Project transition reachability

## Entry points that were executed

| Entry | When it runs | Observed result |
|---|---|---|
| File > Open Project, top-level menu 0, item 1, action string `0x6007fae8` loaded at `0x600ea01c` | After a sample import, the project is dirty | Save question, then the `/Projects` browser |
| File > Open Project | Clean boot snapshot, no sample imported | Browser only. No save question. `/Projects/Gamma` can be highlighted |
| Left-bottom key, button 3, labeled No | Save question is up | Question closes. Browser stays. Project is not saved and not loaded |
| Left-top key, button 0, labeled Yes | Save question is up | Question stayed up in the text log and the browser moved to the card root. The load did not run |
| Right soft key, button 9, labeled Open | `/Gamma` highlighted, question already dismissed | Project load. Name becomes Gamma01. Placer runs for slot 0 |
| Samples > Delete Unused, menu action `0x600e6bb0` | Two tail samples present | Those slots leave the pool. This is not a project load |
| File > New Project, item 0 | Save question still up | Pool unchanged. Load not completed |

`0x600cd09c` is the project initializer reached once Open proceeds. `0x600cd090` loads the `workspace` path. The sample install call into the placer is `0x600caa16`.

Delete Project in `cfw/src/delproj.c` removes `/Projects` directories. It was not used. It does not load a project and it does not touch `/workspace`.

## While Genesis is open

Not executed. The stock PPF has no Genesis view. The frozen Audio Lab image (`74461dbe…`) was not found, so PL12 cannot be run.

Static record from earlier phases, not re-tested here: while the Genesis view is alive, `cfw_genesis_input` returns 1 and the stock UI handlers return before their normal action. That is an input swallow of the menu path. It was established on the Audio Lab image in A2J-A2 and A2J-S0, and this phase did not execute that image. A stock project load does not show that the swallow still holds, and it does not show what a load would do to Audio Lab state if the swallow did not hold.

## Other windows

| Window | What was seen | What that is |
|---|---|---|
| During the import, delete, and playback runs | No project initializer and no placer except the import's own placement | Absence of an observed load. Not a proof that no other caller exists |
| After the save question is cancelled with No | The browser is ordinary UI again. Open then loads | The question is not itself the load |
| Before a Genesis leave tick | Not testable here | The stock image never enters Genesis |
| Deferred or non-UI caller | No load ran except the Open soft key | The direct BL into the placer from project install is `0x600caa16`. This phase did not find a timer or IRQ that calls it. That scan was the import and project-init neighborhood, not every indirect call in the image |

Verified exclusion and "did not run in this session" are different. The menu path is verified on the stock image: Open Project, No, then Open on a highlighted project. Exclusion of that path while Genesis owns input is prior static and prior Audio Lab evidence, and it is not a result of this image.
