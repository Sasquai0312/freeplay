# Regression fixture requirements

These totals are the A2J-A2 records. This phase did not re-run them and did not rebuild the image. They are not a new 263/263 and not a new 49/49.

| Suite | Recorded result | What must be true to repeat it |
|---|---|---|
| `check_code` | 0 errors | Production `verify.py` SHA-256 `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`, the A2J-A patch JSON, stock `PlayPlus_v1.3.0.ppf` SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`, and `link.map` from that link. |
| `tbb` / `tbh` | 0 | `count_tbb.py` on that same patch JSON. The image was built with `-fno-jump-tables`. |
| Emulator | 43/43 | `emu_slice.py` against container `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c`. `target.h` beside `target.json` must define `CFW_VERSION_STRING` as `1.3.0-FreePlay0.2h`. Without that header the expected string falls back to `1.3.0-cfw1` and one check fails. |
| Scale and seed | 44/44 | `g6d_scale_seed.py` from the G6D tree, `VPLAY_SNAP` of this image, `link.map` beside the PPF. |
| Frozen G5C-2 | 81/84 | The seven-lab script. Failures are `tap wrap to melody`, `back on turing`, and `focus evolve`, because the seventh Top lands on Audio. Same three as A2F and A2J-A. |
| Eighth-lab adaptation | 85/85 | The temporary eight-lab script. It is not a replacement for the frozen script. Do not add the totals. |
| Apply | 257/258 | Full `a2i_native_apply_vdev.py` with the A2E and A2H fixtures. This run’s `sd.img` did not contain `/Samples/a2h_multi.wav`, so `identity_aba` died in `Fat32._lookup` before the firmware re-import checks. |
| Identity ABA | 9/9 | The same harness with `--only identity_aba` and `VPLAY_DIR` whose `sd.img` was built with the fixture WAVs. Result: slot 17 to 19, pointer `0x80ac2f7c` to `0x80ae043c`, `aba` false, `PREV` with 7 events of `a2e_rhy_clean`. |
| Hard subset | 48 PASS lines, 0 FAIL | Labels inside the 257/258 log: `l16_edges` 15, `policy_replace` 15, `stale_destination` 4, `stale_note_only` 4, `source_changed_after_preview` 4, `isolation` 6. |
| Separate 49-case process | NOT RUN | C2-A’s 49/49 was 48 labeled lines plus the shared fixture-import setup check. That setup passed inside the full log. No second process printed `49/49`. |

Allocation-failure and recovery-lock cases live inside the Apply harness (`failed_analysis`, `partial_failure`, `partial_failure_page_edge`), not in a third total. The `(1256, 0)` lines are in that log.

SI and SL traces are under `research/audio_lab_a2ja2/results/`. Repeating them needs the reconstructed container, `link.map` beside it, and the imported snapshot that contains the ten fixtures. The container was shredded after A2J-A2 saved the logs. Rebuilding it is outside this phase.

Do not point `emu_slice` at a `target.json` that has no `target.h`. Do not point `identity_aba` at a fresh empty card.
