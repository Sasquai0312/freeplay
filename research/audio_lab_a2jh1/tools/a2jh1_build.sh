#!/usr/bin/env bash
# A2J-H1 offline prototype link. The container is kept only when C2A_KEEP_PPF=1.
# Do not flash it.
# usage: a2jh1_build.sh WORKDIR OUTDIR
set -euo pipefail
WT=$1 OUT=$2
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
INTEG=$REPO/research/audio_lab_a2i/src/genesis_integration
A2F=$REPO/research/audio_lab_a2f
STOCK=${STOCK_PPF:-/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf}
[ ! -e "$WT" ] && [ ! -e "$OUT" ] || { echo "WORKDIR/OUTDIR must not exist" >&2; exit 2; }
G6D_GIT=${G6D_GIT:-/tmp/freeplay-g6d}
git -C "$G6D_GIT" worktree add -q --detach "$WT" 5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c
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
git apply "$REPO/research/audio_lab_a2ja/src/a2ja_session.patch"
python3 - <<'PY'
import json
from pathlib import Path
p = Path('cfw/targets/playplus-1.3.0/target.json')
t = json.loads(p.read_text())
keep = [
    'genesis_audio_begin', 'genesis_audio_step', 'genesis_audio_cancel',
    'genesis_audio_get', 'genesis_audio_source_matches', 'genesis_audio_load',
    'genesis_audio_retire', 'genesis_audio_tempo_ok', 'genesis_audio_event_word',
    'genesis_heap_fits',
]
for img in t['images']:
    gk = set(img.get('gc_keep', []))
    gk.update(keep)
    img['gc_keep'] = sorted(gk)
p.write_text(json.dumps(t, indent=2) + '\n')
print('gc_keep', ','.join(keep))
PY
python3 "$REPO/research/audio_lab_a2jh1/tools/apply_candidate.py" "$WT" "$REPO"
mkdir -p "$OUT"
{
  echo "config=A2JH1_prototype codegen=irint"
  echo "repo_head=$(git -C "$REPO" rev-parse HEAD)"
  echo "parent_a2jh0=f6658d2baf4cf33c6bf24f99d7ea09cd46749705"
  echo "date_utc=$(date -u +%FT%TZ)"
  echo "policy=transient_ppf_shredded_unless_C2A_KEEP_PPF; A2J-H1 offline prototype; not for flash"
  clang --version | head -1
  echo "verify.py $(sha256sum cfw/tools/verify.py | cut -d' ' -f1)"
  echo "stock $(sha256sum PlayPlus_v1.3.0.ppf | cut -d' ' -f1)"
  echo "genesis_audio.c $(sha256sum cfw/src/genesis_audio.c | cut -d' ' -f1)"
  echo "snapshot_load.c $(sha256sum cfw/src/snapshot_load.c | cut -d' ' -f1)"
  echo "genesis_ui.c $(sha256sum cfw/src/genesis_ui.c | cut -d' ' -f1)"
} > "$OUT/provenance.txt"
export CFW_EXT_CODEGEN=irint
unset CFW_EXT_CFLAGS || true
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
mapf = out / "link.map"
if mapf.exists():
    extra.append("link_map_sha256 " + hashlib.sha256(mapf.read_bytes()).hexdigest())
prov.write_text(prov.read_text() + "\n".join(extra) + "\n")
PY
python3 - <<'PY' "$OUT" >> "$OUT/provenance.txt"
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
echo "no_ppf=$(find "$OUT" -name '*.ppf' | wc -l | tr -d ' ')" >> "$OUT/provenance.txt"
exit $rc
