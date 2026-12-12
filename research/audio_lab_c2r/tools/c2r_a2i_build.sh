#!/usr/bin/env bash
# Build A2I F6 with irmerge (C1) or irint (C2 research). Shred PPF.
set -euo pipefail
CODEGEN=$1 WT=$2 OUT=$3
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
G6D=5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c
INTEG=$REPO/research/audio_lab_a2i/src/genesis_integration
A2G=$REPO/research/audio_lab_a2g
A2F=$REPO/research/audio_lab_a2f
STOCK=${STOCK_PPF:-/agent/repos/freeplay/PlayPlus_v1.3.0.ppf}
[ ! -e "$WT" ] && [ ! -e "$OUT" ] || { echo "WORKDIR/OUTDIR must not exist" >&2; exit 2; }
G6D_GIT=${G6D_GIT:-/tmp/freeplay-g6d}
git -C "$G6D_GIT" worktree add -q --detach "$WT" "$G6D"
cp "$STOCK" "$WT/PlayPlus_v1.3.0.ppf"
cd "$WT"
if [ "$CODEGEN" = irmerge ]; then
  git apply "$A2G/src/patches/c1_build_irmerge.patch"
elif [ "$CODEGEN" = irint ]; then
  git apply "$A2F/src/patches/f1_build_ir_codegen.patch"
else
  echo "CODEGEN irmerge|irint" >&2; exit 2
fi
git apply "$INTEG/genesis_ui_audio_lab.patch" "$INTEG/target_symbols.patch"
cp "$INTEG/genesis_audio.c" "$INTEG/genesis_audio.h" cfw/src/
mkdir -p cfw/src/sys && cp "$INTEG/string.h" cfw/src/sys/
cp "$REPO/research/audio_lab_a2f/src/al_rhythm_s1.c" genesis/engine/al_rhythm.c
cp "$REPO/research/audio_lab_a2c/include/al_rhythm_min.h" genesis/include/
git apply "$INTEG/a2i_hardening.patch"
mkdir -p "$OUT"
{
  echo "config=F6_a2i_c2r codegen=$CODEGEN"
  echo "repo_head=$(git -C "$REPO" rev-parse HEAD)"
  echo "date_utc=$(date -u +%FT%TZ)"
  echo "policy=transient_ppf_shredded; C2 not adopted"
  clang --version | head -1
  echo "verify.py $(sha256sum cfw/tools/verify.py | cut -d' ' -f1)"
} > "$OUT/provenance.txt"
export CFW_EXT_CODEGEN=$CODEGEN
rc=0
CFW_SKIP_LLD=1 python3 cfw/tools/build.py cfw/targets/playplus-1.3.0/target.json --out "$OUT" --no-verify > "$OUT/build.log" 2>&1 || rc=$?
echo "build exit $rc" >> "$OUT/provenance.txt"
python3 - <<PY
from pathlib import Path
import re, hashlib
out=Path("$OUT")
md=next(out.glob("PlayPlus_FreePlay_01.md"), None)
if md:
    t=md.read_text(); m=re.search(r"0x60190b00\.\.0x([0-9a-f]+)", t)
    if m: open("$OUT/provenance.txt","a").write(f"ext_span_bytes {int(m.group(1),16)-0x60190b00}\n")
    open("$OUT/provenance.txt","a").write("report_sha256 "+hashlib.sha256(md.read_bytes()).hexdigest()+"\n")
PY
if ls "$OUT"/*.ppf >/dev/null 2>&1; then
  ppf=$(ls "$OUT"/*.ppf | head -1)
  sha256sum "$ppf" >> "$OUT/provenance.txt"
  set +e
  python3 cfw/tools/verify.py "$OUT" > "$OUT/verify_production.log" 2>&1
  echo "production_verify_exit $?" >> "$OUT/provenance.txt"
  set -e
fi
find "$OUT" -type f -name '*.ppf' -print0 | while IFS= read -r -d '' f; do shred -u "$f" 2>/dev/null || rm -f "$f"; done
echo "no_ppf=$(find "$OUT" -name '*.ppf' | wc -l)" >> "$OUT/provenance.txt"
exit $rc
