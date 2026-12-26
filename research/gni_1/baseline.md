# Reproducible upstream baseline

## Source and toolchain

Unmodified FreePlay 1.0.2 at `217be18dfb44949393e92af7273e9fbc5234ea43`.

Build:

```
CC=clang .venv/bin/python cfw/tools/build.py cfw/targets/playplus-1.3.0/target.json --out /tmp/gni1-baseline
```

| Tool | Version |
|---|---|
| clang | Ubuntu clang 18.1.3 |
| ld.lld | Ubuntu LLD 18.1.3 |
| Python | 3.12.3 |
| capstone | 5.0.7 |
| unicorn | 2.1.4 |
| numpy | 2.5.5 |
| pillow | 13.0.0 |

Stock input `PlayPlus_v1.3.0.ppf` SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`, 4098017 bytes.

## Hashes

| Image | SHA-256 |
|---|---|
| Source build of unmodified 1.0.2 | `b312b5a8dd1b41bae3e771cf8355a97b9590d344179b1fc20405a27a0e9f2edf` |
| Published `patches/PlayPlus.patch.json` applied to the stock image | `50003bdbc3dfaf15a76bab56121beee5f7c0ae2fa2fac092a333d2c96d40b842` |
| Candidate source build | `959ad3af4197d47b1e0bd91499b740079a14fa958397f0687d848f0e999ddb3b` |

The published hash is reproduced by applying the stored patch. The clang 18 source rebuild produces a different image. Both source-built images are 4501710 bytes. `verify.py` passed on the baseline source build and on the candidate: emulator checks and 7/7 end-to-end checks.

## Measured regions

From the baseline build report and link map:

- Code cave `0x6018ca40..0x6018fe95`: 13397 of 16384 bytes.
- Scratch RAM window `0x20002700..0x20002800`. `sizeof(struct cfw_state)` is 168 bytes. The header still requires the struct to fit in 256 bytes.
- `sizeof(struct mod_save)` is 2376 bytes.
- Appended extension starts at `0x60190b00`. The release target sets `fill_to` to `0x23000` (143360 bytes). The baseline image ends at `0x601b3878`, 142712 bytes from the extension base, 648 bytes below `fill_to`.
- The theoretical extension limit `0x601d0b00` is 256 KiB. That span was not treated as verified usable space. The verified ceiling for this release build is `fill_to`.
- Thumb functions are linked on 2-byte boundaries. Map symbols show the odd Thumb address.
- Inserted HEX records are padded through the `fill_to` block, so the inserted record span is not the same measurement as the last linked byte.

## Baseline tests

`verify.py` on the baseline image: PASS.

Play+ `run_all.py` on the baseline image: 55 suites passed, 2 failed. The summary is `logs/baseline_summary.txt`.

Baseline failures, kept separate from candidate regressions:

- `stream` failed while saving the project. The project copy and the workspace copy were both missing, and the suite then raised on a missing WAV. See `logs/vdev_stream_baseline.txt`.
- `menutree` walked 146 menus, then failed because `docs/menu_tree_playplus_stock.json` is not in the 1.0.2 tree. See `logs/vdev_menutree_baseline.txt`.

`vdev_export` is skipped by the suite itself: the old To Folder panel is unreachable.

The published patch hash was reproduced again in this phase: `logs/published_patch.txt`.
