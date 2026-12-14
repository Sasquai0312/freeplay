#!/usr/bin/env python3
"""Stop at the first cfw_ram_check after a synthetic warm-reset seed.

Distinguishes detection (layout zeroed) from the early miss (alive stamped only).
"""
import json
import os
import struct
import sys

from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn import arm_const as A

sys.path[:0] = [os.path.join(os.path.dirname(__file__), '..', '..', '..', 'cfw', 'vdev')]
import boot  # noqa: E402

PPF = '/tmp/a2jh1g-out/PlayPlus_FreePlay_01.ppf'
CFW, MILLIS, PAGES = 0x20002700, 0x200064c8, 0x200027FC
HEAP_HEAD = 0x20039B54
LAYOUT = 0xCF080100
CHECK_ZERO = 0x6018F932  # from HG2 first layout write
CHECK_STAMP = 0x6018F93E  # from HG3 first alive write


def run(alive, pages_seed, plant_at=None):
    boot.fnnames = lambda: (lambda pc: hex(pc))
    os.environ['VPLAY_DIR'] = '/tmp/a2jh1g-vplay'
    vp = boot.make(PPF, fresh=False)
    blob = bytearray(256)
    struct.pack_into('<II', blob, 0, LAYOUT, alive)
    struct.pack_into('<I', blob, 0xFC, pages_seed)
    vp.mu.mem_write(CFW, bytes(blob))
    vp.mu.mem_write(MILLIS, (alive + 0x1234).to_bytes(4, 'little'))
    if plant_at:
        # Plant a fake pages object and session so a retained pointer looks live.
        pages_obj = bytearray(0xC0)
        struct.pack_into('<I', pages_obj, 0xB8, plant_at['ui'])
        vp.mu.mem_write(pages_seed, bytes(pages_obj))
        ui = bytearray(3216)
        struct.pack_into('<I', ui, 0, 0x47454E31)
        ui[28] = plant_at.get('recovery', 0)
        ui[141] = plant_at.get('valid', 0)
        struct.pack_into('<I', ui, 3208, plant_at['audio'])
        struct.pack_into('<I', ui, 3212, plant_at.get('hash', 0))
        vp.mu.mem_write(plant_at['ui'], bytes(ui))
        audio = bytearray(84)
        struct.pack_into('<I', audio, 0, 0x47414131)
        audio[15] = plant_at.get('phase', 2)
        vp.mu.mem_write(plant_at['audio'], bytes(audio))
    first = {}
    hit = {}

    def on_write(mu, acc, addr, size, val, _):
        if CFW <= addr <= CFW + 7:
            key = 'layout' if addr < CFW + 4 else 'alive_ms'
        elif PAGES <= addr <= PAGES + 3:
            key = 'pages'
        elif MILLIS <= addr <= MILLIS + 3:
            key = 'fw_millis'
        else:
            return
        first.setdefault(key, {'pc': hex(mu.reg_read(A.UC_ARM_REG_PC)), 'val': hex(val & 0xFFFFFFFF), 'ms': vp.ms})

    def on_code(mu, addr, size, _):
        if addr in (CHECK_ZERO, CHECK_STAMP) and 'check' not in hit:
            hit['check'] = hex(addr)
            # After this instruction finishes, sample on next hook by flagging stop soon.
            hit['arm'] = True

    vp.mu.hook_add(UC_HOOK_MEM_WRITE, on_write, begin=CFW, end=CFW + 7)
    vp.mu.hook_add(UC_HOOK_MEM_WRITE, on_write, begin=PAGES, end=PAGES + 3)
    vp.mu.hook_add(UC_HOOK_MEM_WRITE, on_write, begin=MILLIS, end=MILLIS + 3)
    vp.mu.hook_add(UC_HOOK_CODE, on_code, begin=CHECK_ZERO, end=CHECK_STAMP + 2)

    def chunk(v):
        if hit.get('arm') and v.ms >= 1950:
            # Give the check a few instructions, then stop before ordinary pages alloc settles.
            if 'layout' in first or 'alive_ms' in first:
                v.stopped = 'after_check'

    vp.run(10 ** 11, on_chunk=chunk)
    pages = vp.r32(PAGES)
    out = {
        'alive_seed': alive,
        'pages_seed': hex(pages_seed),
        'stopped': vp.stopped,
        'ms': vp.ms,
        'first': first,
        'layout': hex(vp.r32(CFW)),
        'alive': vp.r32(CFW + 4),
        'pages': hex(pages),
        'heap_head': hex(vp.r32(HEAP_HEAD)),
        'pages_eq_seed': pages == pages_seed,
        'detected': 'layout' in first and first['layout']['pc'] == hex(CHECK_ZERO),
        'early_miss': 'layout' not in first and 'alive_ms' in first,
    }
    if plant_at and pages == pages_seed:
        out['ui_magic'] = hex(vp.r32(plant_at['ui']))
        out['audio_magic'] = hex(vp.r32(plant_at['audio']))
        out['ui_valid'] = vp.mu.mem_read(plant_at['ui'] + 141, 1)[0]
        out['ui_recovery'] = vp.mu.mem_read(plant_at['ui'] + 28, 1)[0]
        out['audio_phase'] = vp.mu.mem_read(plant_at['audio'] + 15, 1)[0]
        out['dest_hash'] = vp.r32(plant_at['ui'] + 3212)
    return out


def main():
    plant = {'ui': 0x2004D670, 'audio': 0x20046648, 'valid': 1, 'recovery': 1, 'phase': 2, 'hash': 882377695}
    long = run(0xF0000000, 0x200489F0, plant)
    short = run(0x100, 0x200489F0, plant)
    path = os.path.join(os.path.dirname(__file__), '..', 'evidence', 'early_window.json')
    with open(path, 'w') as f:
        json.dump({'long': long, 'short': short}, f, indent=2)
    print(json.dumps({'long': long, 'short': short}, indent=2))


if __name__ == '__main__':
    main()
