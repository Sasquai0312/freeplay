#!/bin/bash
# A2H §5/§18 chain A: verifier, image hashes, frozen host suites, Genesis host, A2E reproduction
cd /agent/repos/freeplay
O=/tmp/a2h-base; S=$O/status_a; : > $S
for c in F6g F6h F1a; do
  python3 /tmp/a2h-wt/F6g/cfw/tools/verify.py /tmp/a2h-wt/F6g/cfw/targets/playplus-1.3.0/target.json /tmp/a2h-build/$c/PlayPlus_FreePlay_01.ppf > $O/verify_$c.txt 2>&1; echo "verify $c $?" >> $S
done
sha256sum /tmp/a2h-build/F6g/PlayPlus_FreePlay_01.ppf /tmp/a2h-build/F6h/PlayPlus_FreePlay_01.ppf /tmp/a2h-build/F1a/PlayPlus_FreePlay_01.ppf > $O/image_sha256.txt
( set -x
  make -C research/audio_lab_a1 test 2>&1 | tail -8
  make -C research/audio_lab_a2c frozen 2>&1 | tail -12
  make -C research/audio_lab_a2d frozen test-e2e 2>&1 | tail -12
) > $O/frozen_regressions.log 2>&1; echo "frozen $?" >> $S
make -C /tmp/freeplay-g6d/genesis test > $O/genesis_host_g6d.log 2>&1; echo "genesis_host $?" >> $S
make -C research/audio_lab_a2e BUILD=/tmp/a2h-a2e fixtures host-ref harness > $O/a2e_prep.log 2>&1; echo "a2e_prep $?" >> $S
test -f /tmp/a2h-a2e/g6d/PlayPlus_FreePlay_01.ppf || make -C research/audio_lab_a2e BUILD=/tmp/a2h-a2e g6d-image >> $O/a2e_prep.log 2>&1
echo "a2e_g6d $?" >> $S
mkdir -p $O/a2e_repro
(cd research/audio_lab_a2e && VPLAY_DIR=/tmp/a2h-a2e/vplay python3 tools/a2e_vdev_experiment.py /tmp/a2h-a2e/g6d/PlayPlus_FreePlay_01.ppf \
   --harness /tmp/a2h-a2e/harness --fixtures /tmp/a2h-a2e/fixtures --host-ref /tmp/a2h-a2e/a2e_host_ref --out $O/a2e_repro) > $O/a2e_repro/run.log 2>&1
echo "a2e_repro $?" >> $S
git -C /agent/repos/freeplay status --short research/audio_lab_a2e research/audio_lab_a1 research/audio_lab_a2c research/audio_lab_a2d > $O/frozen_tree_status.txt
echo DONE >> $S
