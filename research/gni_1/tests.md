# Executed test results

Offline virtual Play+ only. No hardware run.

## Baseline

| Check | Result |
|---|---|
| Unmodified 1.0.2 source build | image SHA-256 `b312b5a8dd1b41bae3e771cf8355a97b9590d344179b1fc20405a27a0e9f2edf` |
| `verify.py` on that image | PASS, 7/7 end-to-end |
| Published patch applied to stock `PlayPlus_v1.3.0.ppf` | SHA-256 `50003bdbc3dfaf15a76bab56121beee5f7c0ae2fa2fac092a333d2c96d40b842` |
| Play+ `run_all.py` | 55 passed, 2 failed. See `logs/baseline_summary.txt` |

Baseline failures:

- `stream`: project save did not produce the project or workspace copy. `logs/vdev_stream_baseline.txt`
- `menutree`: 146 menus walked, then the diff stopped because `docs/menu_tree_playplus_stock.json` is absent. `logs/vdev_menutree_baseline.txt`

## Genesis and host checks

| Check | Result |
|---|---|
| Genesis `make test` | genesis, evolution, and evolution session passed. `logs/genesis_make_test.txt` |
| Firmware hit test against Genesis at rotate 0 | 91520 cases, 0 mismatches. `logs/host_rotate0.txt` |

## Candidate

| Check | Result |
|---|---|
| Candidate source build | image SHA-256 `959ad3af4197d47b1e0bd91499b740079a14fa958397f0687d848f0e999ddb3b` |
| `verify.py` | PASS, 7/7 end-to-end |
| `vdev_fill.py` | 11/11. Scale fills and the return to stock Random+ still pass. `logs/vdev_fill_candidate.txt` |
| `vdev_rnd.py` | 24/24. `logs/vdev_rnd_candidate.txt` |
| `vdev_euclid.py` | 69/69. `logs/vdev_euclid.txt` |
| Synth/MIDI chord probe | 11/11. `logs/vdev_euclid_chord.txt` |
| Candidate `stream` | Same save failure as the baseline. `logs/vdev_stream_candidate.txt` |
| Play+ `run_all.py` | 55 passed, 2 failed, the same two baseline failures. `logs/candidate_summary.txt` |

## Euclidean cases covered

- Zero pulses, one pulse, 5 pulses, full density, and 40 pulses clamped to length 16.
- Lengths 16, 32, and 64.
- Deterministic second apply.
- Single-track, multi-track, noncontiguous pairs, and no-selection fallback.
- Unrelated track left unchanged.
- Sample track note, Sample Start, and filter lock kept on stay-on and turned-off steps.
- Synth/MIDI track 9 note and chord kept on stay-on and turned-off steps.
- Re-enabled steps take stock Fill defaults.
- Dirty flags, pad LEDs, and a later pad edit.
- One Euclidean apply undone with Shift+Back.

## Stack

`logs/euclid.su`, `logs/fill.su`, `logs/fill_baseline.su`. `cfw_euclid_hit` uses 16 bytes. Candidate `cfw_fillx_run` uses 96 bytes.
