#!/usr/bin/env bash
# A2I: build F6 (Audio Lab + hardening) from an isolated G6D worktree.
# Candidate .ppf is emulator-only: never flash, upload or commit.
#
# usage: a2i_build.sh CODEGEN WORKDIR OUTDIR
#   CODEGEN  plain | irmerge (C1)
set -euo pipefail
CODEGEN=$1 WT=$2 OUT=$3
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
G6D=5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c
INTEG=$REPO/research/audio_lab_a2i/src/genesis_integration
A2G=$REPO/research/audio_lab_a2g
STOCK=${STOCK_PPF:-/agent/repos/freeplay/PlayPlus_v1.3.0.ppf}
[ ! -e "$WT" ] && [ ! -e "$OUT" ] || { echo "WORKDIR/OUTDIR must not exist" >&2; exit 2; }

G6D_GIT=${G6D_GIT:-/tmp/freeplay-g6d}; git -C "$G6D_GIT" worktree add -q --detach "$WT" "$G6D"
# Prefer a local G6D clone's objects if REPO is the freeplay research repo without G6D history:
# a2g_build uses the same pattern from freeplay which vendors G6D as commits — keep identical.
cp "$STOCK" "$WT/PlayPlus_v1.3.0.ppf"
cd "$WT"
[ "$CODEGEN" = irmerge ] && git apply "$A2G/src/patches/c1_build_irmerge.patch"
git apply "$INTEG/genesis_ui_audio_lab.patch" "$INTEG/target_symbols.patch"
cp "$INTEG/genesis_audio.c" "$INTEG/genesis_audio.h" cfw/src/
mkdir -p cfw/src/sys && cp "$INTEG/string.h" cfw/src/sys/
cp "$REPO/research/audio_lab_a2f/src/al_rhythm_s1.c" genesis/engine/al_rhythm.c
cp "$REPO/research/audio_lab_a2c/include/al_rhythm_min.h" genesis/include/
git apply "$INTEG/a2i_hardening.patch"
mkdir -p "$OUT"
{
  echo "config=F6_a2i codegen=$CODEGEN worktree=$WT g6d=$G6D"
  echo "repo_head=$(git -C "$REPO" rev-parse HEAD) integration=$INTEG"
  echo "date_utc=$(date -u +%FT%TZ)"
  echo "hardening=a2i_hardening.patch"
  clang --version | head -1
  echo "verify.py sha256 $(sha256sum cfw/tools/verify.py | cut -d' ' -f1)"
  echo "stock sha256 $(sha256sum PlayPlus_v1.3.0.ppf | cut -d' ' -f1)"
  git status --short
} > "$OUT/provenance.txt"
if [ "$CODEGEN" = irmerge ]; then export CFW_EXT_CODEGEN=irmerge; else unset CFW_EXT_CODEGEN; fi
rc=0
CFW_SKIP_LLD=1 python3 cfw/tools/build.py cfw/targets/playplus-1.3.0/target.json --out "$OUT" --no-verify > "$OUT/build.log" 2>&1 || rc=$?
echo "build exit $rc" >> "$OUT/provenance.txt"
python3 "$A2G/tools/artifact_hashes.py" "$WT" "$OUT" > "$OUT/artifacts.json"
exit $rc
