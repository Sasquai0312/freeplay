#!/bin/bash
# A2H §5/§18 chain B: frozen Genesis emulator suites (7-lab, scale/seed, 8-lab adaptation) and R2
cd /agent/repos/freeplay
O=/tmp/a2h-base; S=$O/status_b; : > $S
P=/tmp/a2h-build/F6g/PlayPlus_FreePlay_01.ppf
research/audio_lab_a2f/tools/genesis_emu_regress.sh $P F6g_a2h $O/genesis_emu > $O/genesis_emu_F6g.txt 2>&1; echo "genesis_F6g $?" >> $S
research/audio_lab_a2f/tools/genesis_emu_regress.sh /tmp/a2h-build/F1a/PlayPlus_FreePlay_01.ppf F1a_a2h $O/genesis_emu > $O/genesis_emu_F1a.txt 2>&1; echo "genesis_F1a $?" >> $S
D=/tmp/freeplay-g6d/research/g5c_2/diagnostics
cp $D/g5c2_interact.py $D/g5c2_interact_a2f8.py && (cd $D && patch -s g5c2_interact_a2f8.py < /agent/repos/freeplay/research/audio_lab_a2f/tests/g5c2_interact_8lab.patch)
(cd /tmp/freeplay-g6d && VPLAY_DIR=/tmp/a2f-genesis-emu/F6g_a2h VPLAY_SNAP=/tmp/a2f-genesis-emu/F6g_a2h/boot.snap timeout 7200 python3 -u $D/g5c2_interact_a2f8.py $P) > $O/genesis_emu/F6g_a2h_g5c2_interact_8lab.log 2>&1
echo "EXIT=$?" >> $O/genesis_emu/F6g_a2h_g5c2_interact_8lab.log; echo "8lab done" >> $S
rm -f $D/g5c2_interact_a2f8.py
git -C /tmp/freeplay-g6d status --short > $O/g6d_tree_status_after.txt
mkdir -p $O/r2
VPLAY_DIR=/tmp/a2h-r2 python3 -u research/audio_lab_a2g/tools/a2g_audio_lab_vdev.py $P --fixtures /tmp/a2e-fixtures --out $O/r2 > $O/r2/console.txt 2>&1; echo "r2 $?" >> $S
echo DONE >> $S
