# Regression qualification

Offline only. No hardware run.

## Inherited baseline

GNI-1 recorded these Play+ suite failures on both the unmodified 1.0.2 build and the GNI-1 candidate:

- `stream`: project save did not produce the project or workspace copy.
- `menutree`: the walk stopped because `docs/menu_tree_playplus_stock.json` is absent.

Those two failures are inherited. They are not candidate regressions.

GNI-1 candidate evidence remains the qualified behavior baseline:

- `verify.py` PASS
- `vdev_fill.py` 11/11
- `vdev_rnd.py` 24/24
- `vdev_euclid.py` 69/69
- Play+ suite 55 passed, 2 failed, the inherited failures

## This phase

| Check | Result |
|---|---|
| Genesis `make test` | passed. `logs/genesis_make_test.txt` |
| Euclidean rotate 0 against Genesis | 91520 cases, 0 mismatches. `logs/host_rotate0.txt` |
| `-fno-jump-tables` `verify.py` | PASS, 7/7 end-to-end. `logs/nojt_verify.txt` |
| `-fno-jump-tables` Fill stack | `cfw_fillx_run` 96, unchanged. `logs/fill_nojt.su` |
| `-fno-jump-tables` link boundary | extension ends `0x601b3a50`, 143184 bytes, 176 below `fill_to` |
| `-fno-jump-tables` `vdev_fill.py` | 11/11. `logs/nojt_fill.txt` |
| `-fno-jump-tables` `vdev_rnd.py` | 24/24. `logs/nojt_rnd.txt` |
| `-fno-jump-tables` `vdev_euclid.py` | 69/69. `logs/nojt_euclid.txt` |
| `-fno-jump-tables` Play+ suite | 55 passed, 2 failed. `logs/nojt_suite_summary.txt` |

The two suite failures are the inherited `stream` and `menutree` failures. `logs/nojt_stream.txt` and `logs/nojt_menutree.txt`.

No optimization was adopted into the GNI-1 baseline. The `-fno-jump-tables` image is an experimental measurement. It is not a release candidate.
