#!/bin/bash
cd /agent/repos/freeplay
T=research/audio_lab_a2g/tools/a2g_build.sh
$T F6 irmerge /tmp/a2h-wt/deep/path/F6h /tmp/a2h-build/F6h > /tmp/a2h-build/F6h.out 2>&1; echo "F6h $?" >> /tmp/a2h-build/status
$T F0 irmerge /tmp/a2h-wt/F1a /tmp/a2h-build/F1a > /tmp/a2h-build/F1a.out 2>&1; echo "F1a $?" >> /tmp/a2h-build/status
for c in F6g F6h F1a; do python3 /tmp/a2h-wt/F6g/cfw/tools/verify.py /tmp/a2h-wt/F6g/cfw/targets/playplus-1.3.0/target.json /tmp/a2h-build/$c/PlayPlus_FreePlay_01.ppf > /tmp/a2h-build/verify_$c.txt 2>&1; echo "verify $c $?" >> /tmp/a2h-build/status; done
echo DONE >> /tmp/a2h-build/status
