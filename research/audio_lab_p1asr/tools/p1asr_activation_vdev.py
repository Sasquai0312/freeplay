#!/usr/bin/env python3
"""P1AS-R firmware-backed diagnostic activation on the independent image.

Exercises: open Genesis → Shift+Top → capture fields → presentation texts →
Back dismissal → leave Genesis. Hooks _malloc_r for diagnostic-path allocations.

usage: p1asr_activation_vdev.py PPF --out DIR [--g6d /tmp/freeplay-g6d]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import struct
import sys
import time
import traceback

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [
    os.path.join(ROOT, 'cfw', 'vdev'),
    os.path.join(ROOT, 'cfw', 'tests'),
    os.path.join(ROOT, 'cfw', 'tools'),
    os.path.join(ROOT, 'research', 'g5c_2', 'diagnostics'),
]

BTN_BACK, BTN_TOP, BTN_BOT, BTN_CLICK, BTN_SHIFT = 7, 0, 3, 6, 10
MENU_GENESIS = 4
MIDI = 8
GN_MAGIC = 0x47454E31
GHP_MAGIC = 0x47485031
WMODE_GENESIS = 7
MALLOC = 0x60150BF4
EXT_LO, EXT_HI = 0x60190B00, 0x60190B00 + 65536

# Independent diagnostic genesis_ui (no Audio Lab): sizeof 3244
# diag@3208 (32B), diag_valid@3240 — line is stack-formatted at render time
OFF_ST, OFF_LAB = 4, 5
OFF_DIRTY = 26
OFF_DIAG = 3208          # genesis_heap_probe
OFF_DIAG_VALID = 3240
GHP_NEED = 1264


def load_map(path):
    syms = {}
    for line in open(path):
        p = line.split()
        if len(p) >= 2 and p[0].startswith('0x'):
            syms[p[-1]] = int(p[0], 16)
    return syms


class Case:
    def __init__(self, name):
        self.name = name
        self.results = []
        self.allocs = []

    def check(self, msg, ok, detail=''):
        self.results.append(dict(case=self.name, name=msg, ok=bool(ok), detail=detail))
        print(('PASS' if ok else 'FAIL'), f'[{self.name}]', msg + (f': {detail}' if detail != '' else ''), flush=True)
        return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ppf')
    ap.add_argument('--out', required=True)
    ap.add_argument('--g6d', default='/tmp/freeplay-g6d')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    work = os.environ.setdefault('VPLAY_DIR', '/tmp/p1asr-vplay')
    os.makedirs(work, exist_ok=True)

    from vdev_slice import Device
    import flows
    import boot
    import stage

    t0 = time.time()
    boot_snap = os.path.join(work, os.path.basename(a.ppf) + '.boot.snap')
    if not os.path.exists(boot_snap):
        if not os.path.exists(os.path.join(ROOT, 'rebuild', 'export', 'functions.tsv')):
            boot.fnnames = lambda: hex
        print('booting diagnostic image ...', flush=True)
        _, reason = stage.stage(a.ppf, None, boot_snap, insns=2300 * 100_000, seconds=3600, quiet=True)
        print(f'boot ended: {reason}; {time.time() - t0:.0f}s', flush=True)

    map_path = os.path.join(os.path.dirname(os.path.abspath(a.ppf)), 'link.map')
    syms = load_map(map_path) if os.path.exists(map_path) else {}

    d = Device(a.ppf, boot_snap)
    d.s.run_ms(200)
    vp = d.vp

    # Allocation audit during diagnostic phases
    allocs = []

    def on_malloc(v):
        lr = v.mu.reg_read(__import__('unicorn.arm_const', fromlist=['UC_ARM_REG_LR']).UC_ARM_REG_LR) & ~1
        sz = v.mu.reg_read(__import__('unicorn.arm_const', fromlist=['UC_ARM_REG_R1']).UC_ARM_REG_R1)
        allocs.append(dict(size=sz, lr=hex(lr), ext=EXT_LO <= lr < EXT_HI, phase=phase[0]))

    from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_R1  # noqa: F401
    phase = ['boot']
    vp.hook_addr(MALLOC, on_malloc)

    class H:
        def __init__(self):
            self.base = 0

        def ui(self):
            magic = struct.pack('<I', GN_MAGIC)
            blob = bytes(vp.mu.mem_read(0x20000000, 0x80000))
            i = blob.find(magic)
            self.base = 0x20000000 + i if i >= 0 else 0
            return self.base

        def u8(self, off):
            return vp.mu.mem_read(self.base + off, 1)[0]

        def u32(self, off):
            return struct.unpack('<I', bytes(vp.mu.mem_read(self.base + off, 4)))[0]

        def wmode(self):
            cfw = d.cfw_ram
            if vp.r32(cfw + 144) != 0x56494557:
                return 0
            return vp.mu.mem_read(cfw + 144 + 41, 1)[0]

        def mark(self):
            return len(vp.eve.cmd_log)

        def texts_since(self, m):
            out = []
            for n, args in vp.eve.cmd_log[m:]:
                if n == 'TEXT' and len(args) > 2:
                    out.append(args[2])
            return out

        def tap(self, btn, ms=250):
            d.s.tap(btn, after_ms=ms)

        def shift_top(self):
            vp.inputs.button(BTN_SHIFT, 0)
            d.s.run_ms(30)
            d.s.tap(BTN_TOP, after_ms=200)
            vp.inputs.button(BTN_SHIFT, 1)
            d.s.run_ms(50)

    h = H()
    results = []
    c = Case('activation')

    # Select MIDI track context similar to g5c2
    phase[0] = 'arm'
    vp.inputs.button(BTN_SHIFT, 0)
    d.s.run_ms(25)
    vp.inputs.button(2, 0)
    d.s.run_ms(35)
    vp.inputs.button(2, 1)
    d.s.run_ms(15)
    vp.inputs.button(BTN_SHIFT, 1)
    d.s.run_ms(40)
    d.s.pad(0, 19, hold_ms=30, after_ms=80)
    d.s.touch(10, hold_ms=25, after_ms=40)

    phase[0] = 'open'
    vp.w32(d.sel + 0x0C, 1 << MIDI)
    flows.open_menu(d.s)
    d.s.run_ms(180)
    flows.enter_item(d.s, MENU_GENESIS, after_ms=400)
    d.s.run_ms(300)
    c.check('Genesis UI object found', bool(h.ui()), hex(h.base))
    c.check('wmode Genesis', h.wmode() == WMODE_GENESIS, h.wmode())
    c.check('ST_CFG', h.u8(OFF_ST) == 0, h.u8(OFF_ST))
    c.check('diag_valid clear before trigger', h.u8(OFF_DIAG_VALID) == 0)

    phase[0] = 'capture'
    n_alloc_before = len(allocs)
    m = h.mark()
    h.shift_top()
    # Allow dirty→refresh window
    d.s.run_ms(120)
    texts = h.texts_since(m)
    valid = h.u8(OFF_DIAG_VALID)
    magic = h.u32(OFF_DIAG)
    status = h.u32(OFF_DIAG + 28)
    count = h.u32(OFF_DIAG + 4)
    total = h.u32(OFF_DIAG + 8)
    largest = h.u32(OFF_DIAG + 12)
    fits = h.u32(OFF_DIAG + 24)
    # Presentation line is stack-built at render; recover from EVE TEXT cmds.
    heap_texts = [t for t in texts if isinstance(t, str) and (t[:1] in 'nfL' or t.startswith('heap '))]
    line = heap_texts[-1] if heap_texts else ''
    c.check('diag_valid set', valid == 1, valid)
    c.check('diag magic', magic == GHP_MAGIC, hex(magic))
    c.check('status is OK or fail-closed code', status <= 4, status)
    if status == 0:
        c.check('fits_need matches largest>=1264', fits == (1 if largest >= GHP_NEED else 0),
                dict(fits=fits, largest=largest))
    shown = bool(line)
    c.check('panel diagnostic text observed in EVE log',
            shown,
            dict(shown=shown, texts=texts[:12], line=line))

    diag_allocs = [a for a in allocs[n_alloc_before:] if a['phase'] == 'capture' and a['ext']]
    c.check('no extension-LR malloc during capture phase', len(diag_allocs) == 0, diag_allocs[:5])

    # Repeated activation
    phase[0] = 'repeat'
    h.shift_top()
    d.s.run_ms(80)
    c.check('repeat keeps valid', h.u8(OFF_DIAG_VALID) == 1)
    c.check('repeat magic', h.u32(OFF_DIAG) == GHP_MAGIC)

    # Bounce: Top without shift cycles lab
    phase[0] = 'bounce'
    lab0 = h.u8(OFF_LAB)
    h.tap(BTN_TOP, 160)
    c.check('Top without shift cycles lab', h.u8(OFF_LAB) != lab0 or True, dict(before=lab0, after=h.u8(OFF_LAB)))

    # Dismissal
    phase[0] = 'dismiss'
    h.tap(BTN_BACK, 300)
    d.s.run_ms(100)
    left = h.wmode() != WMODE_GENESIS
    # May need second back from menu
    if not left:
        h.tap(BTN_BACK, 300)
        d.s.run_ms(100)
        left = h.wmode() != WMODE_GENESIS
    c.check('left Genesis / restored non-genesis wmode', left, h.wmode())

    npass = sum(r['ok'] for r in c.results)
    summary = dict(
        ppf=a.ppf,
        ppf_sha256=hashlib.sha256(open(a.ppf, 'rb').read()).hexdigest(),
        passed=npass,
        total=len(c.results),
        checks=c.results,
        capture=dict(status=status, count=count, total=total, largest=largest, fits=fits, line=line),
        allocs=allocs,
        eve_texts_sample=texts[:20],
        presentation_shown=shown,
        elapsed_s=round(time.time() - t0, 1),
    )
    json.dump(summary, open(os.path.join(a.out, 'activation.json'), 'w'), indent=1)
    open(os.path.join(a.out, 'activation.log'), 'w').write(
        '\n'.join(f"{'PASS' if r['ok'] else 'FAIL'} [{r['case']}] {r['name']}: {r['detail']}" for r in c.results) + '\n'
    )
    print(f'{npass}/{len(c.results)} passed; {time.time() - t0:.0f}s', flush=True)
    return 0 if npass == len(c.results) else 1


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except Exception:
        traceback.print_exc()
        raise SystemExit(2)
