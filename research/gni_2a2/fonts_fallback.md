# Font reconstruction and fallback

## Reconstruction

On both the baseline and the candidate:

- the stock font table is unchanged
- each font's first 256 bytes match stock, including the character-width bytes
- each compressed body inflates to the stock font body
- the boot logo reconstructs from the pool copy
- every pool section lies inside a font body
- each unused pool tail is `0xff`

`logs/font_check_baseline.txt`, `logs/font_check.txt`.

## Display

Candidate `vdev_bootanim.py` passed 2/2: stock logo screen, then home. `logs/vdev_bootanim.txt`.

Candidate `vdev_browser.py` passed 19/19. `logs/vdev_browser.txt`.

The firmware page rerun passed 11/11, including the logo animation. The first suite run of `fwpage` stopped because the staged image directory had no `link.map`. That was a test setup error. The rerun used the map. `logs/vdev_fwpage.txt`.

Candidate `vdev_screen.py` passed 36/36 and `vdev_slicer.py` passed 46/46. Menu navigation is covered by the suite's menu, row-menu, and safe-start checks. See `regression.md`.

## Fallback

| Case | Result |
|---|---|
| Valid extension, Euclidean Fill | `cfw_euclid_hit` entered 16 times. `logs/fallback_valid.txt` |
| Appended records dropped | Fill entered `cfw_euclid_hit` 0 times. `logs/fallback_noext.txt` |
| Extension magic cleared | Fill entered `cfw_euclid_hit` 0 times. `logs/fallback_invalid.txt` |
| Boot logo and home with appended records dropped | 2/2. `logs/bootanim_noext.txt` |

The relocated function lives in the pool, so it remains present when the extension is absent. Nothing calls it unless the extension Fill path runs. That path is behind `cfw_ext_ok()`.
