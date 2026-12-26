# Controlled Euclidean relocation

## Change

`cfw/targets/playplus-1.3.0/target.json` now lists `../../src/euclid.c` in `fonts.sources` and no longer lists it in the Play+ extension sources. `euclid.c`, `fill.c`, undo, audio, and persistence sources are unchanged. Other boards are unchanged.

The build compiles the file as `rt1062_p_euclid.o`. The existing pool placer puts it in font pool 0.

## Placement

| Item | Baseline | Candidate |
|---|---|---|
| Object | `rt1062_ext_euclid.o` | `rt1062_p_euclid.o` |
| `.text.cfw_euclid_hit` | `0x601a8d7a`, 76 bytes, extension | `0x600407ba`, 76 bytes, pool 0 |
| Symbol | `0x601a8d7b` | `0x600407bb` |
| Call | `0x601a8ba0` `THM_CALL` | same site, target `0x600407bb` |
| Displacement | extension-local | `-1475562`, inside Thumb `BL` range |

`euclid_track` remains in `fill.c` in the extension. The only relocation that names `cfw_euclid_hit` is that `THM_CALL`. No extension section comes from an Euclidean object. The link and `verify.py` both passed. `logs/candidate_verify.txt`.

## Preserved behavior

The function body is unchanged: Bresenham placement, rotation fixed at 0, signature `int cfw_euclid_hit(u32 steps, u32 pulses, u32 i)`.

Host comparison against Genesis `gen_rhythm_euclidean` at rotate 0: 91520 cases, 0 mismatches. `logs/host_rotate0.txt`. Genesis `make test` passed. `logs/genesis_make_test.txt`. The Genesis tree was `/tmp/gni1-genesis/genesis`, rhythm blob `9e27ae5c34cbbd43c9c5abe5b960d2e976ec93ef`.

Native contract: `vdev_euclid.py` 69/69. Synth/MIDI note and chord probe: 11/11. `logs/vdev_euclid.txt`, `logs/vdev_euclid_chord.txt`.

`cfw_fill_apply` still calls `cfw_fillx_run` only when `cfw_ext_ok()` reports a valid appended block. With the appended records dropped, and with the extension magic cleared, a Fill press did not enter `cfw_euclid_hit`. With a valid extension, the Euclidean Fill path entered it 16 times.

## Image

Candidate SHA-256 `a1b7180e4bbec3e6b17790cd66ad19a0167f5c6aaf7fb5e1e02ebf38f6248353`. This is an offline test image. It was not packaged for installation.
