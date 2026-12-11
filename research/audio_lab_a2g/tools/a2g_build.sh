#!/usr/bin/env bash
# A2G: build one configuration from a fresh, isolated worktree of the frozen G6D commit and record
# its provenance. The candidate .ppf is for emulation only: never flash, upload or commit it.
#
# usage: a2g_build.sh CONFIG CODEGEN WORKDIR OUTDIR [INTEGRATION_DIR]
#   CONFIG          F0 (G6D) | F6 (G6D + complete Audio lab)
#   CODEGEN         plain (unpatched production build.py) | irmerge (C1 patch applied)
#   WORKDIR         new worktree path (must not exist)
#   OUTDIR          build output directory (must not exist)
#   INTEGRATION_DIR Audio lab sources/patches (default: research/audio_lab_a2f/src/genesis_integration)
set -euo pipefail
CONFIG=$1 CODEGEN=$2 WT=$3 OUT=$4
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
G6D=5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c
INTEG=${5:-$REPO/research/audio_lab_a2f/src/genesis_integration}
A2G=$REPO/research/audio_lab_a2g
STOCK=${STOCK_PPF:-$REPO/PlayPlus_v1.3.0.ppf}
[ ! -e "$WT" ] && [ ! -e "$OUT" ] || { echo "WORKDIR/OUTDIR must not exist" >&2; exit 2; }

git -C "$REPO" worktree add -q --detach "$WT" "$G6D"
cp "$STOCK" "$WT/PlayPlus_v1.3.0.ppf"
cd "$WT"
[ "$CODEGEN" = irmerge ] && git apply "$A2G/src/patches/c1_build_irmerge.patch"
if [ "$CONFIG" = F6 ]; then
  git apply "$INTEG/genesis_ui_audio_lab.patch" "$INTEG/target_symbols.patch"
  cp "$INTEG/genesis_audio.c" "$INTEG/genesis_audio.h" cfw/src/
  mkdir -p cfw/src/sys && cp "$INTEG/string.h" cfw/src/sys/
  cp "$REPO/research/audio_lab_a2f/src/al_rhythm_s1.c" genesis/engine/al_rhythm.c
  cp "$REPO/research/audio_lab_a2c/include/al_rhythm_min.h" genesis/include/
fi
mkdir -p "$OUT"
{
  echo "config=$CONFIG codegen=$CODEGEN worktree=$WT g6d=$G6D"
  echo "repo_head=$(git -C "$REPO" rev-parse HEAD) integration=$INTEG"
  echo "date_utc=$(date -u +%FT%TZ)"
  clang --version | head -1; llvm-link --version | grep -m1 version; python3 --version
  python3 -c 'import unicorn, capstone; print("unicorn", unicorn.__version__, "capstone", capstone.__version__)'
  echo "build.py sha256 $(sha256sum cfw/tools/build.py | cut -d' ' -f1)"
  echo "link.py  sha256 $(sha256sum cfw/tools/link.py | cut -d' ' -f1)"
  echo "verify.py sha256 $(sha256sum cfw/tools/verify.py | cut -d' ' -f1)"
  echo "stock sha256 $(sha256sum PlayPlus_v1.3.0.ppf | cut -d' ' -f1)"
  echo "--- worktree changes against G6D"
  git status --short
} > "$OUT/provenance.txt"
if [ "$CODEGEN" = irmerge ]; then export CFW_EXT_CODEGEN=irmerge; else unset CFW_EXT_CODEGEN; fi
rc=0
CFW_SKIP_LLD=1 python3 cfw/tools/build.py cfw/targets/playplus-1.3.0/target.json --out "$OUT" > "$OUT/build.log" 2>&1 || rc=$?
echo "build exit $rc" >> "$OUT/provenance.txt"
python3 "$A2G/tools/artifact_hashes.py" "$WT" "$OUT" > "$OUT/artifacts.json"
