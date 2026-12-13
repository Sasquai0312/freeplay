#!/usr/bin/env python3
"""FLUSH / type-7 / allocation attribution on the P1BR offline image.

Does not modify the image. Does not install UC_HOOK_MEM_WRITE.
Does not replace the historical P1AS-F audit, which stays bound to the
frozen container.

usage: p1br_flush_audit.py PPF --out DIR
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import struct
import sys
import time
from collections import Counter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
G6D = os.environ.get('P1BR_G6D', '/tmp/freeplay-g6d')
sys.path[:0] = [
    os.path.join(G6D, 'cfw', 'vdev'),
    os.path.join(G6D, 'cfw', 'tests'),
    os.path.join(G6D, 'cfw', 'tools'),
    os.path.join(ROOT, 'research', 'g5c_2', 'diagnostics'),
]

BTN_BACK, BTN_TOP, BTN_SHIFT = 7, 0, 10
MENU_GENESIS = 4
MIDI = 8
GN_MAGIC = 0x47454E31
WMODE_GENESIS = 7
OFF_DIRTY = 26
OFF_DIAG, OFF_DIAG_VALID = 3208, 3240
FREE_LIST = 0x20039B54
SBRK_END = 0x2003B198
EXT_LO, EXT_HI = 0x60190B00, 0x601A0000

# Stock entries are unchanged. Genesis symbols are the corrected image.
NAMES = {
    0x600AB134: 'DISP_REFRESH',
    0x600AB350: 'FLUSH',
    0x600B43C8: 'type7_begin',
    0x601517E0: 'sniprintf',
    0x60150BF4: '_malloc_r',
    0x600AD664: 'operator_new',
    0x600AAB64: 'operator_new_thunk',
    0x601546D8: 'delete_a',
    0x601509EC: 'delete_b',
    0x6019D011: 'cfw_genesis_render',
    0x6019B311: 'cfw_genesis_tick',
}


def frames(vp, n=6):
    from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_SP

    lr = vp.mu.reg_read(UC_ARM_REG_LR) & ~1
    sp = vp.mu.reg_read(UC_ARM_REG_SP)
    out = [lr]
    try:
        blob = bytes(vp.mu.mem_read(sp, n * 4))
    except Exception:
        return out
    for i in range(0, len(blob), 4):
        w = struct.unpack_from('<I', blob, i)[0]
        a = w & ~1
        if (w & 1) and 0x60030000 <= a < 0x60200000:
            out.append(a)
    return out[:n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ppf')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    os.environ.setdefault('VPLAY_DIR', '/tmp/p1asr-vplay')
    os.makedirs(os.environ['VPLAY_DIR'], exist_ok=True)

    from vdev_slice import Device
    import flows
    import boot
    import stage
    from vplay import load_snapshot, save_snapshot

    t0 = time.time()
    work = os.environ['VPLAY_DIR']
    boot_snap = os.path.join(work, os.path.basename(a.ppf) + '.boot.snap')
    if not os.path.exists(boot_snap):
        if not os.path.exists(os.path.join(ROOT, 'rebuild', 'export', 'functions.tsv')):
            boot.fnnames = lambda: hex
        print('booting', flush=True)
        stage.stage(a.ppf, None, boot_snap, insns=2300 * 100_000, seconds=3600, quiet=True)

    d = Device(a.ppf, boot_snap)
    vp = d.vp
    counts = Counter()
    events = []

    def hit(name):
        def fn(v):
            counts[name] += 1
            if name in ('_malloc_r', 'operator_new', 'operator_new_thunk', 'delete_a', 'delete_b',
                        'type7_begin', 'sniprintf', 'FLUSH', 'cfw_genesis_render'):
                fr = frames(v)
                events.append(dict(
                    ev=name,
                    lr=hex(fr[0]) if fr else None,
                    ext_lr=bool(fr and EXT_LO <= fr[0] < EXT_HI),
                    stack=[hex(x) for x in fr[:4]],
                ))
        return fn

    for addr, name in NAMES.items():
        vp.hook_addr(addr, hit(name))

    class H:
        base = 0

        def ui(self):
            blob = bytes(vp.mu.mem_read(0x20000000, 0x80000))
            i = blob.find(struct.pack('<I', GN_MAGIC))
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

    h = H()

    def shift_top(after=200, hold=40):
        vp.inputs.button(BTN_SHIFT, 0)
        d.s.run_ms(20)
        vp.inputs.button(BTN_TOP, 0)
        d.s.run_ms(hold)
        vp.inputs.button(BTN_TOP, 1)
        vp.inputs.button(BTN_SHIFT, 1)
        d.s.run_ms(after)

    def open_genesis():
        vp.w32(d.sel + 0x0C, 1 << MIDI)
        flows.open_menu(d.s)
        d.s.run_ms(180)
        flows.enter_item(d.s, MENU_GENESIS, after_ms=400)
        d.s.run_ms(200)
        h.ui()

    print('opening', flush=True)
    open_genesis()
    snap = os.path.join('/tmp', 'p1br-genesis-open.snap')
    save_snapshot(vp, snap)
    print('base', hex(h.base), 'wmode', h.wmode(), flush=True)
    scenarios = {}

    def begin():
        load_snapshot(vp, snap)
        h.ui()
        return dict(counts), len(events), len(vp.eve.cmd_log)

    def finish(name, before, ev0, log0, extra=None):
        dlt = {k: counts[k] - before.get(k, 0) for k in counts}
        ev = events[ev0:]
        texts = [args[2] for n, args in vp.eve.cmd_log[log0:]
                 if n == 'TEXT' and len(args) > 2 and isinstance(args[2], str)]
        diag = [t for t in texts if t.startswith('n') or t.startswith('heap')]
        alloc = [e for e in ev if e['ev'] in ('_malloc_r', 'operator_new', 'operator_new_thunk')]
        rec = dict(
            delta=dlt,
            malloc=dlt.get('_malloc_r', 0),
            new=dlt.get('operator_new', 0) + dlt.get('operator_new_thunk', 0),
            delete=dlt.get('delete_a', 0) + dlt.get('delete_b', 0),
            ext_lr_malloc=sum(1 for e in ev if e['ev'] == '_malloc_r' and e['ext_lr']),
            stock_lr_malloc=sum(1 for e in ev if e['ev'] == '_malloc_r' and not e['ext_lr']),
            type7=dlt.get('type7_begin', 0),
            sniprintf=dlt.get('sniprintf', 0),
            flush=dlt.get('FLUSH', 0),
            refresh=dlt.get('DISP_REFRESH', 0),
            genesis_render=dlt.get('cfw_genesis_render', 0),
            diag_texts=diag[:6],
            diag_valid=h.u8(OFF_DIAG_VALID) if h.base else None,
            free_list=hex(vp.r32(FREE_LIST)),
            sbrk_end=hex(vp.r32(SBRK_END)),
            wmode=h.wmode(),
            alloc_lrs=[e['lr'] for e in alloc[:12]],
        )
        if extra:
            rec.update(extra)
        scenarios[name] = rec
        print(name, {k: rec[k] for k in (
            'malloc', 'ext_lr_malloc', 'flush', 'type7', 'sniprintf',
            'genesis_render', 'refresh', 'diag_texts', 'diag_valid')}, flush=True)

    b, e0, l0 = begin()
    d.s.run_ms(400)
    finish('A_idle', b, e0, l0)

    b, e0, l0 = begin()
    d.s.turn(1, after_ms=250)
    finish('B_ordinary_redraw', b, e0, l0)

    b, e0, l0 = begin()
    free_before = vp.r32(FREE_LIST)
    sbrk_before = vp.r32(SBRK_END)
    shift_top()
    finish('D_capture_present', b, e0, l0, extra=dict(
        free_list_before=hex(free_before), sbrk_before=hex(sbrk_before)))

    b, e0, l0 = begin()
    shift_top(after=80)
    d.s.tap(BTN_BACK, hold_ms=40, after_ms=250)
    if h.wmode() == WMODE_GENESIS:
        d.s.tap(BTN_BACK, hold_ms=40, after_ms=200)
    d.s.run_ms(200)
    finish('E_leave_and_idle', b, e0, l0, extra=dict(left=h.wmode() != WMODE_GENESIS))

    # Second visit must not paint the previous line, then a new capture must.
    def diag_lines(since):
        return [args[2] for n, args in vp.eve.cmd_log[since:]
                if n == 'TEXT' and len(args) > 2 and isinstance(args[2], str)
                and (args[2].startswith('n') or args[2].startswith('heap'))]

    b, e0, l0 = begin()
    shift_top(after=80)
    shift_top(after=80)
    d.s.tap(BTN_BACK, hold_ms=40, after_ms=250)
    if h.wmode() == WMODE_GENESIS:
        d.s.tap(BTN_BACK, hold_ms=40, after_ms=200)
    d.s.run_ms(150)
    mark_re = len(vp.eve.cmd_log)
    open_genesis()
    texts_re = diag_lines(mark_re)
    valid_re = h.u8(OFF_DIAG_VALID) if h.base else None
    d.s.tap(BTN_BACK, hold_ms=40, after_ms=250)
    if h.wmode() == WMODE_GENESIS:
        d.s.tap(BTN_BACK, hold_ms=40, after_ms=200)
    d.s.run_ms(100)
    mark_re2 = len(vp.eve.cmd_log)
    open_genesis()
    texts_re2 = diag_lines(mark_re2)
    finish('R_reopen_twice', b, e0, l0, extra=dict(
        first_reopen_diag_lines=texts_re[:4],
        first_reopen_diag_valid=valid_re,
        second_reopen_diag_lines=texts_re2[:4],
        second_reopen_diag_valid=h.u8(OFF_DIAG_VALID) if h.base else None,
    ))

    b, e0, l0 = begin()
    vp.w32(FREE_LIST, 1)
    shift_top()
    finish('L_invalid_meta', b, e0, l0)

    summary = dict(
        ppf=a.ppf,
        ppf_sha256=hashlib.sha256(open(a.ppf, 'rb').read()).hexdigest(),
        no_mem_write_hook=True,
        genesis_render_hook='0x6019d011',
        genesis_tick_hook='0x6019b311',
        scenarios=scenarios,
        elapsed_s=round(time.time() - t0, 1),
    )
    dest = os.path.join(a.out, 'flush_audit.json')
    json.dump(summary, open(dest, 'w'), indent=1)
    print('wrote', dest, flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
