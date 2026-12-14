# Regression

No prototype source was edited. Historical expected results were not changed.

## Executed on this image

| Suite | Result | Class |
|---|---|---|
| Production `check_code` via `research/audio_lab_c2s/tools/c2s_verify_static.py` | 0 errors, 0 TBB-related errors | Static. Finished 8:59 PM America/Phoenix, December 13, 2026 (`2026-12-14T03:59:36Z`). Log SHA-256 `09465aaaabe3ebf8642c3def9591865c2b3527d1a2ab443d32d67d7318a03352` |
| `verify.py` | unchanged, `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d` | The verifier was not weakened |
| Hybrid UI Generate, preview, Apply, staleness, recovery, exit | recorded in the other reports | Button presses on the emulator. Not helper-only tests |

`check_code` does not open the file, build a preview, or write a pattern.

## Not executed, and why

| Suite | Classification |
|---|---|
| Full `emu_slice` | Not started. The known hang in `c2s_verify_static.py`'s emulator half is unchanged. The static half above is the run that completed |
| `research/audio_lab_c2s/tools/c2s_native_apply_vdev.py` | Retired native-PCM path. It expects cooperative `ST_RUN` analysis of a WAV in the sample pool. It was not retargeted and its expected results were not edited. The hybrid equivalent is `tools/a2jh1a_ui.py` |
| `research/g5c_2/diagnostics/g5c2_interact.py` and the scale/seed harness | Not re-run. They cover the other labs. This phase did not change `genesis_ui.c` (`acab2bd3…`, the A2J-H1 hash). Their historical results are not new evidence |
| Eighth-lab cooperative PCM analysis | The eighth lab on this image is Audio Lab. Its hybrid path is the UI trace. A WAV-stepping analysis was not run and is not a hybrid result |

Helper calls (`genesis_heap_fits`, the `operator new` probe, `diag_fail_at`, the tempo float, the playing-pattern word, and the stock step setters) are labeled as such in the traces. They are not counted as the Generate or Apply workflow.
