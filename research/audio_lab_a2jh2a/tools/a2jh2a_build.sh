#!/usr/bin/env bash
# A2J-H2A: H1G3 link plus Play+ rollover ownership preservation (CFW_STARTUP_OWNERSHIP).
# Keep the PPF only with C2A_KEEP_PPF=1. Do not flash it.
# usage: a2jh2a_build.sh WORKDIR OUTDIR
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
# A2J-H2A authorized correction (source of truth: repo cfw/)
cp "$REPO/cfw/src/screen.c" cfw/src/screen.c
# Ensure Play+ target.h enables startup-ownership mode (worktree may lack the define).
if ! grep -q 'CFW_STARTUP_OWNERSHIP' cfw/targets/playplus-1.3.0/target.h; then
  python3 - <<'PY2'
from pathlib import Path
p = Path('cfw/targets/playplus-1.3.0/target.h')
t = p.read_text()
needle = '#define CFW_SCREEN 1\n'
ins = needle + '/* Play+ has cfw_reset_init: ownership init is startup+layout, not millis wrap. */\n#define CFW_STARTUP_OWNERSHIP 1\n'
assert needle in t and 'CFW_STARTUP_OWNERSHIP' not in t
p.write_text(t.replace(needle, ins, 1))
print('injected CFW_STARTUP_OWNERSHIP into worktree target.h')
PY2
else
  echo "CFW_STARTUP_OWNERSHIP already in worktree target.h"
fi
# Append fw_libc_init_array without dropping prototype heap symbols from patches.
python3 - <<'PY'
from pathlib import Path
p = Path('cfw/targets/playplus-1.3.0/symbols.ld')
t = p.read_text()
line = 'fw_libc_init_array     = 0x6015091d; /* Reset_Handler BL 0x600303a0: stock __libc_init_array */\n'
if 'fw_libc_init_array' not in t:
    needle = 'cfw_ram                = 0x20002700;'
    i = t.find(needle)
    assert i >= 0
    j = t.find('\n', i) + 1
    t = t[:j] + line + t[j:]
    p.write_text(t)
    print('appended fw_libc_init_array')
else:
    print('fw_libc_init_array already present')
PY
python3 - <<'PY' "$REPO"
import json, sys
from pathlib import Path
repo = Path(sys.argv[1])
src = json.loads((repo / 'cfw/targets/playplus-1.3.0/target.json').read_text())
dst_path = Path('cfw/targets/playplus-1.3.0/target.json')
dst = json.loads(dst_path.read_text())
# Merge only the authorized startup hook; keep prototype gc_keep / ext sources.
want = None
for hk in src['images'][0]['hooks']:
    if hk.get('symbol') == 'cfw_reset_init':
        want = hk
        break
assert want, 'cfw_reset_init hook missing from repo target.json'
hooks = dst['images'][0]['hooks']
hooks = [h for h in hooks if h.get('symbol') != 'cfw_reset_init' and h.get('addr') != '0x600303a0']
# Insert before first kind:bl gain hook (stable position)
ins = 0
for i, h in enumerate(hooks):
    if h.get('kind') == 'bl' and h.get('symbol') == 'cfw_reader_gain':
        ins = i
        break
hooks.insert(ins, want)
dst['images'][0]['hooks'] = hooks
dst_path.write_text(json.dumps(dst, indent=2) + '\n')
print('injected', want)
PY
mkdir -p "$OUT"
{
  echo "config=A2JH2A_rollover_ownership_preservation codegen=irint"
  echo "repo_head=$(git -C "$REPO" rev-parse HEAD)"
  echo "parent_a2jh1g2=b661e39dc9abe183f6e345483083d1343fbdfe09"
  echo "date_utc=$(date -u +%FT%TZ)"
  echo "policy=transient_ppf_shredded_unless_C2A_KEEP_PPF; A2J-H2A offline correction; not for flash"
  clang --version | head -1
  echo "verify.py $(sha256sum cfw/tools/verify.py | cut -d' ' -f1)"
  echo "stock $(sha256sum PlayPlus_v1.3.0.ppf | cut -d' ' -f1)"
  echo "screen.c $(sha256sum cfw/src/screen.c | cut -d' ' -f1)"
  echo "symbols.ld $(sha256sum cfw/targets/playplus-1.3.0/symbols.ld | cut -d' ' -f1)"
  echo "target.json $(sha256sum cfw/targets/playplus-1.3.0/target.json | cut -d' ' -f1)"
  echo "genesis_audio.c $(sha256sum cfw/src/genesis_audio.c | cut -d' ' -f1)"
} > "$OUT/provenance.txt"
export CFW_EXT_CODEGEN=irint
unset CFW_EXT_CFLAGS || true
export CFW_EXT_CFLAGS='-fno-jump-tables'
rc=0
CFW_SKIP_LLD=1 python3 cfw/tools/build.py cfw/targets/playplus-1.3.0/target.json --out "$OUT" \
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
    # stock diff count from report if present
    m = re.search(r"Bytes outside cave\+hooks \| (\d+)", t)
    if m:
        extra.append(f"unexpected_stock_bytes {m.group(1)}")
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
# Locate cfw_reset_init in link map / report
python3 - <<'PY' "$OUT" >> "$OUT/provenance.txt"
import re, sys
from pathlib import Path
out = Path(sys.argv[1])
md = next(out.glob('PlayPlus_FreePlay_01.md'), None)
if not md:
    raise SystemExit(0)
t = md.read_text()
for pat in (r'cfw_reset_init[^\n]*', r'0x600303a0[^\n]*'):
    ms = re.findall(pat, t)
    for m in ms[:5]:
        print('report:', m)
PY
if [ "${C2A_KEEP_PPF:-0}" != 1 ]; then
  find "$OUT" -type f -name '*.ppf' -print0 | while IFS= read -r -d '' f; do
    echo "shred $f" >> "$OUT/provenance.txt"
    shred -u "$f" 2>/dev/null || rm -f "$f"
  done
fi
echo "no_ppf=$(find "$OUT" -name '*.ppf' | wc -l | tr -d ' ')" >> "$OUT/provenance.txt"
exit $rc
