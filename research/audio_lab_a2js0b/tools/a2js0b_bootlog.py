#!/usr/bin/env python3
"""Re-boot with watches and record every bump alloc and every cursor store."""
import json
import os
import sys

from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_R0, UC_ARM_REG_R1

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'cfw', 'vdev'), os.path.join(ROOT, 'cfw', 'tools')]

ALLOC, RESET = 0x600AB610, 0x600AB63C
CURSOR, REMAIN = 0x20004D14, 0x20004D18
BASE, END = 0x80000000, 0x82000000


def main():
    import boot
    import stage
    if not os.path.exists(os.path.join(ROOT, 'rebuild', 'export', 'functions.tsv')):
        boot.fnnames = lambda: hex
    work = '/tmp/a2js0b-bootlog'
    os.makedirs(work, exist_ok=True)
    os.environ['VPLAY_DIR'] = work
    wav = open('/tmp/a2js0b-run/probe.wav', 'rb').read()
    events = []

    def setup(vp):
        def on_alloc(v):
            events.append(dict(kind='alloc', ms=getattr(v, 'ms', 0),
                                arena=hex(v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF),
                                size=v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF,
                                lr=hex(v.mu.reg_read(UC_ARM_REG_LR) & 0xFFFFFFFF),
                                cursor=hex(v.r32(CURSOR)), remaining=hex(v.r32(REMAIN)),
                                ipsr=v.ipsr))

        def on_reset(v):
            events.append(dict(kind='reset', ms=getattr(v, 'ms', 0),
                                arena=hex(v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF),
                                cursor=hex(v.r32(CURSOR)), ipsr=v.ipsr))

        def on_write(mu, access, addr, size, value, _):
            if addr == CURSOR:
                events.append(dict(kind='cursor', ms=getattr(vp, 'ms', 0), value=hex(value & 0xFFFFFFFF),
                                    pc=hex(vp.pc()), ipsr=vp.ipsr))

        vp.hook_addr(ALLOC, on_alloc)
        vp.hook_addr(RESET, on_reset)
        vp.mu.hook_add(UC_HOOK_MEM_WRITE, on_write, begin=CURSOR, end=CURSOR + 3)

    stage.stage('/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf', None, None, insns=23000 * 100_000,
                seconds=3600, quiet=True, sd_files={'/Samples/probe.wav': wav}, setup=setup)
    # cursor moves that are not a forward step from the previous cursor
    cursors = [e for e in events if e['kind'] == 'cursor']
    odd = []
    prev = None
    for e in cursors:
        v = int(e['value'], 16)
        if prev is not None and v < prev:
            odd.append(dict(prev=hex(prev), **e))
        prev = v
    out = dict(n_alloc=sum(1 for e in events if e['kind'] == 'alloc'),
               n_reset=sum(1 for e in events if e['kind'] == 'reset'),
               n_cursor=len(cursors), rewinds=odd, events=events)
    json.dump(out, open('/tmp/a2js0b-run/bootlog.json', 'w'), indent=1)
    print('alloc', out['n_alloc'], 'reset', out['n_reset'], 'cursor writes', out['n_cursor'], 'rewinds', len(odd))
    allocs = [e for e in events if e['kind'] == 'alloc']
    print('first', allocs[0] if allocs else None)
    print('last', allocs[-1] if allocs else None)
    print('sizes', [e['size'] for e in allocs])


if __name__ == '__main__':
    main()
