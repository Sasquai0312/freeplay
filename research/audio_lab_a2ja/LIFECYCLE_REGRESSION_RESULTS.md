# Lifecycle regression results

Corrected image `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c`. Every result is an emulator result. No physical lifecycle run was performed.

## Baseline suites

| Suite | Result | Evidence |
|---|---|---|
| Production `check_code` | 0 errors, 0 `tbb`-related | `results/suites/check_code.log` |
| `verify.py` identity | `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d` | same log |
| `emu_slice` | 43/43, exit 0 | `results/suites/emu_slice.log` |
| Native Apply, full harness | 263/263, 2031 s, exit 0 | `results/apply/apply_full.log`, `results/apply/a2i_native_apply.json` |
| Apply staleness subset | All labeled checks in the C2-A hard set passed (48 PASS lines, 0 FAIL), the same labeled count as the C2-A hard log. The harness total that C2-A reported as 49/49 includes the shared fixture-import setup check, which passed inside this 263/263 run. | same Apply log: `l16_edges`, `policy_replace`, `stale_destination`, `stale_note_only`, `source_changed_after_preview`, `isolation` |
| G5C-2, frozen seven-lab suite | 81/84. The 3 failures are `tap wrap to melody`, `back on turing`, and `focus evolve`. The seventh Top tap lands on Audio. Same three checks as the A2F Audio Lab run. | `results/suites/a2ja_g5c2_interact.log` |
| G5C-2, eighth-lab adaptation | 85/85, exit 0. Adds the Audio tap, then the original wrap. | `results/suites/a2ja_g5c2_8lab.log` |
| Scale and seed | 44/44, exit 0 | `results/suites/a2ja_g6d_scale_seed.log` |
| Analysis fixtures, allocation-failure, recovery lock | Inside the 263. Includes `failed_analysis`, `partial_failure`, `partial_failure_page_edge`, and the `(1256, 0)` allocation checks. `identity_aba` reached `PREV` with 7 events matching the PCM the pool actually held (`a2e_rhy_clean`). That run did not reproduce an ABA tuple (`aba` false). | Apply log |

`source_changed_after_preview` still toasts “Stale preview” and writes nothing. That case pokes the pool frame count; it does not go through the encoder. The encoder path drops the preview first and Apply then says “Generate first” (SL8). Both paths write nothing.

## Lifecycle scenarios

See `STALE_ANALYSIS_REPRODUCTION.md`. On the corrected image:

- SL1, SL3, SL6, SL7, SL8, SL9, SL10, SL11 still complete a legitimate analysis or a legitimate refusal.
- SL_LEAVE_DONE: leave changes `GA_DONE` to `CANCELLED`, then Generate analyzes again and reaches `PREV`. Frozen C2-A consumed the held `GA_DONE` with no “Analyzing”.
- SL_UNCONSUMED: a finished analysis that is still bound, and whose visit has not ended, is still consumed. That is the allowed same-visit reuse.
- SL4: in-place PCM is still applied. Not a regression. It is the content-identity hole.
- SL5: `BLOCKED`.
- SL12: the 15 ms click had already reached `PREV` before leave. A missed leave tick was not observed.
- Leave on SL1, SL6, SL12, and SL_LEAVE_DONE: 0 extension allocations, 10 stock mallocs, `sbrk` unchanged on the paths that record it.

## Commands

```
python3 research/audio_lab_c2a/tools/c2a_verify_static.py /tmp/a2ja-out /tmp/a2ja-wt
python3 cfw/tests/emu_slice.py /tmp/a2ja-img/a2ja_session.ppf \
  cfw/targets/playplus-1.3.0/target.json rt1062
bash research/audio_lab_a2f/tools/genesis_emu_regress.sh \
  /tmp/a2ja-img/a2ja_session.ppf a2ja /tmp/a2ja-results/genesis /tmp/freeplay-g6d
VPLAY_DIR=/tmp/a2ja-vplay python3 research/audio_lab_a2i/tools/a2i_native_apply_vdev.py \
  /tmp/a2ja-img/a2ja_session.ppf \
  --a2e-fixtures /tmp/a2e-fixtures --a2h-fixtures /tmp/a2h-fixtures \
  --out /tmp/a2ja-results/apply_full
```

The eighth-lab G5C-2 file was a temporary copy of `research/g5c_2/diagnostics/g5c2_interact.py` plus the existing A2F Audio tap. It was not committed over the frozen suite.
