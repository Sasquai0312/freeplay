#!/usr/bin/env bash
# P1A: build a non-flashable diagnostic ELF (F1a/G6D base + heap probe only).
# Does NOT produce a .ppf. Never flash.
#
# usage: p1a_build_elf.sh WORKDIR OUTDIR
set -euo pipefail
WT=$1 OUT=$2
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
G6D=5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c
A2G=$REPO/research/audio_lab_a2g
P1A=$REPO/research/audio_lab_p1a
STOCK=${STOCK_PPF:-/agent/repos/freeplay/PlayPlus_v1.3.0.ppf}
[ ! -e "$WT" ] && [ ! -e "$OUT" ] || { echo "WORKDIR/OUTDIR must not exist" >&2; exit 2; }

G6D_GIT=${G6D_GIT:-/tmp/freeplay-g6d}; git -C "$G6D_GIT" worktree add -q --detach "$WT" "$G6D"
cp "$STOCK" "$WT/PlayPlus_v1.3.0.ppf"
cd "$WT"
git apply "$A2G/src/patches/c1_build_irmerge.patch"
git apply "$P1A/src/p1a_symbols.patch"
# Probe sources only — no Audio Lab session, no genesis_audio_get.
cp "$P1A/src/genesis_heap_probe.c" "$P1A/src/genesis_heap_probe.h" cfw/src/
# Minimal UI hook patch: owner-triggered toast of probe results (no allocation).
git apply "$P1A/src/p1a_probe_ui.patch"
mkdir -p "$OUT"
{
  echo "config=F1a_p1a_probe codegen=irmerge worktree=$WT g6d=$G6D"
  echo "repo_head=$(git -C "$REPO" rev-parse HEAD)"
  echo "date_utc=$(date -u +%FT%TZ)"
  echo "note=non-flashable; build.py still emits a ppf locally — do not distribute or flash it; keep the .elf/.o for review"
  echo "verify.py sha256 $(sha256sum cfw/tools/verify.py | cut -d' ' -f1)"
} > "$OUT/provenance.txt"
export CFW_EXT_CODEGEN=irmerge
rc=0
CFW_SKIP_LLD=1 python3 cfw/tools/build.py cfw/targets/playplus-1.3.0/target.json --out "$OUT" --no-verify > "$OUT/build.log" 2>&1 || rc=$?
echo "build exit $rc" >> "$OUT/provenance.txt"
# Prefer retaining the extension ELF / object if present; delete any .ppf from OUT for safety.
if ls "$OUT"/*.ppf >/dev/null 2>&1; then
  mkdir -p "$OUT/FORBIDDEN_PPF"
  mv "$OUT"/*.ppf "$OUT/FORBIDDEN_PPF/"
  echo "moved ppf aside to FORBIDDEN_PPF (not for flash)" >> "$OUT/provenance.txt"
fi
python3 "$A2G/tools/artifact_hashes.py" "$WT" "$OUT" > "$OUT/artifacts.json" || true
# Also compile a host-checkable object of the probe alone for offline unit tests.
arm-none-eabi-gcc -c -mcpu=cortex-m7 -mthumb -mfloat-abi=hard -mfpu=fpv5-d16 -Os \
  -Icfw/src -Icfw/include -Igenesis/include \
  -o "$OUT/genesis_heap_probe.o" cfw/src/genesis_heap_probe.c 2>"$OUT/probe_cc.err" || \
  gcc -c -DHOST_PROBE_TEST -I"$P1A/src" -I/tmp -o "$OUT/genesis_heap_probe_host.o" \
    "$P1A/tests/host_probe_compile.c" 2>>"$OUT/probe_cc.err" || true
exit $rc
