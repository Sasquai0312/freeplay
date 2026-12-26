# Regression report

Candidate image `959ad3af4197d47b1e0bd91499b740079a14fa958397f0687d848f0e999ddb3b` against baseline source image `b312b5a8dd1b41bae3e771cf8355a97b9590d344179b1fc20405a27a0e9f2edf`.

## Unchanged upstream behavior

- Stock Fill types and the existing FreePlay fills keep their order. Candidate `vdev_fill` passed Scale Run, Harmonize, Bassline, Melodic Walk, and the return to stock Random+.
- Candidate `vdev_rnd` passed 24/24, including Randomize undo.
- Candidate `verify.py` passed the same 7/7 end-to-end checks as the baseline.
- Code cave size stayed 13397 of 16384. `cfw_ram` stayed at `0x20002700`.

## Baseline failures repeated on the candidate

- `stream` failed on both images with the same project-save result. This is a host baseline failure, not a Euclidean regression.
- `menutree` cannot finish its stock diff on this 1.0.2 tree because the stock menu fixture is absent. Both images walked 146 menus and then stopped at that missing file. The two walked trees match.

## Candidate-only checks

Euclidean placement matched the Genesis rotate-0 rule for the measured lengths and pulse counts. Existing step parameters stayed in place when a step stayed on or turned off. Newly enabled steps took stock Fill defaults.

## Open regression items

- After a track is fully off, undoing the next Fill restored the empty start rather than the all-off pattern. The same result followed a manual pad clear and a later stock Bassline. Single applies, and fills that leave steps on, did undo.
- Multi-track and noncontiguous cases wrote the native selection object. They did not drive every selection through the pads.
- The first Euclidean parameter checks called the step range slot. Those checks were rerun with the setter and the locked getter. The accepted log is `logs/vdev_euclid.txt`.

## Suite comparison

Both Play+ `run_all.py` runs recorded 57 suites: 55 passed and 2 failed. Every suite result and check count matched. The failures were `stream` and `menutree` on both images.

## Link maps

Baseline ends at `0x601b3878`. Candidate ends at `0x601b3ac0`. Both stay under `fill_to` `0x601b3b00`. Candidate margin is 64 bytes.
