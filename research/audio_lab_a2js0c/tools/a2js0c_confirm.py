#!/usr/bin/env python3
"""From the save-prompt snapshot: press No (left-bottom key) and open /Projects/Gamma."""
import collections
import hashlib
import json
import os
import sys

from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_R1

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'cfw', 'vdev'), os.path.join(ROOT, 'cfw', 'tests')]

PPF = '/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf'
WORK = '/tmp/a2js0c-vplay'
OUT = '/tmp/a2js0c-run'
BIG = 0x804D900C
CURSOR, REMAIN = 0x20004D14, 0x20004D18
ENTRY = 0x38


def pool(vp):
    proj = vp.r32(vp.profile['app'] + 0x4430)
    p = vp.r32(proj + 0x418)
    name = bytes(vp.mu.mem_read(proj + 0x2C, 32)).split(b'\0')[0].decode('latin1', 'replace')
    ents = vp.r32(p + 4)
    rows = []
    for i in range(6):
        e = ents + i * ENTRY
        begin, end, frames = vp.r32(e), vp.r32(e + 4), vp.r32(e + 0xC)
        nm = bytes(vp.mu.mem_read(e + 0x14, 16)).split(b'\0')[0].decode('latin1', 'replace')
        n = (end - begin) // 4
        chans = [hex(vp.r32(begin + 4 * k)) for k in range(n)] if 0 < n <= 4 and 0x20000000 <= begin < 0x82000000 else []
        if frames or nm or begin != end:
            rows.append(dict(slot=i, name=nm, frames=frames, chans=chans, entry=hex(e)))
    return dict(project=name, base=hex(vp.r32(p + 0xC)), hw=hex(vp.r32(p + 0x14)), rows=rows)


def named_hash(vp, row):
    if not row['chans'] or not row['frames']:
        return None
    ptr = int(row['chans'][0], 16)
    n = row['frames'] * 2
    if not (BIG <= ptr < BIG + 0x1B25E74):
        return dict(refused=True)
    return dict(ptr=hex(ptr), nbytes=n, sha256=hashlib.sha256(bytes(vp.mu.mem_read(ptr, n))).hexdigest())


def main():
    os.environ['VPLAY_DIR'] = WORK
    import flows
    from vdev_slice import Device
    d = Device(PPF, os.path.join(WORK, 'dialog.snap'))
    s, vp = d.s, d.vp
    writes = collections.Counter()
    calls = []
    orig = vp.mu.mem_write

    def host_write(addr, data):
        data = bytes(data)
        if addr < BIG + 0x4000 and addr + len(data) > BIG:
            writes[('host', addr, len(data))] += 1
        return orig(addr, data)

    vp.mu.mem_write = host_write

    def on_cpu(_mu, _a, addr, size, _v, _u):
        writes[('cpu', vp.pc(), size)] += 1
        writes[('span', addr)] += 1

    vp.mu.hook_add(UC_HOOK_MEM_WRITE, on_cpu, begin=BIG, end=BIG + 0x4000)
    vp.hook_addr(0x600AB610, lambda v: calls.append('alloc'))
    vp.hook_addr(0x600AB63C, lambda v: calls.append('reset'))
    vp.hook_addr(0x600CA5FC, lambda v: calls.append('place:' + hex(v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF)))
    before = pool(vp)
    before_hash = [named_hash(vp, r) for r in before['rows']]
    print('before', before, before_hash, flush=True)
    s.tap(3, hold_ms=50, after_ms=700)  # left-bottom key, labeled No
    vp.eve.cmd_log.clear()
    s.run_ms(250)
    s.shot(os.path.join(OUT, 'after_no.png'), scale=2)
    fresh = d.texts()
    print('after no', fresh[-12:], flush=True)
    opened = 'the current project?' not in fresh
    if opened:
        s.turn(-64, after_ms=200)
        s.turn(2, after_ms=250)
        s.shot(os.path.join(OUT, 'gamma_highlighted.png'), scale=2)
        vp.eve.cmd_log.clear()
        s.tap(flows.BTN_SOFT3, hold_ms=40, after_ms=4000)
        if pool(vp)['project'] == 'Project':
            s.run_ms(6000)
        s.shot(os.path.join(OUT, 'after_open.png'), scale=2)
    after = pool(vp)
    after_hash = [named_hash(vp, r) for r in after['rows']]
    cpu_n = sum(n * key[2] for key, n in writes.items() if key[0] == 'cpu')
    host_n = sum(n * key[2] for key, n in writes.items() if key[0] == 'host')
    report = dict(before=before, before_hash=before_hash, opened_prompt=opened,
                  after=after, after_hash=after_hash, calls=calls,
                  cpu_bytes=cpu_n, host_bytes=host_n,
                  cursor=hex(vp.r32(CURSOR)), remaining=hex(vp.r32(REMAIN)),
                  texts=d.texts()[-12:])
    with open(os.path.join(OUT, 'confirm.json'), 'w') as f:
        json.dump(report, f, indent=1)
    print('after', after, after_hash, 'calls', calls, 'cpu', cpu_n, 'host', host_n)


if __name__ == '__main__':
    main()
