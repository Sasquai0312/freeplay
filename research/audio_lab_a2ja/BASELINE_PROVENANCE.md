# A2J-A baseline provenance

Offline only. No flashable package, no hardware, no production merge.

## Implementation baseline

Frozen C2-A Audio Lab, the tip of `cursor/audio-lab-c2a-controlled-adoption`:

`cf73079b8c874903039c9542d7430ddce1dce9f3`

A2J-A is branched from that commit as `cursor/audio-lab-a2ja-session-lifecycle-3a35`. The independent diagnostic is not in this tree and is not linked into Audio Lab.

Adopted image is `c2noj_keep` (the `c2noj` image without `gc_keep` cannot host the analysis pacer). Frozen measurements:

| Item | Value |
|---|---|
| Extension | 63,056 bytes |
| Feature margin beyond the 2,048-byte reserve | 432 bytes |
| Usable ceiling | 63,488 bytes (`65536 − 2048`) |
| `tbb` / `tbh` | 0 |
| Container SHA-256 | `4485aa14846ca020181290f01e0e5e18a3cb4b4ade790a75e64f78da09fb70e0` |
| Report SHA-256 | `b47ef644b09403342db5d5dc5ebb12c16efdace79adb88c8e839c935eb89173f` |
| `verify.py` SHA-256 | `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d` |

## P1B-R evidence baseline

Branch `cursor/audio-lab-p1br-lifecycle-fidelity-3a35`.

Named commit `afdbe23` resolves to:

`afdbe237a37d4a571b6c24dee870a6c4e4abb613`

That commit records the collaborator block on the P1B-R pull request. The lifecycle correction it contains is the parent `199f4d8` (“clear the diagnostic arm when the Genesis view leaves”). Evidence directory: `research/audio_lab_p1br/` on that branch, including `A2J_RECOMMENDATION.md`. This implementation branch does not merge that diagnostic.

The owner clarification was appended later on the P1B-R branch as `dfae653843dd65f8939886c6f4318dd3752b132e`. See `P1B_OWNER_CLARIFICATION.md`.

## Diagnostic disposition

`P1BR_LIFECYCLE_CORRECTION_OFFLINE_VALIDATED`

The corrected diagnostic has no hardware validation. Retire that temporary diagnostic from active development unless later research establishes a specific need for additional physical measurements. This phase did not package or rebuild a diagnostic installation candidate.

## Corrected Audio Lab image

Built 2026-12-13 02:15:21 UTC (7:15 PM America/Phoenix, 12 December 2026) from `cf73079` plus `research/audio_lab_a2ja/src/a2ja_session.patch`.

| Item | Value |
|---|---|
| Mode | `c2noj_keep`, codegen `irint`, `-fno-jump-tables` |
| Build exit | 0 |
| Extension | 63,284 bytes |
| Growth | 228 bytes |
| Feature margin | 204 bytes |
| Reserve | 2,048 bytes, unchanged |
| `tbb` / `tbh` | 0 |
| Image SHA-256 | `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` |
| Report SHA-256 | `891ac926cfb0d1818ee80ab72aebf3fcfe797b22c9f824dd5638f19aab704993` |
| Patch SHA-256 | `2bbd4574215a29080724556e3fabfcab029f5915a094d5f8ccc4037a5851220d` |
| `verify.py` | same digest as frozen C2-A |

The image is an emulator input. It is not an install candidate. Provenance file from the build: `config=F6_a2i_c2a_a2ja`.

## Commands

Reconstruct the frozen container from the committed C2-A patch JSON and the stock HEX, then build the correction:

```
C2A_KEEP_PPF=1 bash research/audio_lab_a2ja/tools/a2ja_build.sh c2noj_keep /tmp/a2ja-wt /tmp/a2ja-out
```

`WORKDIR` and `OUTDIR` must not already exist. The script applies the frozen C2-A patch set and then `a2ja_session.patch`. `verify.py` is not modified.
