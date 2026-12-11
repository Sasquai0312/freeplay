#!/usr/bin/env bash
# A2F S3/S9: run the frozen G6D Genesis emulator suites on one image (emulator only).
#   genesis_emu_regress.sh IMAGE.ppf LABEL OUTDIR [G6D_TREE]
# Boots the image once (no SD content), then runs, unchanged from the G6D tree:
#   research/g5c_2/diagnostics/g5c2_interact.py   (G5C-2 Genesis interaction suite)
#   research/g6d/diagnostics/g6d_scale_seed.py    (G6D scale-source and seed suite)
set -u
ppf=$1; label=$2; out=$3; g6d=${4:-/tmp/freeplay-g6d}
work=/tmp/a2f-genesis-emu/$label
mkdir -p "$work" "$out"
snap=$work/boot.snap
if [ ! -f "$snap" ]; then
  (cd "$g6d" && VPLAY_DIR=$work python3 -c "
import sys, os
sys.path[:0] = ['cfw/vdev', 'cfw/tests', 'cfw/tools']
import boot, stage
if not os.path.exists('rebuild/export/functions.tsv'):
    boot.fnnames = lambda: hex
print(stage.stage('$ppf', None, '$snap', insns=23000 * 100_000, seconds=3600, quiet=True)[1])
") > "$out/${label}_boot.log" 2>&1
fi
sha256sum "$ppf" > "$out/${label}_image.sha256"
for t in research/g5c_2/diagnostics/g5c2_interact.py research/g6d/diagnostics/g6d_scale_seed.py; do
  name=$(basename "$t" .py)
  (cd "$g6d" && VPLAY_DIR=$work VPLAY_SNAP=$snap timeout 7200 python3 -u "$t" "$ppf") > "$out/${label}_${name}.log" 2>&1
  echo "EXIT=$?" >> "$out/${label}_${name}.log"
  echo "$label $name: $(grep -c '^PASS' "$out/${label}_${name}.log") PASS, $(grep -c '^FAIL' "$out/${label}_${name}.log") FAIL, $(tail -1 "$out/${label}_${name}.log")"
done
