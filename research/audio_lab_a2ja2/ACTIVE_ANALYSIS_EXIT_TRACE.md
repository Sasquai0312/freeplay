# Active analysis exit

The A2J-A 15 ms click (SL12, repeated here as SI9) reached `PREV` / `IDLE` before leave. It did not show an exit during `GA_RUN`.

SI10 samples the session and only presses Back after `phase == RUN` and `st == RUN`. The pacer interval is a harness setting (`k=80`). The production image is unchanged. No timing constant in the firmware was edited.

## SI10 order

Recorded in `results/si/SI10.json` on container `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c`.

| Step | What was read |
|---|---|
| Before Back | `st=RUN`, `phase=RUN`, `wmode=7`, `n_ev=0`, `lab=7`, `asrc=17`, session `0x2004e3d0`, magic `0x47414131`, UI `0x2004d738` |
| Back, still on the view | `phase=CANCELLED`, `st=CFG`, `wmode` still 7. The input handler cancelled and stayed in Genesis. |
| Leave after that cancel | `wmode=0`, phase still `CANCELLED`. Extension allocations 0. Stock malloc entries 10. `sbrk` `0x2005ca4c` before and after. |
| Reopen Audio Lab | Same UI and same session. Phase still `CANCELLED`. `n_ev` still 0. |
| Generate | `PREV`, 4 events. The cancelled analysis was not reused as a finished result. |

`cancelled_on_back` is true: cancel happened while the view was still Genesis, before the leave tick.

## What this is

This is observed cancellation of the Audio Lab stepper. `genesis_audio_step` runs from `cfw_genesis_tick` on the main loop. The Back handler calls `genesis_audio_cancel` on the input path and stores `GA_CANCELLED` when the phase is `GA_RUN`.

## What this is not

The channel pointers stay in the session after cancel (`bound_src` remains 17). This trace does not show that a stock sample voice has dropped the same PCM. Playback coexistence is still an open concurrency dependency, recorded in the acceptance matrix under JA2-13.

## Leave tick while the sample is still `GA_RUN` (SL6)

SL6 is a second path. After Click, one sample read `phase=RUN`, `st=RUN`, `wmode=7`, `n_ev=0`, session `0x2004e3d0`. The harness then destroyed the view. The leave record is `phase=CANCELLED`, extension allocations 0, stock mallocs 10. Reopen Generate reached `PREV` with 4 events, and the session phase after that Generate was `IDLE`.

SL6 does not press Back first. The cancel is the leave tick. SI10 presses Back first and shows cancel while `wmode` is still 7, then the leave. Together they are the two exits that were actually observed in `GA_RUN`.

## Rapid exit and reentry (SI9)

Click with `after_ms=15`, then leave. The sample taken immediately after the click was already `phase=IDLE`, `st=PREV`. `saw_run` is false. Leave: extension allocations 0, stock mallocs 10. Reopen phase `IDLE`. The next Generate reached `PREV` with 4 events.

So a fast click on this sample finishes before the leave gesture. SI10 is the run that actually caught `GA_RUN`.

## Generate after cancellation, and reuse

SI10's post-cancel Generate produced a new preview (4 events, `PREV`) from a session that was `CANCELLED` with `n_ev=0`. SI11 is the positive control for same-visit reuse of a still-bound `GA_DONE`, reported in the regression file. Repeated cancel-and-reuse is SI10's leave plus the following Generate, one cycle. A second cancel cycle was not run as its own case; the leave tick and the Back handler are the same cancel store, and SI10 already shows both in order.
