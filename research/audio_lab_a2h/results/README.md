# A2H results and reproduction

All commands run from the repository root at the A2H branch, unless a step says otherwise.

Inputs:
- The stock `PlayPlus_v1.3.0.ppf` is required in the repository root. It is gitignored and must never be
  committed.
- Every image built here is an **emulator-only candidate**: do not upload or flash it, and delete it
  afterwards.

## 1. Reference trees and C1 images

The G6D reference is `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c`, cloned at `/tmp/freeplay-g6d`.
Create the worktrees from that clone:

```bash
git -C /tmp/freeplay-g6d worktree add --detach /tmp/a2h-wt/F6g 5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c
git -C /tmp/freeplay-g6d worktree add --detach /tmp/a2h-wt/deep/path/F6h 5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c
git -C /tmp/freeplay-g6d worktree add --detach /tmp/a2h-wt/F1a 5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c
```

Build the three images:

```bash
I=$PWD/research/audio_lab_a2g/src/genesis_integration
research/audio_lab_a2g/tools/a2g_build.sh F6 irmerge /tmp/a2h-wt/F6g /tmp/a2h-build/F6g $I
research/audio_lab_a2g/tools/a2g_build.sh F6 irmerge /tmp/a2h-wt/deep/path/F6h /tmp/a2h-build/F6h $I
research/audio_lab_a2g/tools/a2g_build.sh F0 irmerge /tmp/a2h-wt/F1a /tmp/a2h-build/F1a
```

Verify each image:

```bash
python3 /tmp/a2h-wt/F6g/cfw/tools/verify.py /tmp/a2h-wt/F6g/cfw/targets/playplus-1.3.0/target.json \
  /tmp/a2h-build/F6g/PlayPlus_FreePlay_01.ppf
```

Expected results are in `baseline/image_sha256.txt`, `baseline/verify_*.txt` and
`baseline/build_provenance/`.

## 2. Frozen baseline (§5, §18)

```bash
bash research/audio_lab_a2h/results/baseline/chain_a.sh
bash research/audio_lab_a2h/results/baseline/chain_b.sh
bash research/audio_lab_a2h/results/baseline/host.sh
```

| Script | Runs |
|---|---|
| `chain_a.sh` | `verify.py`, image hashes, frozen A1/A2C/A2D, Genesis host, A2E reproduction |
| `chain_b.sh` | Genesis emulator seven-lab, scale/seed and eight-lab suites, and the A2G R2 |
| `host.sh` | Heap check, session, S1 equivalence, S1 ARM differential |

The frozen host suites rewrite timing lines in committed A2B/A2C reports. Restore those files with
`git checkout`; `baseline/frozen_rerun_timing_diff.txt` shows the difference is timing only.

## 3. Native Apply (§6–§10, §15, §16)

```bash
python3 research/audio_lab_a2h/tools/gen_a2h_fixtures.py /tmp/a2h-fixtures
cd research/audio_lab_a2h/tools
python3 a2h_native_apply_vdev.py /tmp/a2h-build/F6g/PlayPlus_FreePlay_01.ppf \
  --a2e-fixtures /tmp/a2e-fixtures --a2h-fixtures /tmp/a2h-fixtures --out /tmp/a2h-out/apply_final
python3 a2h_summarize.py /tmp/a2h-out/apply_final > ../PATTERN_READBACK_RESULTS.md
```

The A2E fixtures come from `make -C research/audio_lab_a2e BUILD=/tmp/a2h-a2e fixtures`; copy or link
them to `/tmp/a2e-fixtures`.

- `--only case1,case2` runs a subset.
- `A2H_WATCH=lo:len,...` (hex) adds memory-write watches, as in the `apply_roll2` evidence:
  `A2H_WATCH=20040174:20,2003b398:4 ... --only rollover_wrap`.

Committed outputs are in `apply/final/` and `apply/rollover_watch/`.

## 4. MIDI capture (§11)

```bash
S=/tmp/a2g-r2-vplay/PlayPlus_FreePlay_01.ppf.a2g.boot.snap
python3 research/audio_lab_a2h/tools/a2h_midi_probe.py /tmp/a2h-build/F6g/PlayPlus_FreePlay_01.ppf $S --out /tmp/a2h-out/midi_probe
python3 research/audio_lab_a2h/tools/a2h_midi_probe.py /tmp/a2h-build/F6g/PlayPlus_FreePlay_01.ppf $S --out /tmp/a2h-out/midi_probe_irq --uart-irq
```

The boot snapshot is created by the first R2 run (`chain_b.sh`). Outputs are in `midi/`.

## 5. Interrupts and allocator (§12, §13)

```bash
python3 research/audio_lab_a2g/tools/irq_inventory.py /tmp/a2h-build/F6g/PlayPlus_FreePlay_01.ppf $S \
  --pins research/audio_lab_a2h/results/irq/a2h_manual_resolutions.json --out /tmp/a2h-out/irq
python3 research/audio_lab_a2h/tools/alloc_lock_scan.py /tmp/freeplay-g6d > research/audio_lab_a2h/results/static/alloc_lock_scan.txt
python3 research/audio_lab_a2h/tools/toastscan.py 0x600d99c0 /tmp/freeplay-g6d > research/audio_lab_a2h/results/static/toast_call_closure.txt
```

## 6. Rollover reset condition (§15)

```bash
python3 research/audio_lab_a2h/tools/warm_reset_model.py /tmp/a2h-build/F6g/PlayPlus_FreePlay_01.ppf 6000 0xcf080100 0xf0000000
python3 research/audio_lab_a2h/tools/warm_reset_model.py /tmp/a2h-build/F6g/PlayPlus_FreePlay_01.ppf 6000 0xcf080100 0x100
```

The outputs are `rollover/warm_reset_rc_long.txt` and `rollover/warm_reset_rc_short.txt`. Each output
header records the seeded values.
