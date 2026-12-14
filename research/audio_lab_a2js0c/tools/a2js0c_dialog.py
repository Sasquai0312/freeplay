#!/usr/bin/env python3
"""Move the save-dialog selection, confirm it, and open disposable /Projects/Gamma."""
import json
import os
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'cfw', 'vdev'), os.path.join(ROOT, 'cfw', 'tests')]
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3

PPF = '/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf'
WORK = '/tmp/a2js0c-vplay'
OUT = '/tmp/a2js0c-run'
CURSOR, REMAIN = 0x20004D14, 0x20004D18
ALLOC, RESET = 0x600AB610, 0x600AB63C
DIALOG = 0x601059C4
BIG = 0x804D900C
ENTRY = 0x38


def meta(vp):
    cur, rem = vp.r32(CURSOR), vp.r32(REMAIN)
    return dict(cursor=hex(cur), remaining=hex(rem), sum=hex((cur + rem) & 0xFFFFFFFF))


def pool(vp):
    proj = vp.r32(vp.profile['app'] + 0x4430)
    p = vp.r32(proj + 0x418)
    name = bytes(vp.mu.mem_read(proj + 0x2C, 32)).split(b'\0')[0].decode('latin1', 'replace')
    ents = vp.r32(p + 4)
    rows = []
    for i in range(6):
        e = ents + i * ENTRY
        begin, end, frames = vp.r32(e), vp.r32(e + 4), vp.r32(e + 0xC)
        nm = bytes(vp.mu.mem_read(e + 0x14, 24)).split(b'\0')[0].decode('latin1', 'replace')
        n = (end - begin) // 4
        chans = [hex(vp.r32(begin + 4 * k)) for k in range(n)] if 0 < n <= 4 and 0x20000000 <= begin < 0x82000000 else []
        if frames or nm or begin != end:
            rows.append(dict(slot=i, name=nm, frames=frames, chans=chans))
    return dict(project=name, base=hex(vp.r32(p + 0xC)), cursor=hex(vp.r32(p + 0x14)), rows=rows)


def main():
    os.environ['VPLAY_DIR'] = WORK
    import flows
    from vdev_slice import Device
    d = Device(PPF, os.path.join(WORK, 'stock.boot.snap'))
    s, vp = d.s, d.vp
    vp.eve.max_log = 2_000_000
    calls = []
    vp.hook_addr(ALLOC, lambda v: calls.append('alloc'))
    vp.hook_addr(RESET, lambda v: calls.append('reset'))
    state = {}
    trace = []

    def on_dialog(v):
        r0 = v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF
        if not (0x20000000 <= r0 < 0x20080000):
            return
        child = v.r32(r0 + 4)
        state['child'] = child
        state['mode'] = bytes(v.mu.mem_read(r0 + 8, 1))[0]
        if 0x20000000 <= child < 0x20080000:
            state['sel'] = bytes(v.mu.mem_read(child + 0xB8, 1))[0]
        if len(trace) < 30:
            trace.append(dict(ms=v.ms,
                              r1=v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF,
                              r2=v.mu.reg_read(UC_ARM_REG_R2) & 0xFFFFFFFF,
                              r3=v.mu.reg_read(UC_ARM_REG_R3) & 0xFFFFFFFF,
                              sel=state.get('sel'), mode=state.get('mode')))

    vp.hook_addr(DIALOG, on_dialog)

    def on_build(v):
        r0 = v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF
        if not (0x20000000 <= r0 < 0x20080000):
            return
        child = v.r32(r0 + 4)
        state['child'] = child
        state['mode'] = bytes(v.mu.mem_read(r0 + 8, 1))[0]

    vp.hook_addr(0x60105A70, on_build)
    # Canary in the unassigned boot sample buffer, before any sample owns it.
    vp.mu.mem_write(BIG, b'\xA5' * 16)
    flows.close_menu(s)
    s.tap(flows.BTN_MENU, after_ms=400)
    flows.enter_item(s, 0, after_ms=400)
    flows.enter_item(s, 1, after_ms=900)
    steps = []

    def snap(label):
        child = state.get('child')
        if child and 0x20000000 <= child < 0x20080000:
            state['sel'] = bytes(vp.mu.mem_read(child + 0xB8, 1))[0]
        tail = d.texts()[-8:]
        row = dict(label=label, sel=state.get('sel'), mode=state.get('mode'),
                   question='the current project?' in d.texts()[-20:], tail=tail, trace=list(trace))
        steps.append(row)
        print(label, 'sel', state.get('sel'), 'q', row['question'], tail, flush=True)
        trace.clear()
        return row

    snap('opened')
    # The selection stores are at 0x600f02da (write 0) and 0x600f031a (write 1).
    # Try one encoder step in each direction and record the byte.
    for label, fn in (
        ('turn+', lambda: s.turn(1, after_ms=300)),
        ('turn-', lambda: s.turn(-1, after_ms=300)),
    ):
        fn()
        snap(label)
    # Leave the selection on 0 if either turn produced it, then confirm with the top key.
    if state.get('sel') != 0:
        s.turn(1, after_ms=200)
        snap('turn+ again')
    s.tap(0, hold_ms=40, after_ms=800)
    snap('confirm')
    loaded = dict()
    if 'the current project?' not in d.texts()[-12:]:
        s.turn(-8, after_ms=80)
        s.turn(2, after_ms=200)
        s.tap(flows.BTN_ENTER, after_ms=5000)
        if pool(vp)['project'] == 'Project':
            s.run_ms(6000)
        loaded = dict(tail=d.texts()[-12:], pool=pool(vp))
        print('loaded', loaded['pool'], flush=True)
    canary = bytes(vp.mu.mem_read(BIG, 16)).hex()
    report = dict(steps=steps, loaded=loaded, pool=pool(vp), meta=meta(vp),
                  canary=canary, calls=calls)
    with open(os.path.join(OUT, 'dialog.json'), 'w') as f:
        json.dump(report, f, indent=1)


if __name__ == '__main__':
    t0 = time.time()
    main()
    print('elapsed', round(time.time() - t0, 1))
