#!/bin/bash
cd /agent/repos/freeplay
O=/tmp/a2h-out
python3 research/audio_lab_a2g/tests/a2g_heap_check_unicorn.py --tree /tmp/a2h-wt/F6g --stock PlayPlus_v1.3.0.ppf --out $O/heapcheck > $O/heapcheck.txt 2>&1; echo "heap $?" >> $O/status
python3 research/audio_lab_a2g/tests/ga_session_unicorn.py --a2f /tmp/a2h-wt/F6g --g6d /tmp/freeplay-g6d --fixtures /tmp/a2e-fixtures > $O/session.txt 2>&1; echo "session $?" >> $O/status
research/audio_lab_a2f/tools/s1_equiv.sh $O/s1 3000 > $O/s1.txt 2>&1; echo "s1 $?" >> $O/status
python3 research/audio_lab_a2f/tests/s1_arm_unicorn.py --tree /tmp/freeplay-g6d --out $O/s1arm > $O/s1arm.txt 2>&1; echo "s1arm $?" >> $O/status
echo DONE >> $O/status
