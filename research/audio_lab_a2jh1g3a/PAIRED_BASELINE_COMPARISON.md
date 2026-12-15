# PAIRED_BASELINE_COMPARISON — A2J-H1G3A

Evidence: `evidence/paired_snap_matrix.json`, `evidence/paired_generate.json`.

## Snap / image matrix

| Case | Result |
|---|---|
| base + matched snap | OK |
| corr + matched snap | OK |
| corr + historical/old snap | **FAIL** `0x387a` |
| base + old snap | OK |
| corr + base-matched snap | **FAIL** (cross-image) |
| base + corr-matched snap | OK (this direction) |

## Cause characterization

Snapshots restore **PC + RAM** while flash is reloaded from the PPF (`vplay.load_snapshot`). The H1G3 stub inserts 28 bytes into the cave, shifting later cave symbols. A snap taken on the uncorrected image retains RAM-held state / pointers consistent with the old cave layout; continuing that snap against the corrected flash yields invalid control flow (observed PC `0x387a`).

This is an **incompatible historical emulator snapshot**, not a cold-reset startup firmware defect: corrected image works with a snap generated from itself.

## Generate parity (matched snaps)

Both uncorrected and corrected, with GAR-baked matched snaps:

| Image | Generate |
|---|---|
| base | `DONE`, nev=7, hash `882377695` |
| corr | `DONE`, nev=7, hash `882377695` |

## Gate GA03

**PASS** — failure unique to mismatched snap + corrected flash; matched path equivalent.
