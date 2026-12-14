#!/usr/bin/env python3
"""Open /Projects/Gamma from a clean project and record whether it actually loads."""
import json
import os
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'cfw', 'vdev'), os.path.join(ROOT, 'cfw', 'tests')]

PPF = '/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf'
WORK = '/tmp/a2js0c-vplay'
OUT = '/tmp/a2js0c-run'
CURSOR, REMAIN = 0x20004D14, 0x20004D18
ENTRY = 0x38


def pool(vp):
    proj = vp.r32(vp.profile['app'] + 0x4430)
    p = vp.r32(proj + 0x418)
    name = bytes(vp.mu.mem_read(proj + 0x2C, 32)).split(b'\0')[0].decode('latin1', 'replace')
    ents = vp.r32(p + 4)
    rows = []
    for i in range(4):
        e = ents + i * ENTRY
        begin, end, frames = vp.r32(e), vp.r32(e + 4), vp.r32(e + 0xC)
        nm = bytes(vp.mu.mem_read(e + 0x14, 24)).split(b'\0')[0].decode('latin1', 'replace')
        n = (end - begin) // 4
        chans = [hex(vp.r32(begin + 4 * k)) for k in range(n)] if 0 < n <= 4 and 0x20000000 <= begin < 0x82000000 else []
        if frames or nm or begin != end:
            rows.append(dict(slot=i, name=nm, frames=frames, chans=chans))
    return dict(project=name, base=hex(vp.r32(p + 0xC)), hw=hex(vp.r32(p + 0x14)), rows=rows)


def main():
    os.environ['VPLAY_DIR'] = WORK
    import flows
    from vdev_slice import Device
    d = Device(PPF, os.path.join(WORK, 'stock.boot.snap'))
    s, vp = d.s, d.vp
    calls = []
    vp.hook_addr(0x600AB610, lambda v: calls.append('alloc'))
    vp.hook_addr(0x600AB63C, lambda v: calls.append('reset'))
    vp.hook_addr(0x600CA5FC, lambda v: calls.append(
        'place:' + hex(v.mu.reg_read(__import__('unicorn').arm_const.UC_ARM_REG_R1) & 0xFFFFFFFF)))
    s.tap(flows.BTN_MENU, after_ms=400)
    flows.enter_item(s, 0, after_ms=300)
    flows.enter_item(s, 1, after_ms=800)
    s.shot(os.path.join(OUT, 'browser_before.png'), scale=2)
    s.turn(-64, after_ms=200)
    s.turn(2, after_ms=250)  # /.., /Beta, /Gamma
    s.shot(os.path.join(OUT, 'browser_gamma.png'), scale=2)
    print('before', pool(vp), d.texts()[-8:], flush=True)
    s.tap(0, hold_ms=40, after_ms=3000)
    mid = dict(pool=pool(vp), texts=d.texts()[-10:], calls=list(calls))
    print('after3s', mid['pool'], mid['texts'], flush=True)
    if mid['pool']['project'] == 'Project' and not mid['pool']['rows']:
        s.run_ms(5000)
    s.shot(os.path.join(OUT, 'browser_after.png'), scale=2)
    report = dict(before_texts=d.texts()[-8:], after=dict(pool=pool(vp), texts=d.texts()[-12:], calls=calls),
                  cursor=hex(vp.r32(CURSOR)), remaining=hex(vp.r32(REMAIN)))
    with open(os.path.join(OUT, 'open.json'), 'w') as f:
        json.dump(report, f, indent=1)
    print('final', report['after']['pool'], report['cursor'], calls)


if __name__ == '__main__':
    t0 = time.time()
    main()
    print('elapsed', round(time.time() - t0, 1))
