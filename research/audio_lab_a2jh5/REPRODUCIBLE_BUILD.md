# A2J-H5 reproducible build (frozen H4 image)

Firmware changes are **not** authorized in H5. This documents how the frozen image was produced in H4 and verified here.

## One-shot recipe (H4)

1. Detached worktree from `/tmp/freeplay-g6d` @ Genesis G6D tip with stock `PlayPlus_v1.3.0.ppf`.
2. Apply Audio Lab patches (`genesis_ui_audio_lab`, target symbols, `genesis_audio.*`), A2I hardening, A2JA session, irint/nojumps injectors.
3. Run `apply_candidate.py` (H1 rhythm binding).
4. Copy repo `cfw/src/screen.c` (H2A ownership) and inject startup ownership / `cfw_reset_init` hook.
5. Apply `research/audio_lab_a2jh4/tools/a2jh4_err_encoder_swallow.patch` (ST_ERR encoder consume).
6. Build:

```bash
export CFW_EXT_CODEGEN=irint
export CFW_EXT_CFLAGS='-fno-jump-tables'
export CFW_SKIP_LLD=1
C2A_KEEP_PPF=1 bash research/audio_lab_a2jh4/tools/a2jh4_build.sh /tmp/a2jh4-corr-wt /tmp/a2jh4-corr
```

7. Require output SHA-256:

`6042e06212d80a15fea20c40223542da7511d856307c3ed6e85b68cfb99c5524`

## H5 verification commands

```bash
sha256sum /tmp/a2jh5-frozen/PlayPlus_FreePlay_01.ppf
python3 cfw/tests/emu_slice.py /tmp/a2jh5-frozen/PlayPlus_FreePlay_01.ppf \
  cfw/targets/playplus-1.3.0/target.json rt1062
# expect: 43/43 passed; Bytes outside cave+hooks | 0
```

Repository `cfw/src` alone does **not** fully describe the Audio Lab image: Audio Lab patches, candidate rewrite, and H2A `screen.c` overlays are required (see manifest).
