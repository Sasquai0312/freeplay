# Evidence index

Decision: `A2JH1B_PREVIEW_LIFECYCLE_CORRECTION_OFFLINE_VALIDATED`

| Document | Role |
|---|---|
| `BASELINE_PROVENANCE.md` | A2J-H1A branch, commit, and the unchanged relink |
| `DEFECT_REPRODUCTION.md` | UI trace before the correction |
| `ROOT_CAUSE_ANALYSIS.md` | Failure return, snapshot retire, and `invalidate` |
| `CORRECTION_DIFF.md` | The one call added on that return |
| `FAILED_ACQUISITION_REGRESSION.tsv` | HB1–HB12 plus the two fixture pokes |
| `STALE_APPLY_REJECTION.md` | Bottom after failure, and a pending confirmation |
| `SUCCESSFUL_PATH_REGRESSION.md` | Generate, Shift+Click, Apply, exit |
| `DESTINATION_AND_RECOVERY_REGRESSION.md` | Stale Apply, Fail-4, Fail-7 |
| `RESOURCE_MEASUREMENTS.md` | Span, margin, reserve, `check_code` |
| `ACCEPTANCE_GATE_MATRIX.md` | HB01–HB17 |
| `REMAINING_DEPLOYMENT_BLOCKERS.md` | Blockers this phase does not close |
| `NEXT_PHASE_RECOMMENDATION.md` | The one recommended next action |

## Commands

Baseline relink, before the installer edit:

```bash
C2A_KEEP_PPF=1 STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf \
  G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh1/tools/a2jh1_build.sh \
  /tmp/a2jh1b-wt /tmp/a2jh1b-out
```

Defect reproduction on that image:

```bash
python3 -u research/audio_lab_a2jh1b/tools/repro_baseline.py \
  /tmp/a2jh1b-out/PlayPlus_FreePlay_01.ppf repro
```

Corrected relink:

```bash
C2A_KEEP_PPF=1 STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf \
  G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh1/tools/a2jh1_build.sh \
  /tmp/a2jh1b-fix-wt /tmp/a2jh1b-fix-out
```

Verifier, static half only:

```bash
python3 -u research/audio_lab_c2s/tools/c2s_verify_static.py \
  /tmp/a2jh1b-fix-out /tmp/a2jh1b-fix-wt
```

UI sessions, after a boot snapshot of the corrected image:

```bash
python3 -u research/audio_lab_a2jh1b/tools/a2jh1b_ui.py \
  /tmp/a2jh1b-fix-out/PlayPlus_FreePlay_01.ppf <scenario>
```

Scenarios: `matrix`, `confirmfail`, `happy`, `tempo`, `len16`, `len32`, `occupied`, `stale`, `recovery`, `shift`.

## Artifact hashes

| Artifact | SHA-256 |
|---|---|
| Baseline container | `02af177b161c4813e0edb4d7a5816abad207048d3c363b4f9167366dc9f8b6e8` |
| Corrected container | `1260ec035835fbafc24f98430d2592abb71239ed5bbf49b2575d86a9e803c2af` |
| Corrected link report | `3c59a5945a11d2de59bfca6e05c6982360d825a0a3a3491fa7a86757f9ff98db` |
| `check_code` log | `b9dfda72b1b927c0fcf047617feae0988b77747da4b99b88d88c4933bb4166e6` |
| `s64.gar` | `6c69fcdf0e750c5f7ca6a7c6beeedc8096a2017163d46ff680d81e92b1e3d158` |
| Version-2 record | `024eda669733cb60a9baf705c6bfdb1b942634d5db820b9939b9c5fa0d07a0d7` |
| Flags-byte record | `b92ab64af48f9b9b1a00f97643ff7390e1de11c9b16eb4485bea70b49c1f6df0` |

## Trace hashes

| File | SHA-256 |
|---|---|
| `evidence/repro.json` | `3c8bffe3bcad6f66aa05b9cd289c158bf46e00133ba6dfc00fc93af2482ab84d` |
| `evidence/matrix.json` | `adce69d7c6659382b286977f38169c1606bdeea6ed1738ed4c87ebb50698f52c` |
| `evidence/confirmfail.json` | `cf6c836d7437d930136887997a59b21f662733d0e7d0356e3c6f82c4e234dd79` |
| `evidence/happy.json` | `81b98a3fcc7d950600756aa68beeca7f43aabe81894638a36b513bdc61e1b193` |
| `evidence/shift.json` | `505925ed0a288279671ab689b4d4a1830ca1494c16a280e220d8b631ff6f98ee` |
| `evidence/tempo.json` | `a47bc470e0bfe9006bce4a11c3aaa68441d4bc931ff9166abb143bad5e98d420` |
| `evidence/len16.json` | `009bbeacfe343290e11661de72975c3a9e6768bc8de852e9c13b8bf4b5938ece` |
| `evidence/len32.json` | `d77bf810b53cce916377f5d8de677c2e69a483eb40bd65d3d9d2fa66cb169945` |
| `evidence/occupied.json` | `d04e337b39889c5fa25ca04608cbf0051d292467a189b2bb4b17983c95307efe` |
| `evidence/stale.json` | `acd5e0f7d729976465a1bb489806f804cbc7d8cc4240660740b00589be767c3b` |
| `evidence/recovery.json` | `e67b55bf6862c62c9f0ed63b4b81bc6f54526798bbe06011a07e9806648f9234` |

## Limitations

The container is shredded after these runs and is not committed. Pattern memory readback is not MIDI transmission. `disk_read` is the emulator hook. `emu_slice` was not started. The production cooperative PCM suites were not re-run and their expected results were not edited. `genesis_ui.c` changed only on the audio failure return; `check_code` and the UI matrix are the checks that were run.
