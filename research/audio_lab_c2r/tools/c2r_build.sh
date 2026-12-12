#!/usr/bin/env bash
# C2-R research build: C1 (irmerge) or experimental C2 (irint) against A2I integration.
# Any .ppf is shredded before exit. Not for flash. C2 is not adopted into production.
#
# usage: c2r_build.sh CONFIG CODEGEN WORKDIR OUTDIR
#   CONFIG: F6 (A2I Audio Lab) | F0 (G6D baseline)
#   CODEGEN: irmerge | irint
set -euo pipefail
CONFIG=$1 CODEGEN=$2 WT=$3 OUT=$4
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
G6D=5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c
A2G=$REPO/research/audio_lab_a2g
A2F=$REPO/research/audio_lab_a2f
A2I=$REPO/research/audio_lab_a2i
STOCK=${STOCK_PPF:-/agent/repos/freeplay/PlayPlus_v1.3.0.ppf}
[ ! -e "$WT" ] && [ ! -e "$OUT" ] || { echo "WORKDIR/OUTDIR must not exist" >&2; exit 2; }
case $CODEGEN in irmerge|irint) ;; *) echo "CODEGEN irmerge|irint" >&2; exit 2 ;; esac

G6D_GIT=${G6D_GIT:-/tmp/freeplay-g6d}
git -C "$G6D_GIT" worktree add -q --detach "$WT" "$G6D"
cp "$STOCK" "$WT/PlayPlus_v1.3.0.ppf"
cd "$WT"

# C2 research uses the A2F patch that allows irint; C1 uses A2G frozen patch.
if [ "$CODEGEN" = irmerge ]; then
  git apply "$A2G/src/patches/c1_build_irmerge.patch"
else
  git apply "$A2F/src/patches/f1_build_ir_codegen.patch"
fi

# Integration: F6 uses A2I hardened tree; F0 uses G6D as-is.
if [ "$CONFIG" = F6 ]; then
  # Mirror a2i_build integration
  INT=$A2I/src/genesis_integration
  if [ -d "$INT" ]; then
    # Prefer a2g_build-style: copy audio sources + apply UI hardening patch if present
    if [ -f "$A2G/tools/a2g_build.sh" ]; then
      # Use a2i build helper when available
      :
    fi
    cp -f "$INT"/genesis_audio.c "$INT"/genesis_audio.h cfw/src/ 2>/dev/null || true
    # Apply integration via a2i_build patterns
    bash -c '
      set -e
      INT="'"$INT"'"
      if [ -f "$INT/a2i_hardening.patch" ]; then
        # Base Audio lab UI from A2G/A2H path used by a2i
        if [ -f "'"$A2G"'/src/genesis_integration/genesis_ui_audio_lab.patch" ]; then
          git apply "'"$A2G"'/src/genesis_integration/genesis_ui_audio_lab.patch" || true
        fi
        git apply "$INT/a2i_hardening.patch" || git apply --reject "$INT/a2i_hardening.patch" || true
      fi
      if [ -f "$INT/target_audio_lab.patch" ]; then git apply "$INT/target_audio_lab.patch"; fi
      if [ -f "$INT/symbols_audio_lab.patch" ]; then git apply "$INT/symbols_audio_lab.patch"; fi
    '
  fi
fi

mkdir -p "$OUT"
{
  echo "config=$CONFIG codegen=$CODEGEN"
  echo "repo_head=$(git -C "$REPO" rev-parse HEAD)"
  echo "date_utc=$(date -u +%FT%TZ)"
  echo "policy=transient_ppf_shredded; C2 not adopted; research only"
  echo "verify.py $(sha256sum cfw/tools/verify.py | cut -d' ' -f1)"
  echo "clang $(clang --version | head -1)"
} > "$OUT/provenance.txt"

if [ "$CODEGEN" = irmerge ]; then export CFW_EXT_CODEGEN=irmerge
else export CFW_EXT_CODEGEN=irint
fi
rc=0
CFW_SKIP_LLD=1 python3 cfw/tools/build.py cfw/targets/playplus-1.3.0/target.json --out "$OUT" --no-verify \
  > "$OUT/build.log" 2>&1 || rc=$?
echo "build exit $rc" >> "$OUT/provenance.txt"

# Record sizes from report + map before shredding
python3 - <<PY
from pathlib import Path
import re, hashlib
out = Path("$OUT")
md = next(out.glob("PlayPlus_FreePlay_01.md"), None)
prov = out / "provenance.txt"
lines = []
if md:
    t = md.read_text()
    m = re.search(r"0x60190b00\.\.0x([0-9a-f]+)", t)
    if m:
        hi = int(m.group(1), 16)
        lines.append(f"ext_span_bytes {hi - 0x60190b00}")
    lines.append("report_sha256 " + hashlib.sha256(md.read_bytes()).hexdigest())
prov.write_text(prov.read_text() + "\n".join(lines) + "\n")
PY

# Run production verify if ppf present (before shred), capture result
if ls "$OUT"/*.ppf >/dev/null 2>&1; then
  ppf=$(ls "$OUT"/*.ppf | head -1)
  sha256sum "$ppf" >> "$OUT/provenance.txt"
  set +e
  python3 cfw/tools/verify.py "$OUT" >> "$OUT/verify_production.log" 2>&1
  echo "production_verify_exit $?" >> "$OUT/provenance.txt"
  set -e
fi

find "$OUT" -type f -name '*.ppf' -print0 | while IFS= read -r -d '' ppf; do
  echo "shred $ppf" >> "$OUT/provenance.txt"
  shred -u "$ppf" 2>/dev/null || rm -f "$ppf"
done
left=$(find "$OUT" -type f -name '*.ppf' | wc -l)
echo "no_ppf_retained=$left" >> "$OUT/provenance.txt"
[ "$left" -eq 0 ] || { echo "ppf retained" >&2; exit 3; }
exit $rc
EOF
chmod +x /tmp/c2r-repo/research/audio_lab_c2r/tools/c2r_build.sh
# Prefer using existing a2i_build for F6 - read it
head -80 /tmp/c2r-repo/research/audio_lab_a2i/tools/a2i_build.sh
