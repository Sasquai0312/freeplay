# Generator compatibility and regression results

Offline only. No hardware run.

## Compatibility

Host comparison of the vendored `gen_rhythm_euclidean` at rotate 0 against the GNI-1 Bresenham hit rule: 91520 cases, 0 mismatches. Five parameter rejects returned `GEN_ERR_PARAM`. `logs/host_rotate0.txt`.

The candidate Euclidean emulator test passed 69/69. The GNI-2A2 image passed the same 69/69. `logs/euclid.txt`, `logs/euclid_base.txt`.

The synth/MIDI chord probe passed 11/11. Stay-on and turned-off steps kept their note and chord. A newly enabled step took Fill defaults. `logs/chord.txt`.

A valid Euclidean Fill entered `gen_rhythm_euclidean` once for the 16-step track. The GNI-2A2 probe counted 16 entries because that image called the per-step hit function. The pattern result is the compatibility check.

## Fallback

| Case | Result |
|---|---|
| Valid extension, Euclidean Fill | `gen_rhythm_euclidean` entered once. `logs/fallback_valid.txt` |
| Appended records dropped | Fill entered `gen_rhythm_euclidean` 0 times. `logs/fallback_noext.txt` |
| Extension magic cleared | Fill entered `gen_rhythm_euclidean` 0 times. `logs/fallback_bad.txt` |
| Boot logo and home with appended records dropped | 2/2. `logs/boot_noext.txt` |

`cfw_fill_apply` still calls the extension Fill path only when `cfw_ext_ok()` succeeds. The pool function remains present when the extension is absent.

## Undo

Baseline and candidate undo probes produced the same results. `logs/undo_base.txt`, `logs/undo_cand.txt`.

- FreePlay normal undo restored the previous pattern.
- The all-off undo case did not restore the all-off pattern. That is the established stock behavior.
- One Euclidean undo restored the boot pattern.
- Euclidean all-off undo did not restore the zero-pulse pattern.

## Required checks

| Check | Result |
|---|---|
| Candidate `verify.py` | PASS, 7/7. `logs/candidate_verify.txt` |
| Baseline font reconstruction | PASS. `logs/font_check_baseline.txt` |
| Candidate font reconstruction | PASS. `logs/font_check.txt` |
| Combined seven-lab font reconstruction | PASS. `logs/font_check_all7.txt` |
| `vdev_noext.py` | 3/3. `logs/noext.txt` |
| `vdev_fill.py` | 11/11. `logs/fill.txt` |
| `vdev_rnd.py` | 24/24. `logs/rnd.txt` |
| `vdev_browser.py` | 19/19. `logs/browser.txt` |
| `vdev_screen.py` | 36/36. `logs/screen.txt` |
| `vdev_heap.py` | 11/11. Heap left at least 16384 bytes. `logs/heap.txt` |
| Play+ `run_all.py` | 55 passed, 2 failed. `logs/suite_summary.txt` |

## Inherited failures

| Suite | Result | Why it is inherited |
|---|---|---|
| `stream` | FAIL | Save Project did not produce the project or workspace copy. Same failure as the GNI-2A2 baseline. |
| `menutree` | FAIL | 146 menus walked, then the diff stopped because `docs/menu_tree_playplus_stock.json` is absent. |

No new suite failure appeared.

## Other boards

Play+ defines `CFW_GENESIS_EUCLID`. A compile of `fill.c` without that define still references `cfw_euclid_hit`. Play 1.6.0 source lists were not changed.
