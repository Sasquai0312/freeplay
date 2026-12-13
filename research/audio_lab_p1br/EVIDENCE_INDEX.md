# Evidence index

Primary decision: `P1BR_LIFECYCLE_CORRECTION_OFFLINE_VALIDATED`.

Separate recommendation: diagnostic correction package review.

That review is a later phase. This phase does not package a PPF, does not publish one, and does not authorize an installation. The corrected image was deleted after measurement. Another hardware run of the frozen image would repeat the same stale line and would not add a third heap reading. The two readings already match. Restricted offline follow-up is not required for this defect. The correction itself still has no hardware result, so the next step, if the owner wants a build that clears the line, is a package review of that correction. Nothing in this decision installs it.

## Frozen provenance

| Item | Value |
|---|---|
| P1AS-F | `05407efab93686f51e13ae9a761146a62c6e7b52` |
| P1B preflash review | `3633242bfc49bc21a705fb1155110662dd32e043` |
| Frozen C2-A | `cf73079b8c874903039c9542d7430ddce1dce9f3` |
| Frozen container SHA-256 | `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` |
| Frozen payload SHA-256 | `851dded86868448064679a26f60b0536f96786cc226e1af5bcd6242d89177c67` |
| Frozen container size | 4,270,809 bytes |
| Hardware lines | `n13 f57036 L55272Y`, twice |
| Rollback | Owner-confirmed `1.3.0-FreePlay0.2g`. Card hash not supplied. Melody Lab UNCONFIRMED. |

## This phase's offline image

Deleted after the runs below. Not an install candidate.

| Item | Value |
|---|---|
| Container SHA-256 | `e514569d0f32e650200e50b7b23418b8ecba23f41221fdc0e3bf1be108422d65` |
| Payload SHA-256 | `3f6929770bdb7e52ceed9f09f2a046f43ba89f8504af39acadc34d6a1458311c` |
| Container size | 4,270,862 bytes |
| Extension / margin / reserve | 61,456 / 2,032 / 2,048 |
| Build report SHA-256 | `b7b9ee88152c888f681deb53d1d76610b5793fec92da5d7f87dfccd0017efe1f` |
| `verify.py` SHA-256 | `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d` |

## Documents

| File | Role |
|---|---|
| `P1B_PHYSICAL_HARDWARE_CLOSEOUT.md` | Owner session and rollback |
| `PHYSICAL_EMULATOR_HEAP_COMPARISON.md` | Emulator vs hardware table |
| `DIAGNOSTIC_LIFECYCLE_INVESTIGATION.md` | Object vs widget, and the leave-tick correction |
| `EMULATOR_FIDELITY_AUDIT.md` | Why 14/14 passed |
| `LIFECYCLE_REGRESSION_RESULTS.md` | Frozen repro, corrected repro, suites |
| `AUDIO_LAB_LIFECYCLE_IMPLICATIONS.md` | Shared mechanism and hypothetical risks |
| `LINKED_RESOURCE_REPORT.md` | Footprint and type-9 addresses |
| `ACCEPTANCE_GATE_MATRIX.md` | BR1–BR10 |
| `A2J_RECOMMENDATION.md` | Later safety closure, not this implementation |

## Machine-readable traces

| File | SHA-256 |
|---|---|
| `results/frozen/lifecycle_repro.json` | `de3ff73d54bf8a6afcbf00e417f84e369dfcaafb80fa84eb7cb1f0d3b173ffc9` |
| `results/corrected/lifecycle_repro.json` | `57a8676b3a722c35029e32d41d45f6f0168fc88a12440f66d73ff0c90dff5eac` |
| `results/corrected/flush_audit.json` | `da66578c0851c3e979a45f01bed826d5e84da1d02c37565f96a37695e96c09b4` |
| `results/activation/activation.json` | `453c301a9341381d76e19df4dc046e105a5fc03924c95b593f681f989eff5aa8` |
| `results/check_code.txt` | `17893ee81656eaba3fd2dbe9ed2a1e27614b18691c8e1ca9faf8e77bbcdd1ee8` |

Suite logs: `results/emu_slice.txt` (43/43), `results/genesis_emu/g5c2.log` (84/84), `results/genesis_emu/scale.log` (44/44), `results/activation/activation.log` (14/14).

## Commands

Frozen reopen, image still at the artifact path:

```
VPLAY_DIR=/tmp/p1asr-vplay python3 research/audio_lab_p1br/tools/p1br_lifecycle_repro.py \
  /opt/cursor/artifacts/PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf \
  --out research/audio_lab_p1br/results/frozen
```

Offline rebuild. `WORK` and `OUT` must not exist. Delete the PPF after the checks. Do not copy it to a card path.

```
P1ASR_KEEP_PPF=1 bash research/audio_lab_p1asr/tools/p1asr_build.sh present WORK OUT
```

Corrected lifecycle and attribution, using a basename that does not reuse the frozen boot snapshot:

```
VPLAY_DIR=/tmp/p1asr-vplay python3 research/audio_lab_p1br/tools/p1br_lifecycle_repro.py \
  PPF --out research/audio_lab_p1br/results/corrected
python3 research/audio_lab_p1br/tools/p1br_flush_audit.py PPF \
  --out research/audio_lab_p1br/results/corrected
```

Suites, from the build worktree's `target.json` for `emu_slice`, and with `VPLAY_SNAP` set to that PPF's own boot snapshot for G5C-2 and scale:

```
python3 research/audio_lab_p1asr/tests/test_heap_probe_host.py
python3 WORK/cfw/tests/emu_slice.py PPF WORK/cfw/targets/playplus-1.3.0/target.json rt1062
python3 research/audio_lab_p1asr/tools/p1asr_activation_vdev.py PPF --out DIR --g6d /tmp/freeplay-g6d
VPLAY_SNAP=SNAP VPLAY_DIR=/tmp/p1asr-vplay python3 /tmp/freeplay-g6d/research/g5c_2/diagnostics/g5c2_interact.py PPF
VPLAY_SNAP=SNAP VPLAY_DIR=/tmp/p1asr-vplay python3 /tmp/freeplay-g6d/research/g6d/diagnostics/g6d_scale_seed.py PPF
```

## Source change

`research/audio_lab_p1asr/tools/p1asr_inject.py` clears `diag_valid` and zeroes `g->diag` on the leave tick. SHA-256 of that file at authoring: `df69c51ec7929ac18364119224032226ec94bbd28232b018a5484f6b4b0a9b4e`.

`research/audio_lab_p1asr/tools/p1asr_activation_vdev.py` is unchanged. C2-A is unchanged. `verify.py` is unchanged.

## Pull request

GitHub PR creation was refused: must be a collaborator. The branch is pushed. Open it against `cursor/audio-lab-p1b-preflash-review-3a35`:

https://github.com/Sasquai0312/freeplay/compare/cursor/audio-lab-p1b-preflash-review-3a35...cursor/audio-lab-p1br-lifecycle-fidelity-3a35

Branch name on the remote is `cursor/audio-lab-p1br-lifecycle-fidelity-3a35`. The requested short name `cursor/audio-lab-p1br-lifecycle-fidelity` is the same branch with the required suffix.
