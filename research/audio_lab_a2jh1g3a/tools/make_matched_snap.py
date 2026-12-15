#!/usr/bin/env python3
"""Build a disposable boot snap matched to a specific PPF + GAR fixture."""
import argparse, os, shutil, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'cfw', 'vdev'),
                os.path.join(ROOT, 'research', 'audio_lab_a2jh1b', 'tools')]
import boot, stage, a2jh1b_ui as ui

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--work', required=True)
    ap.add_argument('--ppf', required=True)
    ap.add_argument('--map')
    ap.add_argument('--sd-src', default='/tmp/a2jh1f-vplay/sd.img')
    ap.add_argument('--gar', default='s64.gar', help='s16.gar|s64.gar|none')
    ap.add_argument('--seconds', type=int, default=50)
    a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True)
    os.environ['VPLAY_DIR'] = a.work
    ui.WORK = a.work
    shutil.copy(a.sd_src, os.path.join(a.work, 'sd.img'))
    shutil.copy(a.ppf, os.path.join(a.work, 'PlayPlus_FreePlay_01.ppf'))
    if a.map:
        shutil.copy(a.map, os.path.join(a.work, 'link.map'))
    boot.fnnames = lambda: (lambda pc: hex(pc))
    if a.gar == 'none':
        ui.wipe_gar()
    else:
        ui.prepare_card(ui.gar(a.gar))
    dst = os.path.join(a.work, 'proto.boot.snap')
    vp, reason = stage.stage(os.path.join(a.work, 'PlayPlus_FreePlay_01.ppf'), None, dst,
                             seconds=a.seconds, quiet=True, keep_sd=True)
    print(reason, 'ms', vp.ms, 'saved', dst)

if __name__ == '__main__':
    main()
