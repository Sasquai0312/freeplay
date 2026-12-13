# Stale-analysis reproduction

Frozen image: `c2noj_keep` container `4485aa14846ca020181290f01e0e5e18a3cb4b4ade790a75e64f78da09fb70e0`, commit `cf73079b8c874903039c9542d7430ddce1dce9f3`.

Corrected image: `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c`.

Harness: `research/audio_lab_a2ja/tools/a2ja_lifecycle.py`. Traces: `results/frozen/` and `results/corrected/`. Every row below is an emulator run. None of it is a physical-device result.

Authentic means the stock sample menu, Genesis buttons, and the encoder. Synthetic means the harness wrote RAM.

| ID | Kind | Frozen C2-A | Corrected |
|---|---|---|---|
| SL1 | Authentic. Analyze, leave, reopen, Generate. | `PREV`, new analysis (“Analyzing” ran), same 4 events, same UI `0x2004d738` and session `0x2004e3d0`. Leave phase `IDLE` because the preview had already consumed `GA_DONE`. Extension allocs 0, 10 stock mallocs, `sbrk` stayed `0x2005ca4c`. | Same. Leave phase `IDLE`, extension allocs 0, 10 stock mallocs, same `sbrk`. |
| SL2 | Synthetic. While closed, frame count −1, then Generate. | `PREV`, 4 events both times. Phase was already `IDLE`, so this is a new `begin`, not a leftover `GA_DONE`. A one-frame shrink did not change the onset set. | Same shape. The binding check rejects the new frame count, so Generate has to start again. The stored toast window is the preview footer, not the earlier “Analyzing” line. |
| SL3 | Authentic encoder, new sample, no leave. | Preview drops (`CFG`, `n_ev` 0). Next analysis is a different event list (4 then 7). Bound slot stays 17 until the new `begin`. | Same. |
| SL4 | Synthetic in-place PCM xor, then Apply. | Apply wrote. No “Stale preview”. | Apply still wrote. Content identity is not implemented. |
| SL5 | Project change. | `BLOCKED`. No verified project-load gesture. The session is not keyed by project. | `BLOCKED`. Same. |
| SL6 | Authentic. Start analysis, leave before it finishes. | Leave phase `CANCELLED`, extension allocs 0, 10 stock mallocs, `sbrk` unchanged. Reopen reaches `PREV`. | Same. |
| SL7 | Authentic. Preview, leave, reopen, Apply. | Reopen is `CFG`, `n_ev` 0. Apply says “Generate first”. | Same. |
| SL8 | Authentic. Preview, encoder changes the sample, Apply. | `CFG`, `n_ev` 0, Apply says “Generate first”, no write. | Same. |
| SL9 | Authentic. Preview, destination pad toggled, Apply. | No write. “Stale preview”. Existing destination hash. | Same. |
| SL10 | Authentic. Three analyze / leave / reopen cycles. | Same UI object and same session object every visit. Leave returns to `CFG` with `n_ev` 0. | Same. |
| SL11 | Authentic. Empty slot fails, leave, reopen on a real sample. | `ERR`, then `PREV` with 4 events. | Same. |
| SL12 | Authentic rapid Click (15 ms) then leave. | The click had already reached `PREV` / `IDLE` before leave. The in-flight window before the leave tick was not observed. Leave extension allocs 0, 10 stock mallocs. | Same observation. |
| SL_UNCONSUMED | Synthetic track poke so `do_generate` returns before consume, then Generate without leaving. | Phase stays `DONE`. The next Generate builds `PREV` with no “Analyzing”. | Same. The binding is still the current sample, so a finished analysis inside the same visit is still consumed. |
| SL_LEAVE_DONE | Same synthetic hold, then an authentic leave, then Generate. | Leave leaves phase `DONE`. Reopen is still `DONE`. The next Generate consumes it with no “Analyzing”. Extension allocs 0, 10 stock mallocs. | Leave sets phase `CANCELLED`. The next Generate analyzes (`consumed_without_analyzing` false) and reaches `PREV`. Extension allocs 0, 10 stock mallocs. |

`SL_LEAVE_DONE` is the stale pathway the correction closes. `SL_UNCONSUMED` is the same-visit reuse the policy still allows, because the source binding has not changed and the view has not closed.

The harness byte recorded as `prev_valid` (UI offset 139) read 0 while `st` was `PREV` and `n_ev` was 4, so that byte is not used as evidence. Preview validity is taken from `st`, `n_ev`, and the Apply toast.

## Commands

```
VPLAY_DIR=/tmp/a2h-vplay python3 research/audio_lab_a2ja/tools/a2ja_lifecycle.py \
  /tmp/a2ja-frozen/c2noj_keep.ppf --out /tmp/a2ja-sl-frozen
VPLAY_DIR=/tmp/a2ja-vplay python3 research/audio_lab_a2ja/tools/a2ja_lifecycle.py \
  /tmp/a2ja-img/a2ja_session.ppf --out /tmp/a2ja-sl-corrected
```

The frozen container was reconstructed for the run and is not an install candidate. The corrected image is not an install candidate either.
