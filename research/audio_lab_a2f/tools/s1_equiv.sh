#!/bin/sh
# S1 host equivalence: build the differential driver against the frozen engine and the S1 variant
# (x86-64, -O2 and -O0), run identical case lists and require byte-identical output.
set -eu
ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
OUT=${1:-/tmp/a2f-s1}
N=${2:-3000}
mkdir -p "$OUT"
INC="-I$ROOT/research/audio_lab_a2c/include"
for opt in O2 O0; do
  clang -std=c11 -Wall -Wextra -Werror -$opt $INC -o "$OUT/frozen_$opt" "$ROOT/research/audio_lab_a2f/tests/s1_equiv_host.c" \
    "$ROOT/research/audio_lab_a2c/src/al_rhythm_min.c" -lm
  clang -std=c11 -Wall -Wextra -Werror -$opt $INC -o "$OUT/s1_$opt" "$ROOT/research/audio_lab_a2f/tests/s1_equiv_host.c" \
    "$ROOT/research/audio_lab_a2f/src/al_rhythm_s1.c" -lm
  "$OUT/frozen_$opt" "$N" > "$OUT/frozen_$opt.txt"
  "$OUT/s1_$opt" "$N" > "$OUT/s1_$opt.txt"
  if cmp -s "$OUT/frozen_$opt.txt" "$OUT/s1_$opt.txt"; then r=IDENTICAL; else r=DIFFERENT; fi
  echo "$opt: $(grep -c '^B ' "$OUT/s1_$opt.txt") engine cases, $(tail -n 1 "$OUT/s1_$opt.txt"); frozen vs S1 output $r" \
    "(sha256 $(sha256sum < "$OUT/s1_$opt.txt" | cut -c1-16))"
  grep '^A ' "$OUT/s1_$opt.txt"
done
