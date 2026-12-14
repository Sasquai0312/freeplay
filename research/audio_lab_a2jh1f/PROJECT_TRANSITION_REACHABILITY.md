# Project transition reachability

## Why A2J-H1A and A2J-H1B did not reach File > Open Project

Genesis is opened from the stock menu, item 4. Back from configuration returns 0 and the stock UI closes the view, but the menu that launched Genesis is still the current screen. On that screen button 6 is Enter, not Menu. Pressing it again enters the highlighted row. In the first attempt here, that row was Genesis, and the view came back with `wmode` 7. That is the same state those phases reported. It is not a missing project command.

The sequence that reaches the browser closes that leftover menu with Back until the pattern screen is showing, then opens the menu and enters item 0 (File) and item 1 (Open Project). `flows.enter_item` rewinds to the top before counting, so it does not reuse the Genesis row.

## What was executed

| Transition | How it was reached | Result |
|---|---|---|
| Pattern switch inside one project | Pattern id stored as 1, then Apply | Project name stayed `Project`. Apply refused the preview. This is not a project replacement |
| Menu while Genesis is open | Button 6 on a valid preview | Project stayed `Project`. File did not open. Preview stayed valid |
| Normal leave | Back from configuration | `wmode` 0, snapshot phase `CANCELLED`, preview and hash cleared |
| File > Open Project | Menu, item 0, item 1, after the leftover menu was closed | Save question, then `/Projects` |
| Cancel the save question | Button 3, labeled No | Browser stays on `SD/Projects`. Name stays `Project` |
| Cancel the browser | Back three times | File menu, main menu, pattern screen. Name stays `Project` |
| Load Gamma | Highlight `/Gamma` (two rows down from `/..`) and button 9 | Name becomes `Gamma01`. Log says `Opening project` |
| Load Delta | One row down from `/..`, button 9 | Name becomes `Delta01` |
| Open `/Nope` | Three rows down, button 9 | Name becomes empty. No separate failure screen |
| Leave while a preview is valid, while confirmation is armed, and while recovery is set | Back, after confirmation is cancelled by the first Back | The tick runs the existing retire path |

The audio object pointer stayed `0x20046648` across the Gamma load. The project load does not free it. The leave tick sets its phase to `CANCELLED`.

## While Genesis is open

`cfw_genesis_input` returns 1 for the menu button, pads, and the lab keys. The File menu cannot start until Back from configuration returns 0. The executed project loads all happened after that leave, and the retire tick had already run. No load in these sessions changed the project name while `wmode` was 7.

## Direct calls, not executed as separate paths

A scan of Thumb `bl` sites in `0x60080000..0x60180000` found:

| Target | Site | What the bytes show |
|---|---|---|
| Project init `0x600cd09c` | `0x600d3186` | The call returns into the same function. This matches the Open path that logged `Opening project` |
| Project init `0x600cd09c` | `0x60102b32` | A second direct call. This phase did not execute it and does not name it as a timer, an interrupt, or a USB callback |
| Placer `0x600ca5fc` | `0x600caa16` and `0x600ccc0a` | Two direct calls. Sample placement during a load is the executed one. The other site was not identified further |

There is no basis here for another project-loading mechanism. The second init call is a limit on coverage, not a demonstrated bypass. Indirect calls were not enumerated.

## Failure and cancellation are different

Cancellation is the save question's No, and Back out of the browser. Both left the name as `Project`.

Opening `/Nope` used the same Open key as Gamma and Delta. The name became empty and the pattern screen returned. No failure dialog appeared. That is a completed Open of a bad folder, observed once, not a separate failure handler. No preview was live in that session, so it does not show a stale Apply.
