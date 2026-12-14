#!/usr/bin/env bash
# C3-R2 non-production measurement link. Same inputs as a2ja_build.sh.
# The container is shredded after its digest unless C2A_KEEP_PPF=1.
# Do not flash the output. Do not treat it as an Audio Lab build.
#
# usage: c3r2_build.sh MODE WORKDIR OUTDIR
#   MODE: r0 r2 r3 r4 r5 r6 r7 r7b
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
  r0|r2|r3|r4|r5|r6|r7|r7b)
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

python3 - <<'PY' "$MODE"
import json, sys
from pathlib import Path
p = Path('cfw/targets/playplus-1.3.0/target.json')
t = json.loads(p.read_text())
if sys.argv[1] == 'r6':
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

python3 "$REPO/research/audio_lab_c3r2/tools/apply_candidate.py" "$MODE" "$WT" "$REPO"

mkdir -p "$OUT"
{
  echo "config=C3R2_measure mode=$MODE codegen=$CODEGEN base_script=a2ja_build.sh"
  echo "repo_head=$(git -C "$REPO" rev-parse HEAD)"
  echo "parent_c3r=a8d68cd5d76de5ad507232783caaeb2ceebdf5db"
  echo "a2i_frozen=2e400d50024f0291aa9afc13631dd3b2134d3c8f"
  echo "date_utc=$(date -u +%FT%TZ)"
  echo "policy=transient_ppf_shredded_unless_C2A_KEEP_PPF; C3-R2 measurement; not for flash/packaging/production"
  clang --version | head -1
  ld.lld --version | head -1
  echo "verify.py $(sha256sum cfw/tools/verify.py | cut -d' ' -f1)"
  echo "stock $(sha256sum PlayPlus_v1.3.0.ppf | cut -d' ' -f1)"
  if [ -f cfw/src/c3r2_mode.h ]; then
    echo "mode_header $(sha256sum cfw/src/c3r2_mode.h | cut -d' ' -f1)"
  fi
  echo "genesis_audio.c $(sha256sum cfw/src/genesis_audio.c | cut -d' ' -f1)"
} > "$OUT/provenance.txt"

export CFW_EXT_CODEGEN=$CODEGEN
unset CFW_EXT_CFLAGS CFW_EXT_NOJUMP_GLOB CFW_EXT_NOJUMP_CODEGEN || true
export CFW_EXT_CFLAGS='-fno-jump-tables'
echo "CFW_EXT_CFLAGS=$CFW_EXT_CFLAGS (global C→bc + codegen)" >> "$OUT/provenance.txt"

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
mapf = out / "link.map"
if mapf.exists():
    extra.append("link_map_sha256 " + hashlib.sha256(mapf.read_bytes()).hexdigest())
prov.write_text(prov.read_text() + "\n".join(extra) + "\n")
PY

python3 - <<'PY' "$OUT" >> "$OUT/provenance.txt"
"""Count tbb/tbh in the merged extension object. C3-R showed this agrees with count_tbb.py on the reproduced image."""
import sys
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
from elftools.elf.elffile import ELFFile
out = Path(sys.argv[1])
obj = out / "rt1062_ext_merged.o"
if not obj.exists():
    print("merged_object_tbb_tbh missing")
    raise SystemExit(0)
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
n = 0
ef = ELFFile(open(obj, "rb"))
for sec in ef.iter_sections():
    if not sec.name.startswith(".text"):
        continue
    for ins in md.disasm(sec.data(), 0):
        if ins.mnemonic in ("tbb", "tbh"):
            n += 1
print(f"merged_object_tbb_tbh {n}")
PY

if [ "${C2A_KEEP_PPF:-0}" != 1 ]; then
  find "$OUT" -type f -name '*.ppf' -print0 | while IFS= read -r -d '' f; do
    echo "shred $f" >> "$OUT/provenance.txt"
    shred -u "$f" 2>/dev/null || rm -f "$f"
  done
fi
echo "no_ppf=$(find "$OUT" -name '*.ppf' | wc -l)" >> "$OUT/provenance.txt"
exit $rc
