# C2-S WP1 reproduction commands

Worktree rooted at A2I tip `2e400d50024f0291aa9afc13631dd3b2134d3c8f`. Research branch `cursor/audio-lab-c2s-conservative-capacity`.

Toolchain: Ubuntu clang 18.1.3. Production `cfw/tools/verify.py` sha `30019d8d…` (unchanged). Cap 63 488 B.

## Builds

```bash
# C1 reference (irmerge)
bash research/audio_lab_c2s/tools/c2s_build.sh c1 /tmp/c2s-wt-c1 /tmp/c2s-out-c1

# C2 without nojump (sanity vs C2-R)
bash research/audio_lab_c2s/tools/c2s_build.sh c2 /tmp/c2s-wt-c2 /tmp/c2s-out-c2

# Primary candidate: irint + global -fno-jump-tables
bash research/audio_lab_c2s/tools/c2s_build.sh c2noj /tmp/c2s-wt-c2noj /tmp/c2s-out-c2noj

# Apply-testable keep variant (+72 B audio gc_keep)
C2S_KEEP_AUDIO_SYMS=1 bash research/audio_lab_c2s/tools/c2s_build.sh c2noj /tmp/c2s-wt-keep /tmp/c2s-out-keep

# Rejected / selective probes
bash research/audio_lab_c2s/tools/c2s_build.sh c1noj /tmp/c2s-wt-c1noj /tmp/c2s-out-c1noj
bash research/audio_lab_c2s/tools/c2s_build.sh c2noj_lfo /tmp/c2s-wt-lfo /tmp/c2s-out-lfo
```

Build script shreds transient `.ppf` after recording digests under `results/<mode>/provenance.txt`.

## Verifier components (production, unchanged)

```bash
# check_code over full text+rodata ranges (import via verify.py helpers)
python3 research/audio_lab_c2s/tools/c2s_verify_static.py <ppf> cfw/targets/playplus-1.3.0/target.json

python3 cfw/tests/emu_slice.py <ppf> cfw/targets/playplus-1.3.0/target.json rt1062
```

## Native Apply (c2noj_keep)

```bash
python3 research/audio_lab_c2s/tools/c2s_native_apply_vdev.py <c2noj_keep.ppf> \
  --a2e-fixtures <fixtures> --a2h-fixtures <fixtures> \
  --out research/audio_lab_c2s/results/apply_final
```

Expected headline sizes: C1 **63468**, c2noj **62984**, c2noj_keep **63056**.
