#!/usr/bin/env bash
# C3-R measurement build. Same patches and flags as a2ja_build.sh.
# step_keep retains only genesis_audio_step in gc_keep so the Apply pacer
# can still bind. It does not adopt the result. PPF is shredded after the
# digest unless C2A_KEEP_PPF=1. Do not flash the output.
#
# usage: c3r_build.sh MODE WORKDIR OUTDIR
#   MODE: c2noj_keep | step_keep
set -euo pipefail
MODE=$1 WT=$2 OUT=$3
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

case $MODE in
  c1)
    git apply "$A2G/src/patches/c1_build_irmerge.patch"
    CODEGEN=irmerge
    ;;
  c2noj|c2noj_keep|step_keep)
    git apply "$A2F/src/patches/f1_build_ir_codegen.patch"
    CODEGEN=irint
    ;;
  *) echo "unknown MODE $MODE" >&2; exit 2 ;;
esac

python3 "$REPO/research/audio_lab_c2s/tools/inject_nojumps.py" cfw/tools/build.py

git apply "$INTEG/genesis_ui_audio_lab.patch" "$INTEG/target_symbols.patch"
cp "$INTEG/genesis_audio.c" "$INTEG/genesis_audio.h" cfw/src/
mkdir -p cfw/src/sys && cp "$INTEG/string.h" cfw/src/sys/
cp "$REPO/research/audio_lab_a2f/src/al_rhythm_s1.c" genesis/engine/al_rhythm.c
cp "$REPO/research/audio_lab_a2c/include/al_rhythm_min.h" genesis/include/
git apply "$INTEG/a2i_hardening.patch"
git apply "$REPO/research/audio_lab_a2ja/src/a2ja_session.patch"

if [ "$MODE" = c2noj_keep ] || [ "$MODE" = step_keep ]; then
  python3 - <<'PY' "$MODE"
import json, sys
from pathlib import Path
p = Path('cfw/targets/playplus-1.3.0/target.json')
t = json.loads(p.read_text())
if sys.argv[1] == 'step_keep':
    keep = ['genesis_audio_step']
else:
    keep = [
        'genesis_audio_begin', 'genesis_audio_step', 'genesis_audio_cancel',
        'genesis_audio_get', 'genesis_audio_source_matches',
    ]
for img in t['images']:
    gk = set(img.get('gc_keep', []))
    gk.update(keep)
    img['gc_keep'] = sorted(gk)
p.write_text(json.dumps(t, indent=2) + '\n')
print('gc_keep', ','.join(keep))
PY
fi

mkdir -p "$OUT"
{
  echo "config=C3R_measure mode=$MODE codegen=$CODEGEN base_script=a2ja_build.sh"
  echo "repo_head=$(git -C "$REPO" rev-parse HEAD)"
  echo "a2i_frozen=2e400d50024f0291aa9afc13631dd3b2134d3c8f"
  echo "c2s_tip=de6c777f46ea665882e361c99cc2054a8bd6338e"
  echo "date_utc=$(date -u +%FT%TZ)"
  echo "policy=transient_ppf_shredded_unless_C2A_KEEP_PPF; C3-R capacity measurement; not for flash/packaging/production"
  clang --version | head -1
  ld.lld --version | head -1
  echo "verify.py $(sha256sum cfw/tools/verify.py | cut -d' ' -f1)"
  echo "stock $(sha256sum PlayPlus_v1.3.0.ppf | cut -d' ' -f1)"
} > "$OUT/provenance.txt"

export CFW_EXT_CODEGEN=$CODEGEN
unset CFW_EXT_CFLAGS CFW_EXT_NOJUMP_GLOB CFW_EXT_NOJUMP_CODEGEN || true
case $MODE in
  c2noj|c2noj_keep|step_keep)
    export CFW_EXT_CFLAGS='-fno-jump-tables'
    echo "CFW_EXT_CFLAGS=$CFW_EXT_CFLAGS (global C→bc + codegen)" >> "$OUT/provenance.txt"
    ;;
  *)
    echo "nojump=off" >> "$OUT/provenance.txt"
    ;;
esac

rc=0
CFW_SKIP_LLD=1 python3 cfw/tools/build.py cfw/targets/playplus-1.3.0/target.json --out "$OUT" --no-verify \
  > "$OUT/build.log" 2>&1 || rc=$?
echo "build exit $rc" >> "$OUT/provenance.txt"

python3 - <<'PY' "$OUT"
from pathlib import Path
import re, hashlib, sys
out = Path(sys.argv[1])
md = next(out.glob("PlayPlus_FreePlay_01.md"), None)
prov = out / "provenance.txt"
extra = []
if md:
    t = md.read_text()
    m = re.search(r"0x60190b00\.\.0x([0-9a-f]+)", t)
    if m:
        extra.append(f"ext_span_bytes {int(m.group(1), 16) - 0x60190b00}")
    extra.append("report_sha256 " + hashlib.sha256(md.read_bytes()).hexdigest())
ppf = out / "PlayPlus_FreePlay_01.ppf"
if ppf.exists():
    extra.append("ppf_sha256 " + hashlib.sha256(ppf.read_bytes()).hexdigest())
prov.write_text(prov.read_text() + "\n".join(extra) + "\n")
PY

python3 "$REPO/research/audio_lab_c2s/tools/count_tbb.py" "$OUT" >> "$OUT/provenance.txt" || true

# Copy map/symbols for harness convenience
cp -f "$WT/cfw/targets/playplus-1.3.0/symbols.ld" "$OUT/" 2>/dev/null || true
cp -f "$WT/cfw/targets/playplus-1.3.0/target.json" "$OUT/" 2>/dev/null || true

if [ "${C2A_KEEP_PPF:-0}" != 1 ]; then
  find "$OUT" -type f -name '*.ppf' -print0 | while IFS= read -r -d '' f; do
    echo "shred $f" >> "$OUT/provenance.txt"
    shred -u "$f" 2>/dev/null || rm -f "$f"
  done
fi
echo "no_ppf=$(find "$OUT" -name '*.ppf' | wc -l)" >> "$OUT/provenance.txt"
exit $rc
