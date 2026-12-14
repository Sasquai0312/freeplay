# Frozen Audio Lab artifact availability

The exact image was not recovered. No substitute was built, and the firmware was not relinked.

## Expected artifact

| Item | Value |
|---|---|
| SHA-256 | `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` |
| Format | flashable Play+ PPF produced by the A2J-A session build |
| Recorded identity | `/tmp/a2ja-out/provenance.txt` |
| Build config | `F6_a2i_c2a_a2ja`, mode `c2noj_keep`, codegen `irint` |
| Recorded time | `2026-12-13T02:15:21Z` (7:15 PM America/Phoenix, 12 December 2026) |
| Policy line | `transient_ppf_shredded_unless_C2A_KEEP_PPF` and `no_ppf=1` |
| Extension | 63,284 bytes |
| Report SHA-256 | `891ac926cfb0d1818ee80ab72aebf3fcfe797b22c9f824dd5638f19aab704993` |
| Toolchain recorded there | Ubuntu clang 18.1.3 |
| `verify.py` SHA-256 | `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d` |

## Search

480 candidate files under `/tmp`, `/cursor/stores`, and `/agent/repos/freeplay` were hashed (PPF, the retained `rt1062.bin` objects, and A2J-A named products). None equals the expected digest.

The stock PPF hash `535a903d…` appears many times. Diagnostic and older Genesis PPFs appear under other hashes, including `d2a869cb…` (4,270,809 bytes). Those are not this image.

`/tmp/a2ja-img` contains `link.map` only. `/tmp/a2ja-out/a2ja_session.ppf` is gone.

## What remains

| Input | Where | SHA-256 or size |
|---|---|---|
| Provenance record | `/tmp/a2ja-out/provenance.txt` | records the missing PPF hash |
| Link map | `/tmp/a2ja-out/link.map` and `/tmp/a2ja-img/link.map` | 186,876 bytes |
| Session patch | `research/audio_lab_a2ja/src/a2ja_session.patch` | `2bbd4574215a29080724556e3fabfcab029f5915a094d5f8ccc4037a5851220d` |
| Build script | `research/audio_lab_a2ja/tools/a2ja_build.sh` | `ff2c11361a0ecf959dd2a955bb869819d2e146dc7ae563e41e665e6f733b239c` |
| Extension object | `/tmp/a2ja-out/rt1062.bin` | `4cb2cbcd6768f19fab78c0143ee39f600e32da728da7baaf33c778c46031045b`, 15,910 bytes |
| Patch JSON and bitcode objects | `/tmp/a2ja-out/` | build products, not a PPF |
| Stock PPF | `/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf` | `535a903d…` |

`rt1062.bin` is the extension image, not the flashable PPF. A snapshot under `/tmp/a2ja-vplay/` is an emulator memory snap of an older session, not the PPF bytes.

## What depends on the missing image

| Test | Status without the image |
|---|---|
| PL1–PL11 stock sample and project behavior | executed on the stock PPF |
| PL12 project load while Genesis is open | cannot be executed. Static notes only |
| GA_RUN, Apply, and the Audio Lab edit path during a load | cannot be executed |
| AV12–AV15 from A2J-S0B | remain unsupported |

A separately authorized offline rebuild from the retained patch, stock PPF, and the recorded clang 18.1.3 command could produce a new PPF. That rebuild is not this phase. Its output would still have to match `74461dbe…` before it could stand in for the shredded image. This phase did not run that rebuild.
