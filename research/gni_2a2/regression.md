# Full regression evidence

Offline only. No hardware run.

## Inherited failures

| Suite | Result | Why it is inherited |
|---|---|---|
| `stream` | FAIL | Save Project did not produce the project or workspace copy. Same failure as the GNI-1 and GNI-2A baselines. `logs/vdev_stream.txt` |
| `menutree` | FAIL | 146 menus walked, then the diff stopped because `docs/menu_tree_playplus_stock.json` is absent. Same failure as the earlier baselines. `logs/vdev_menutree.txt` |

## Suite setup failure

The first Play+ `fwpage` run failed because the staged image directory had no `link.map`. The checks that ran before that lookup passed. A rerun with the map present passed 11/11. `logs/vdev_fwpage_suite_missing_map.txt`, `logs/vdev_fwpage_rerun.txt`.

## Candidate results

| Check | Result |
|---|---|
| Baseline `verify.py` | PASS, 7/7. `logs/baseline_verify.txt` |
| Candidate `verify.py` | PASS, 7/7. `logs/candidate_verify.txt` |
| Genesis `make test` | passed. `logs/genesis_make_test.txt` |
| Euclidean rotate 0 against Genesis | 91520 cases, 0 mismatches. `logs/host_rotate0.txt` |
| `vdev_euclid.py` | 69/69. `logs/vdev_euclid.txt` |
| Synth/MIDI chord probe | 11/11. `logs/vdev_euclid_chord.txt` |
| `vdev_fill.py` | 11/11. `logs/vdev_fill.txt` |
| `vdev_rnd.py` | 24/24. `logs/vdev_rnd.txt` |
| Play+ `run_all.py` | 54 passed, 3 failed. `logs/suite_summary.txt` |
| `fwpage` rerun | 11/11. `logs/fwpage_rerun_summary.txt` |
| `vdev_screen.py` | 36/36. `logs/vdev_screen.txt` |
| `vdev_slicer.py` | 46/46. `logs/vdev_slicer.txt` |
| `vdev_browser.py` | 19/19. `logs/vdev_browser.txt` |
| `vdev_bootanim.py` | 2/2. `logs/vdev_bootanim.txt` |
| `vdev_noext.py` | 3/3. `logs/vdev_noext.txt` |
| `vdev_noextaudio` | 2/2 |
| `vdev_heap.py` | 11/11. Heap left at least 16384 bytes. `logs/vdev_heap.txt` |
| Link-map boundaries | candidate sections stay in the cave, extension, pool, logo, Auto Name, and in-place audio slots. `logs/map_check.txt` |
| Stack | `cfw_euclid_hit` 16, `euclid_track` 56, `cfw_fillx_run` 96. Unchanged. `logs/euclid.su`, `logs/fill.su` |

After the `fwpage` rerun, the suite result is the same as the earlier local baseline: the inherited `stream` and `menutree` failures, and no new suite failure.

## Undo

Baseline and candidate undo probes produced the same results. `logs/undo_baseline.txt`, `logs/undo_candidate.txt`.

- FreePlay normal undo restored the previous pattern.
- The all-off undo case did not restore the all-off pattern. That is the established stock behavior.
- One Euclidean undo returned the boot on-steps.
- Euclidean all-off undo did not restore the zero-pulse pattern.

Relocation introduced no additional undo regression. The inherited all-off behavior was not changed.
