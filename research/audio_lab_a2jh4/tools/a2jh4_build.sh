#!/usr/bin/env bash
# A2J-H4: H2A baseline plus Genesis-local ST_ERR encoder consumption.
# Keep the PPF only with C2A_KEEP_PPF=1. Do not flash it.
# usage: a2jh4_build.sh WORKDIR OUTDIR
set -euo pipefail
WT=$1 OUT=$2
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
# Delegate scaffolding to H2A, then re-open the worktree files is awkward because
# a2jh2a_build.sh refuses existing paths. Instead: build H2A first into OUT, then
# patch genesis_ui in a sibling WT and rebuild — documented in CORRECTION_DIFF.md.
#
# Preferred one-shot used in this phase:
#   1) Start from an H2A-patched worktree (audio lab + H1 candidate + H2A screen.c).
#   2) Apply research/audio_lab_a2jh4/tools/a2jh4_err_encoder_swallow.patch
#      (or the equivalent ST_ERR return-1 insertion after the ST_CFG encoder block).
#   3) CFW_EXT_CODEGEN=irint CFW_SKIP_LLD=1 python3 cfw/tools/build.py ...
#
# This helper implements that path when WT is a prepared H2A worktree copy and OUT is empty.

[ -d "$WT/cfw/src" ] || { echo "WORKDIR must be a prepared H2A CFW worktree" >&2; exit 2; }
[ ! -e "$OUT" ] || { echo "OUTDIR must not exist" >&2; exit 2; }
mkdir -p "$OUT"
cd "$WT"
if ! grep -q 'kind == 4 && g->st == ST_ERR' cfw/src/genesis_ui.c; then
  python3 - <<'PY'
from pathlib import Path
p = Path('cfw/src/genesis_ui.c')
t = p.read_text()
idx = t.find('if (kind == 4 && g->st == ST_CFG)')
assert idx > 0
j = t.find('if (kind == 2 || kind == 3)\n        return 1; /* swallow knobs */', idx)
assert j > 0
ins = ('    if (kind == 4 && g->st == ST_ERR)\n'
       '        return 1; /* consume; do not forward to stock while Genesis owns ERR */\n')
p.write_text(t[:j] + ins + t[j:])
print('inserted ST_ERR encoder consume')
PY
else
  echo "ST_ERR encoder consume already present"
fi
{
  echo "config=A2JH4_error_input_isolation codegen=irint"
  echo "repo_head=$(git -C "$REPO" rev-parse HEAD)"
  echo "date_utc=$(date -u +%FT%TZ)"
  echo "policy=transient_ppf_shredded_unless_C2A_KEEP_PPF; A2J-H4 offline correction; not for flash"
  echo "genesis_ui.c $(sha256sum cfw/src/genesis_ui.c | cut -d' ' -f1)"
} > "$OUT/provenance.txt"
export CFW_EXT_CODEGEN=irint
export CFW_EXT_CFLAGS='-fno-jump-tables'
export CFW_SKIP_LLD=1
rc=0
python3 cfw/tools/build.py cfw/targets/playplus-1.3.0/target.json --out "$OUT" > "$OUT/build.log" 2>&1 || rc=$?
echo "build exit $rc" >> "$OUT/provenance.txt"
if [ "$rc" != 0 ]; then
  tail -40 "$OUT/build.log" >&2
  exit "$rc"
fi
python3 cfw/tools/verify.py cfw/targets/playplus-1.3.0/target.json "$OUT/PlayPlus_FreePlay_01.ppf" \
  > "$OUT/verify.log" 2>&1 || true
sha256sum "$OUT/PlayPlus_FreePlay_01.ppf" | tee -a "$OUT/provenance.txt"
if [ "${C2A_KEEP_PPF:-0}" != 1 ]; then
  rm -f "$OUT/PlayPlus_FreePlay_01.ppf"
  echo "ppf shredded" >> "$OUT/provenance.txt"
fi
