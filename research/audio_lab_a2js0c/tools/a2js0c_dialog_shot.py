#!/usr/bin/env python3
"""Import one sample, open the save prompt, and snapshot that screen."""
import hashlib
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'cfw', 'vdev'), os.path.join(ROOT, 'cfw', 'tests')]

PPF = '/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf'
WORK = '/tmp/a2js0c-vplay'
OUT = '/tmp/a2js0c-run'
BIG = 0x804D900C


def main():
    os.environ['VPLAY_DIR'] = WORK
    import flows
    from vdev_slice import Device
    d = Device(PPF, os.path.join(WORK, 'stock.boot.snap'))
    s, vp = d.s, d.vp
    flows.open_menu(s)
    flows.enter_item(s, flows.MENU_SAMPLES)
    flows.enter_item(s, flows.SAMPLES_LOAD_FILES, after_ms=700)
    s.turn(2, after_ms=200)  # alphabetical index 1 is bb_long
    s.tap(flows.BTN_SOFT3, after_ms=700)
    s.tap(flows.BTN_ENTER, after_ms=700)
    s.tap(flows.BTN_SOFT3, after_ms=400)
    s.tap(flows.BTN_ENTER, after_ms=2200)
    flows.close_menu(s)
    proj = vp.r32(vp.profile['app'] + 0x4430)
    pool = vp.r32(proj + 0x418)
    ents = vp.r32(pool + 4)
    frames = vp.r32(ents + 0xC)
    begin = vp.r32(vp.r32(ents))
    name = bytes(vp.mu.mem_read(ents + 0x14, 16)).split(b'\0')[0].decode()
    digest = hashlib.sha256(bytes(vp.mu.mem_read(begin, frames * 2))).hexdigest()
    s.tap(flows.BTN_MENU, after_ms=400)
    flows.enter_item(s, 0, after_ms=300)
    flows.enter_item(s, 1, after_ms=900)
    s.shot(os.path.join(OUT, 'save_prompt.png'), scale=2)
    s.save(os.path.join(WORK, 'dialog.snap'))
    rec = dict(name=name, frames=frames, ptr=hex(begin), sha256=digest,
               hw=hex(vp.r32(pool + 0x14)), texts=d.texts()[-12:])
    with open(os.path.join(OUT, 'dialog_shot.json'), 'w') as f:
        json.dump(rec, f, indent=1)
    print(rec)


if __name__ == '__main__':
    main()
