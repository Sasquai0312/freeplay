#!/usr/bin/env bash
# P1AS-R independent diagnostic-only build (G6D Genesis, NO Audio Lab).
# C1/irmerge (verified P1A config). Production verify.py unchanged.
# PPF shredded unless P1ASR_KEEP_PPF=1. Not for flash/packaging.
#
# usage: p1asr_build.sh MODE WORKDIR OUTDIR
#   MODE: baseline | capture | present
#     baseline = G6D+C1 only (no probe)
#     capture  = + numeric probe, no panel text_f (still stores line for harness)
#     present  = capture + text_f presentation (default diagnostic candidate)
set -euo pipefail
MODE=$1 WT=$2 OUT=$3
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
G6D=5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c
A2G=$REPO/research/audio_lab_a2g
P1ASR=$REPO/research/audio_lab_p1asr
STOCK=${STOCK_PPF:-/agent/repos/freeplay/PlayPlus_v1.3.0.ppf}
[ ! -e "$WT" ] && [ ! -e "$OUT" ] || { echo "WORKDIR/OUTDIR must not exist" >&2; exit 2; }

G6D_GIT=${G6D_GIT:-/tmp/freeplay-g6d}
git -C "$G6D_GIT" worktree add -q --detach "$WT" "$G6D"
cp "$STOCK" "$WT/PlayPlus_v1.3.0.ppf"
cd "$WT"

# Verified C1 configuration (P1A independent diagnostic lineage) — not C2 Audio Lab.
git apply "$A2G/src/patches/c1_build_irmerge.patch"

if [ "$MODE" != baseline ]; then
  cp "$P1ASR/src/genesis_heap_probe.c" "$P1ASR/src/genesis_heap_probe.h" cfw/src/
  python3 "$P1ASR/tools/p1asr_inject.py" "$WT"
  if [ "$MODE" = capture ]; then
    # Strip panel presentation (format+text_f) for capture-only size measurement.
    python3 - <<'PY'
from pathlib import Path
import re
p = Path('cfw/src/genesis_ui.c')
t = p.read_text()
pat = re.compile(
    r"\n        /\* Deferred numeric diagnostic line \(presentation gate separate\)\. \*/\n"
    r"        if \(g->diag_valid\) \{.*?\n        \}\n\n",
    re.S,
)
nt, n = pat.subn("\n", t, count=1)
if n:
    p.write_text(nt)
    print("stripped text_f presentation for capture-only")
else:
    raise SystemExit("capture-only strip failed: render block missing")
PY
  fi
fi

mkdir -p "$OUT"
{
  echo "config=F1a_p1asr mode=$MODE codegen=irmerge"
  echo "repo_head=$(git -C "$REPO" rev-parse HEAD)"
  echo "p1as_tip=d43c1e40510bdba7ad2318f25e35f041a1aad3d3"
  echo "p1a_tip=cf5d3b1827f489d1def066e000d2b0ba4a321247"
  echo "c2a_tip=cf73079b8c874903039c9542d7430ddce1dce9f3"
  echo "date_utc=$(date -u +%FT%TZ)"
  echo "policy=independent diagnostic-only; no Audio Lab; not for flash/packaging"
  clang --version | head -1
  echo "verify.py $(sha256sum cfw/tools/verify.py | cut -d' ' -f1)"
  echo "stock $(sha256sum PlayPlus_v1.3.0.ppf | cut -d' ' -f1)"
} > "$OUT/provenance.txt"

export CFW_EXT_CODEGEN=irmerge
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

# Fast tbb count via link.map .text ranges (avoid hung full-image sweep).
python3 - <<'PY' "$OUT" >> "$OUT/provenance.txt" || true
import json, sys
from pathlib import Path
from capstone import CS_ARCH_ARM, CS_MODE_MCLASS, CS_MODE_THUMB, Cs
out = Path(sys.argv[1])
pkg_path = out / "PlayPlus_FreePlay_01.patch.json"
if not pkg_path.exists():
    print("tbb_tbh_count n/a")
    raise SystemExit(0)
sys.path.insert(0, str(Path("cfw/tools").resolve()))
from ppf import PPF
import verify as V
pkg = json.loads(pkg_path.read_text())
img = PPF("/agent/repos/freeplay/PlayPlus_v1.3.0.ppf").patched(
    {int(a, 16): bytes.fromhex(h) for a, h in pkg["patches"].items()}
)
for ap in pkg.get("appends", []):
    img = img.appended(
        int(ap["after"], 16),
        {int(a, 16): bytes.fromhex(h) for a, h in ap["blobs"].items()},
    )
_, sections = V.read_map(str(out / "link.map"))
ranges = [(a0, a0 + n) for a0, n, name in sections if name.startswith(".text") and a0 >= 0x60190B00]
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
sites = []
for a0, a1 in ranges:
    blob = img.read(a0, a1 - a0)
    for i in md.disasm(blob, a0):
        if i.mnemonic in ("tbb", "tbh"):
            sites.append(i.address)
print(f"tbb_tbh_count {len(sites)}")
if sites:
    print("tbb_sites " + ",".join(hex(s) for s in sites))
PY
cp -f cfw/targets/playplus-1.3.0/symbols.ld "$OUT/" 2>/dev/null || true
cp -f cfw/targets/playplus-1.3.0/target.json "$OUT/" 2>/dev/null || true

if [ "${P1ASR_KEEP_PPF:-0}" != 1 ]; then
  find "$OUT" -name '*.ppf' -print0 | while IFS= read -r -d '' f; do
    echo "shred $f" >> "$OUT/provenance.txt"
    shred -u "$f" 2>/dev/null || rm -f "$f"
  done
fi
echo "no_ppf=$(find "$OUT" -name '*.ppf' | wc -l)" >> "$OUT/provenance.txt"
# Guardrail: Audio Lab must not appear
if grep -q genesis_audio cfw/src/genesis_ui.c 2>/dev/null; then
  echo "ERROR: Audio Lab leaked into diagnostic image" >&2
  exit 3
fi
exit $rc
