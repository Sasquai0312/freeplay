#!/usr/bin/env python3
"""Reopen Genesis after Shift+Top and record whether the diagnostic line returns.

Uses the same menu entry and Back button as the 14/14 activation suite.
Does not write diagnostic fields. Does not modify the image.

usage: p1br_lifecycle_repro.py PPF --out DIR
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import struct
import sys
import time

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
OFF_ST, OFF_LIT = 4, 27
OFF_DIAG, OFF_DIAG_VALID = 3208, 3240
MALLOC = 0x60150BF4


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
    mallocs = [0]

    def on_malloc(_v):
        mallocs[0] += 1

    vp.hook_addr(MALLOC, on_malloc)

    def ui():
        blob = bytes(vp.mu.mem_read(0x20000000, 0x80000))
        i = blob.find(struct.pack('<I', GN_MAGIC))
        return 0x20000000 + i if i >= 0 else 0

    def u8(base, off):
        return vp.mu.mem_read(base + off, 1)[0]

    def u32(base, off):
        return struct.unpack('<I', bytes(vp.mu.mem_read(base + off, 4)))[0]

    def wmode():
        cfw = d.cfw_ram
        if vp.r32(cfw + 144) != 0x56494557:
            return 0
        return vp.mu.mem_read(cfw + 144 + 41, 1)[0]

    def texts_since(m):
        out = []
        for n, args in vp.eve.cmd_log[m:]:
            if n == 'TEXT' and len(args) > 2 and isinstance(args[2], str):
                if args[2].startswith('n') or args[2].startswith('heap'):
                    out.append(args[2])
        return out

    def shift_top():
        vp.inputs.button(BTN_SHIFT, 0)
        d.s.run_ms(30)
        d.s.tap(BTN_TOP, after_ms=220)
        vp.inputs.button(BTN_SHIFT, 1)
        d.s.run_ms(40)

    def open_genesis():
        vp.w32(d.sel + 0x0C, 1 << MIDI)
        flows.open_menu(d.s)
        d.s.run_ms(180)
        flows.enter_item(d.s, MENU_GENESIS, after_ms=400)
        d.s.run_ms(250)

    def leave():
        d.s.tap(BTN_BACK, after_ms=250)
        d.s.run_ms(80)
        if wmode() == WMODE_GENESIS:
            d.s.tap(BTN_BACK, after_ms=250)
            d.s.run_ms(80)

    def snap(tag, mark):
        base = ui()
        rec = dict(
            tag=tag,
            wmode=wmode(),
            base=hex(base) if base else None,
            lit=u8(base, OFF_LIT) if base else None,
            st=u8(base, OFF_ST) if base else None,
            diag_valid=u8(base, OFF_DIAG_VALID) if base else None,
            magic=hex(u32(base, OFF_DIAG)) if base else None,
            count=u32(base, OFF_DIAG + 4) if base else None,
            total=u32(base, OFF_DIAG + 8) if base else None,
            largest=u32(base, OFF_DIAG + 12) if base else None,
            fits=u32(base, OFF_DIAG + 24) if base else None,
            lines=texts_since(mark),
            mallocs=mallocs[0],
        )
        print(tag, {k: rec[k] for k in ('wmode', 'base', 'lit', 'diag_valid', 'lines', 'count', 'largest')}, flush=True)
        return rec

    trace = []
    mark = len(vp.eve.cmd_log)
    open_genesis()
    trace.append(snap('entered', mark))
    base1 = trace[-1]['base']

    mark = len(vp.eve.cmd_log)
    mallocs[0] = 0
    shift_top()
    trace.append(snap('capture', mark))

    mark = len(vp.eve.cmd_log)
    shift_top()
    trace.append(snap('repeat', mark))

    mark = len(vp.eve.cmd_log)
    mallocs[0] = 0
    leave()
    trace.append(snap('after_back', mark))
    mallocs[0] = 0
    d.s.run_ms(200)
    trace.append(snap('after_leave_ticks', mark))

    mark = len(vp.eve.cmd_log)
    mallocs[0] = 0
    open_genesis()
    re = snap('reopened', mark)
    trace.append(re)

    # A new capture must still work after reopen.
    mark = len(vp.eve.cmd_log)
    mallocs[0] = 0
    shift_top()
    trace.append(snap('recapture', mark))

    # Fail-closed presentation still uses the existing render check. Emulator only.
    mark = len(vp.eve.cmd_log)
    mallocs[0] = 0
    vp.w32(0x20039B54, 1)
    shift_top()
    bad = snap('invalid_head', mark)
    trace.append(bad)

    line_back = any(trace[3]['lines'])
    line_reopen = any(re['lines'])
    same_object = re['base'] == base1 and base1 is not None
    stale = bool(re['diag_valid']) and line_reopen and same_object
    out = dict(
        ppf=a.ppf,
        ppf_sha256=hashlib.sha256(open(a.ppf, 'rb').read()).hexdigest(),
        trace=trace,
        same_object_after_reopen=same_object,
        line_visible_on_reopen_without_new_capture=line_reopen,
        diag_valid_on_reopen=re['diag_valid'],
        lit_after_leave=trace[4]['lit'],
        reproduces_hardware_stale_line=stale,
        line_during_back_gesture=line_back,
        elapsed_s=round(time.time() - t0, 1),
    )
    dest = os.path.join(a.out, 'lifecycle_repro.json')
    json.dump(out, open(dest, 'w'), indent=1)
    print('wrote', dest, 'stale', stale, flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
