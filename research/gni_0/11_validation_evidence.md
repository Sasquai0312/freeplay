# GNI-0 validation evidence

Offline research only. No firmware was flashed. No production source was modified. The reproduced Play+ image stayed in `/tmp`.

## Commands and results

| Check | Result |
|---|---|
| `git rev-parse HEAD` in the upstream `v1.0.2` checkout | `217be18dfb44949393e92af7273e9fbc5234ea43` |
| `git describe --tags --exact-match` | `v1.0.2` |
| Stock Play+ size and SHA-256 | 4,098,017 bytes, `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| Stock hash equals patch `input_sha256` | yes |
| Upstream patcher on that stock file | wrote the image only after the published hash matched |
| Reproduced image size and SHA-256 | 4,501,710 bytes, `50003bdbc3dfaf15a76bab56121beee5f7c0ae2fa2fac092a333d2c96d40b842` |
| Reproduced hash equals patch `output_sha256` | yes |
| Decoded version string | `1.3.0-FreePlay1.0.2` present |
| PPF format | Intel HEX text, first record `:02000004` |
| Owner file `PlayPlus_FreePlay.ppf` | not found before reproduction |
| `research/gni_0/tools/gni0_provenance.py` | exit 0 when rerun against the stock file, the `/tmp` reproduction, and the upstream patch JSON |

## Files stored here

| File | Contents |
|---|---|
| `evidence/provenance.json` | Hashes, sizes, append length, owner-file status |
| `evidence/upstream_source_inventory.json` | Byte and line counts of the audited sources |
| `evidence/playplus_hooks.json` | Hook count, cave, RAM window, Fill/Randomize/scale hooks |
| `evidence/git_pins.txt` | Fork, Genesis, G6D, H5A, and upstream pins |
| `evidence/provenance_check.txt` | Output of the provenance tool |

## Source review, not device execution

Read at `v1.0.2`: `fill.c`, `rnd.c`, `hooks.c`, `chance.c`, `pages.c`, `scale.c`, `slice.h`, `midifx.c`, `usbaudio.c`, `stream.c`, `pool.c`, `slicer.c`, Play+ `target.h` and `target.json`, `CHANGELOG.md`, `LICENSE`, `NOTICE.md`, `docs/DEVELOPING.md`, `vdev_fill.py`, `vdev_rnd.py`.

Genesis portable headers and the 0.2h lab names were read from preserved refs. They were not rebuilt.

## Not executed

| Item | Reason |
|---|---|
| `vdev_fill.py`, `vdev_rnd.py`, `vdev_scale.py` | Need a built image and `link.map`. The published patch has no map. A source rebuild was outside the hash reproduction that already matched the tested build. |
| From-source `cfw/build_all.py` | Not required to verify the published patch hash. Upstream warns that clang versions can change compiled bytes. |
| Hardware listening or flashing | Forbidden by this authorization. |
| Audio Lab emulator suites | H5A is a separate stopped track. This audit did not rerun it. |
| CAP2B tests | No CAP2B artifact was found. |

## Qualification statement

Matching the published 1.0.2 hash shows that the official Play+ 1.3.0 image plus the upstream patch package reproduce the tested FreePlay build. It does not show that the owner's installed file is that build. It does not qualify Genesis generators, Fill extensions, or Randomize extensions on hardware. The virtual Play does not measure real CPU load or analog audio.
