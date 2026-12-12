#!/usr/bin/env bash
# P1A-R: reproduce diagnostic link measurements without retaining any PPF.
# build.py still synthesizes a transient .ppf; this script shreds it before exit.
# usage: p1ar_build_linkonly.sh WORKDIR OUTDIR
set -euo pipefail
WT=$1 OUT=$2
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
P1A=$REPO/research/audio_lab_p1a
P1AR=$REPO/research/audio_lab_p1ar
# Prefer P1AR-updated patches if present, else P1A originals
UI_PATCH=$P1A/src/p1a_probe_ui.patch
SYM_PATCH=$P1A/src/p1a_symbols.patch
PROBE_C=$P1A/src/genesis_heap_probe.c
PROBE_H=$P1A/src/genesis_heap_probe.h
[ -f "$P1AR/src/p1ar_probe_ui.patch" ] && UI_PATCH=$P1AR/src/p1ar_probe_ui.patch
[ -f "$P1AR/src/genesis_heap_probe.c" ] && PROBE_C=$P1AR/src/genesis_heap_probe.c
[ -f "$P1AR/src/genesis_heap_probe.h" ] && PROBE_H=$P1AR/src/genesis_heap_probe.h
[ -f "$P1AR/src/p1a_symbols.patch" ] && SYM_PATCH=$P1AR/src/p1a_symbols.patch

G6D=5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c
A2G=$REPO/research/audio_lab_a2g
STOCK=${STOCK_PPF:-/agent/repos/freeplay/PlayPlus_v1.3.0.ppf}
[ ! -e "$WT" ] && [ ! -e "$OUT" ] || { echo "WORKDIR/OUTDIR must not exist" >&2; exit 2; }

G6D_GIT=${G6D_GIT:-/tmp/freeplay-g6d}
git -C "$G6D_GIT" worktree add -q --detach "$WT" "$G6D"
cp "$STOCK" "$WT/PlayPlus_v1.3.0.ppf"
cd "$WT"
git apply "$A2G/src/patches/c1_build_irmerge.patch"
git apply "$SYM_PATCH"
cp "$PROBE_C" "$PROBE_H" cfw/src/
git apply "$UI_PATCH"
mkdir -p "$OUT"
{
  echo "config=F1a_p1ar_probe codegen=irmerge"
  echo "repo_head=$(git -C "$REPO" rev-parse HEAD)"
  echo "date_utc=$(date -u +%FT%TZ)"
  echo "policy=transient_ppf_shredded; not for flash"
  echo "verify.py $(sha256sum cfw/tools/verify.py | cut -d' ' -f1)"
} > "$OUT/provenance.txt"
export CFW_EXT_CODEGEN=irmerge
rc=0
CFW_SKIP_LLD=1 python3 cfw/tools/build.py cfw/targets/playplus-1.3.0/target.json --out "$OUT" --no-verify > "$OUT/build.log" 2>&1 || rc=$?
echo "build exit $rc" >> "$OUT/provenance.txt"
# Capture extension size from report before shredding PPF
python3 - <<'PY' "$OUT" >> "$OUT/provenance.txt"
import re,sys,pathlib
out=pathlib.Path(sys.argv[1])
md=next(out.glob('PlayPlus_FreePlay_01.md'), None)
if md:
    t=md.read_text()
    m=re.search(r'ext(?:ension)?[^0-9]*([0-9]+)\s*bytes', t, re.I)
    # also look for typical report lines
    for pat in [r'ext region.*?([0-9]+)', r'([0-9]+) / [0-9]+ bytes', r'used.*?([0-9]+)']:
        pass
    print('report_sha256', __import__('hashlib').sha256(md.read_bytes()).hexdigest())
    # parse "NNN bytes" near ext
    for line in t.splitlines():
        if 'ext' in line.lower() and any(c.isdigit() for c in line):
            if 'byte' in line.lower() or '/' in line:
                print('report_line', line.strip()[:200])
PY
# Hash link artifacts; shred every ppf
python3 "$A2G/tools/artifact_hashes.py" "$WT" "$OUT" > "$OUT/artifacts.json" || true
# Shred PPFs — never retain flashable image
find "$OUT" -type f -name '*.ppf' -print0 | while IFS= read -r -d '' ppf; do
  echo "shred $ppf" >> "$OUT/provenance.txt"
  sha256sum "$ppf" >> "$OUT/provenance.txt" || true
  shred -u "$ppf" 2>/dev/null || rm -f "$ppf"
done
rmdir "$OUT/FORBIDDEN_PPF" 2>/dev/null || true
left=$(find "$OUT" -type f -name '*.ppf' | wc -l)
if [ "$left" -ne 0 ]; then
  echo "ERROR: ppf still present" >&2; exit 3
fi
echo "no_ppf_retained=1" >> "$OUT/provenance.txt"
exit $rc
