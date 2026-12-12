# A2I results reproduction

```bash
# Hardened F6 image (emulator only)
bash research/audio_lab_a2i/tools/a2i_build.sh irmerge /tmp/a2i-wt/F6i /tmp/a2i-build/F6i

# Apply harness (disposable projects)
python3 research/audio_lab_a2i/tools/gen_a2i_fixtures.py /tmp/a2i-fixtures
VPLAY_DIR=/tmp/a2i-vplay python3 research/audio_lab_a2i/tools/a2i_native_apply_vdev.py \
  /tmp/a2i-build/F6i/PlayPlus_FreePlay_01.ppf \
  --a2e-fixtures /tmp/a2e-fixtures --a2h-fixtures /tmp/a2i-fixtures \
  --out /tmp/a2i-out/apply_final

# IRQ inventory (A2H pins reused)
python3 research/audio_lab_a2g/tools/irq_inventory.py F6.ppf boot.snap \
  --pins research/audio_lab_a2i/results/irq/a2h_manual_resolutions.json --out /tmp/a2i-out/irq
```

Delete candidate `.ppf` files after use. Never flash.
