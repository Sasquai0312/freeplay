#!/usr/bin/env bash
# P1A-S research build on C2-A c2noj_keep baseline + diagnostic capture.
# Production verify.py unchanged. PPF shredded unless P1AS_KEEP_PPF=1.
#
# usage: p1as_build.sh MODE WORKDIR OUTDIR
#   MODE: baseline | diag
set -euo pipefail
MODE=$1 WT=$2 OUT=$3
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
G6D=5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c
INTEG=$REPO/research/audio_lab_a2i/src/genesis_integration
A2F=$REPO/research/audio_lab_a2f
STOCK=${STOCK_PPF:-/agent/repos/freeplay/PlayPlus_v1.3.0.ppf}
[ ! -e "$WT" ] && [ ! -e "$OUT" ] || { echo "WORKDIR/OUTDIR must not exist" >&2; exit 2; }

G6D_GIT=${G6D_GIT:-/tmp/freeplay-g6d}
git -C "$G6D_GIT" worktree add -q --detach "$WT" "$G6D"
cp "$STOCK" "$WT/PlayPlus_v1.3.0.ppf"
cd "$WT"

git apply "$A2F/src/patches/f1_build_ir_codegen.patch"
python3 "$REPO/research/audio_lab_c2s/tools/inject_nojumps.py" cfw/tools/build.py
git apply "$INTEG/genesis_ui_audio_lab.patch" "$INTEG/target_symbols.patch"
cp "$INTEG/genesis_audio.c" "$INTEG/genesis_audio.h" cfw/src/
mkdir -p cfw/src/sys && cp "$INTEG/string.h" cfw/src/sys/
cp "$REPO/research/audio_lab_a2f/src/al_rhythm_s1.c" genesis/engine/al_rhythm.c
cp "$REPO/research/audio_lab_a2c/include/al_rhythm_min.h" genesis/include/
git apply "$INTEG/a2i_hardening.patch"

# Always preserve Audio Lab gc_keep (c2noj_keep)
python3 - <<'PY'
import json
from pathlib import Path
p = Path('cfw/targets/playplus-1.3.0/target.json')
t = json.loads(p.read_text())
keep = [
    'genesis_audio_begin', 'genesis_audio_step', 'genesis_audio_cancel',
    'genesis_audio_get', 'genesis_audio_source_matches',
]
for img in t['images']:
    gk = set(img.get('gc_keep', []))
    gk.update(keep)
    img['gc_keep'] = sorted(gk)
p.write_text(json.dumps(t, indent=2) + '\n')
print('audio gc_keep ensured')
PY

if [ "$MODE" = diag ]; then
  cp "$REPO/research/audio_lab_p1as/src/genesis_heap_probe.c" \
     "$REPO/research/audio_lab_p1as/src/genesis_heap_probe.h" cfw/src/
  python3 "$REPO/research/audio_lab_p1as/tools/p1as_inject_diag.py" "$WT" 1
elif [ "$MODE" != baseline ]; then
  echo "unknown MODE $MODE" >&2; exit 2
fi

mkdir -p "$OUT"
{
  echo "config=F6_c2a_p1as mode=$MODE codegen=irint"
  echo "repo_head=$(git -C "$REPO" rev-parse HEAD)"
  echo "c2a_tip=cf73079b8c874903039c9542d7430ddce1dce9f3"
  echo "date_utc=$(date -u +%FT%TZ)"
  echo "policy=transient_ppf; P1AS research; not for flash/packaging"
  clang --version | head -1
  echo "verify.py $(sha256sum cfw/tools/verify.py | cut -d' ' -f1)"
  echo "stock $(sha256sum PlayPlus_v1.3.0.ppf | cut -d' ' -f1)"
  echo "CFW_EXT_CFLAGS=-fno-jump-tables (global)"
} > "$OUT/provenance.txt"

export CFW_EXT_CODEGEN=irint
export CFW_EXT_CFLAGS='-fno-jump-tables'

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
cp -f "$WT/cfw/targets/playplus-1.3.0/symbols.ld" "$OUT/" 2>/dev/null || true
cp -f "$WT/cfw/targets/playplus-1.3.0/target.json" "$OUT/" 2>/dev/null || true
cp -f "$WT/cfw/targets/playplus-1.3.0/link.map" "$OUT/" 2>/dev/null || true
# link.map is written next to ppf by build.py
[ -f "$OUT/link.map" ] || true

if [ "${P1AS_KEEP_PPF:-0}" != 1 ]; then
  find "$OUT" -type f -name '*.ppf' -print0 | while IFS= read -r -d '' f; do
    echo "shred $f" >> "$OUT/provenance.txt"
    shred -u "$f" 2>/dev/null || rm -f "$f"
  done
fi
echo "no_ppf=$(find "$OUT" -name '*.ppf' | wc -l)" >> "$OUT/provenance.txt"
exit $rc
