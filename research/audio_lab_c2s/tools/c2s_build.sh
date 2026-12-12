#!/usr/bin/env bash
# C2-S research build: A2I F6 with C1/C2 ± -fno-jump-tables.
# Production verify.py unchanged. PPF shredded. Not for flash/adoption.
#
# usage: c2s_build.sh MODE WORKDIR OUTDIR
#   MODE: c1 | c2 | c2noj | c1noj | c2noj_lfo | c2noj_lfo_bc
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
  c1|c1noj)
    git apply "$A2G/src/patches/c1_build_irmerge.patch"
    CODEGEN=irmerge
    ;;
  c2|c2noj|c2noj_lfo|c2noj_lfo_bc)
    git apply "$A2F/src/patches/f1_build_ir_codegen.patch"
    CODEGEN=irint
    ;;
  *) echo "unknown MODE $MODE" >&2; exit 2 ;;
esac

# Inject research-only CFLAGS hooks into this worktree's build.py
python3 "$REPO/research/audio_lab_c2s/tools/inject_nojumps.py" cfw/tools/build.py

git apply "$INTEG/genesis_ui_audio_lab.patch" "$INTEG/target_symbols.patch"
cp "$INTEG/genesis_audio.c" "$INTEG/genesis_audio.h" cfw/src/
mkdir -p cfw/src/sys && cp "$INTEG/string.h" cfw/src/sys/
cp "$REPO/research/audio_lab_a2f/src/al_rhythm_s1.c" genesis/engine/al_rhythm.c
cp "$REPO/research/audio_lab_a2c/include/al_rhythm_min.h" genesis/include/
git apply "$INTEG/a2i_hardening.patch"

# Optional: keep Audio Lab symbols named under irint so offline Apply hooks can bind.
if [ "${C2S_KEEP_AUDIO_SYMS:-0}" = 1 ]; then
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
print('gc_keep audio symbols added')
PY
fi

mkdir -p "$OUT"
{
  echo "config=F6_a2i_c2s mode=$MODE codegen=$CODEGEN"
  echo "repo_head=$(git -C "$REPO" rev-parse HEAD)"
  echo "a2i_frozen=2e400d50024f0291aa9afc13631dd3b2134d3c8f"
  echo "c2r_evidence=0213dc7ebaff2977e55b709f5ce4833cc94bf109"
  echo "date_utc=$(date -u +%FT%TZ)"
  echo "policy=transient_ppf_shredded; C2S research only; not for flash/adoption"
  clang --version | head -1
  echo "verify.py $(sha256sum cfw/tools/verify.py | cut -d' ' -f1)"
  echo "stock $(sha256sum PlayPlus_v1.3.0.ppf | cut -d' ' -f1)"
} > "$OUT/provenance.txt"

export CFW_EXT_CODEGEN=$CODEGEN
unset CFW_EXT_CFLAGS CFW_EXT_NOJUMP_GLOB CFW_EXT_NOJUMP_CODEGEN || true
case $MODE in
  c2noj|c1noj)
    export CFW_EXT_CFLAGS='-fno-jump-tables'
    echo "CFW_EXT_CFLAGS=$CFW_EXT_CFLAGS (global C→bc + codegen)" >> "$OUT/provenance.txt"
    ;;
  c2noj_lfo)
    export CFW_EXT_NOJUMP_GLOB='*lfo*'
    export CFW_EXT_NOJUMP_CODEGEN=1
    echo "selective C→bc nojump glob=*lfo*; final codegen nojump=1" >> "$OUT/provenance.txt"
    ;;
  c2noj_lfo_bc)
    export CFW_EXT_NOJUMP_GLOB='*lfo*'
    export CFW_EXT_NOJUMP_CODEGEN=0
    echo "selective C→bc nojump glob=*lfo*; final codegen nojump=0" >> "$OUT/provenance.txt"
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

find "$OUT" -type f -name '*.ppf' -print0 | while IFS= read -r -d '' f; do
  echo "shred $f" >> "$OUT/provenance.txt"
  shred -u "$f" 2>/dev/null || rm -f "$f"
done
echo "no_ppf=$(find "$OUT" -name '*.ppf' | wc -l)" >> "$OUT/provenance.txt"
exit $rc
