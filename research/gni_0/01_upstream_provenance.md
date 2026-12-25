# GNI-0 upstream provenance

## Pin

| Item | Value |
|---|---|
| Upstream | https://github.com/sloppyjoo/freeplay |
| Tag | `v1.0.2` |
| Commit | `217be18dfb44949393e92af7273e9fbc5234ea43` |
| Commit subject | `FreePlay 1.0.2` |
| Commit time | 2026-12-23 10:27 MST (author zone +0200) |
| Play+ version string | `1.3.0-FreePlay1.0.2` (`cfw/targets/playplus-1.3.0/target.h`) |
| This fork's `origin/main` | `5835b33745b5b6eca92466585f79ccb00fb28c0b` (`FreePlay 0.1 beta`, version string `1.3.0-FreePlay0.1b`) |

`v1.0.2` was the tag checked out for this audit. The changelog states that Settings → Firmware shows `1.3.0-FreePlay1.0.2` on the Play+.

## Official stock firmware

| Item | Value |
|---|---|
| File | `/tmp/PlayPlus_v1.3.0.ppf` (local research copy; not committed) |
| Size | 4,098,017 bytes |
| SHA-256 | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| Patch input hash | same value in `patches/PlayPlus.patch.json` |

## Published FreePlay 1.0.2 Play+ image

`patches/PlayPlus.patch.json` names the output `PlayPlus_FreePlay.ppf` and publishes:

- `output_sha256`: `50003bdbc3dfaf15a76bab56121beee5f7c0ae2fa2fac092a333d2c96d40b842`
- target: `playplus-1.3.0`
- device: Polyend Play+

The upstream patcher was run against the stock file above. It wrote `/tmp/gni0/repro/PlayPlus_FreePlay.ppf` only after the result matched that published hash. The written file was then hashed again:

| Item | Value |
|---|---|
| Size | 4,501,710 bytes |
| SHA-256 | `50003bdbc3dfaf15a76bab56121beee5f7c0ae2fa2fac092a333d2c96d40b842` |
| Format | Intel HEX text. The file begins `:02000004`. |
| Decoded address span | `0x60030000` .. `0x601b3aff` |
| Version string in decoded image | `1.3.0-FreePlay1.0.2` found |

The reproduced image is a research copy under `/tmp`. It is not an installable deliverable of this audit and it is not committed.

## Owner-supplied firmware

The authorization names `PlayPlus_FreePlay.ppf` as owner-supplied firmware and states that the new FreePlay firmware is installed and working.

That named file was not present in this workspace, in `/tmp` before the reproduction above, or in a Drive search for the exact name. The only file with that name on the machine after the audit is the research reproduction in `/tmp/gni0/repro/`.

Consequence: the owner's installed image was not independently hashed. The owner statement is recorded as an owner statement. It is not hardware qualification, and it is not a byte-identity check against the reproduced image.

If the installed file is the published 1.0.2 Play+ build, its SHA-256 is the published hash above. That identity remains unverified until the owner file is supplied.

## Reproducibility

A FreePlay 1.0.2 Play+ image with the published hash can be reproduced from:

1. Official `PlayPlus_v1.3.0.ppf` matching the input hash.
2. Upstream commit `217be18` (`patches/PlayPlus.patch.json` and `patcher/freeplay_patch.py`).

The patcher applies FreePlay bytes onto the official image and refuses to write a file whose hash differs from the tested build. This audit observed that path succeed.

A from-source rebuild with `cfw/build_all.py` was not performed. Upstream `docs/DEVELOPING.md` states that builds from different clang versions may differ in bytes, and that the installer checks the hash of the published `patches/` build. Byte identity of a fresh compile is therefore a separate question from patch-package reproducibility.

## Licensing and attribution

Upstream `LICENSE` is the MIT License, copyright 2026 the FreePlay authors. Copies must keep the copyright notice and permission notice.

Exceptions and third-party parts (`LICENSE`, `NOTICE.md`):

- `cfw/presets/cc_presets.csv` and `cfw/src/ccpresets.h` contain CC numbers from MIDI Guide, shared under CC BY-SA 4.0.
- Inter typeface: SIL Open Font License 1.1.
- Reverb and SVF topology derived from Mutable Instruments work: MIT.
- Ideas from play-envyu in `midifx.c` and `usbaudio.c`: MIT, used with permission.
- Patch packages carry compressed copies of the official boot logo and fonts. Polyend firmware itself is not part of the project.
- The installer is expected to save `Inter-LICENSE.txt` and `Elements-LICENSE.txt` next to a firmware file.

A Genesis 0.3 built on this tree must keep the MIT notice, the CC BY-SA notice for the MIDI Guide tables, and the font and Elements notices. Polyend marks remain trademarks. Official firmware must not be redistributed as part of FreePlay.

This fork's `LICENSE` on `origin/main` is the same MIT text for the FreePlay authors. Genesis additions on later research branches are separate work sitting on that FreePlay base. They do not replace the upstream notice.

## Baselines preserved

No qualified Genesis image, tag, or Audio Lab branch was modified. Pins used only as read sources:

| Baseline | Ref |
|---|---|
| This fork main / 0.1 beta | `5835b33` |
| Genesis owner-validated tag | `05dfd8d` |
| Genesis optimized owner-validated tag | `e8564d7` |
| G6D scale and seed | `5fbdddf` (`1.3.0-FreePlay0.2h` research) |
| Audio Lab H5A | `0091111` |

## What this task did not establish

- Hash of the owner's installed `PlayPlus_FreePlay.ppf`.
- A from-source rebuild hash.
- Hardware behaviour of the installed 1.0.2 firmware. The virtual Play does not measure real CPU load, pad feel, or analog audio (`docs/DEVELOPING.md`).
