#!/usr/bin/env python3
"""Post-correction isolation checks on the H4 PPF."""
from __future__ import annotations
import json, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/'research'/'audio_lab_a2jh1f'/'tools'),
                str(ROOT/'research'/'audio_lab_a2jh1b'/'tools'),
                str(ROOT/'cfw'/'vdev'), str(ROOT/'cfw'/'tests'),
                str(ROOT/'research'/'g5c_2'/'diagnostics')]
import a2jh1b_ui as ui, a2jh1f_lifecycle as life, g5c2_interact as gi
from unicorn.arm_const import UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_LR

EV = Path(__file__).resolve().parents[1] / 'evidence'
VALID = '/tmp/a2jh4-corr-work'
MISS = '/tmp/a2jh4-corr-work-miss'
PPF_EXPECT = '6042e06212d80a15fea20c40223542da7511d856307c3ed6e85b68cfb99c5524'
FW_IN_ENCODER = 0x600D9E5C


def sha256(p):
    import hashlib
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def boot(work, tag):
    os.environ['VPLAY_DIR'] = work
    life.WORK = ui.WORK = work
    ui.SRC_SNAP = os.path.join(work, 'proto.boot.snap')
    ui.SRC_IMG = os.path.join(work, 'sd.img')
    ppf = os.path.join(work, 'PlayPlus_FreePlay_01.ppf')
    assert sha256(ppf) == PPF_EXPECT
    syms = {}
    for line in open(os.path.join(work, 'link.map')):
        parts = line.split()
        if len(parts) == 2 and parts[0].startswith('0x'):
            syms[parts[1]] = int(parts[0], 16) & ~1
    lab = ui.Lab(ppf, syms.get('cfw_sample_get', 0))
    if abs(lab.tempo()[0] - 120.0) > 0.05:
        lab.set_tempo(120.0)
    lab.open_audio(64)
    lab.configure(64)
    return lab


def hook_fw(lab, events):
    prev = lab.vp.addr_hooks.get(FW_IN_ENCODER)

    def hit(v):
        events.append(1)
        if prev:
            return prev(v)
    if FW_IN_ENCODER in lab.vp.addr_hooks:
        lab.vp.addr_hooks[FW_IN_ENCODER] = hit
    else:
        lab.vp.hook_addr(FW_IN_ENCODER, hit)


def main():
    EV.mkdir(parents=True, exist_ok=True)
    rows = []
    # CFG: still no fw_in_encoder
    print('POST H4-01', flush=True)
    lab = boot(VALID, 'p01')
    ev = []
    hook_fw(lab, ev)
    for _ in range(3):
        lab.s.turn(1, after_ms=150)
    rows.append({'id': 'POST-01', 'fw': len(ev), 'wmode': lab.h.wmode(),
                 'ok': len(ev) == 0 and lab.h.wmode() == gi.WMODE_GENESIS})

    # ERR: must NOT call fw_in_encoder; texts must not become Project/Play/Perform
    print('POST H4-09', flush=True)
    lab = boot(MISS, 'p09')
    ev = []
    hook_fw(lab, ev)
    gen = life.generate(lab, 'p09')
    texts_before = lab.h.texts()[-8:]
    for _ in range(5):
        lab.s.turn(1, after_ms=150)
    texts_after = lab.h.texts()[-8:]
    st = lab.vp.mu.mem_read(lab.h.base + 4, 1)[0] if lab.h.base else None
    native_menu = any(t in texts_after for t in ('Project', 'Play', 'Perform')) and not any(
        t in texts_before for t in ('Project', 'Play', 'Perform'))
    rows.append({'id': 'POST-09', 'fw': len(ev), 'st': st, 'phase': gen['audio'].get('phase_name'),
                 'native_menu': native_menu, 'texts_after': texts_after,
                 'ok': len(ev) == 0 and st == 2 and not native_menu})

    # Shift+encoder in ERR
    print('POST H4-10', flush=True)
    lab = boot(MISS, 'p10')
    ev = []
    hook_fw(lab, ev)
    life.generate(lab, 'p10')
    lab.h.tap(ui.BTN_SHIFT, 50)
    for _ in range(3):
        lab.s.turn(1, after_ms=150)
    st = lab.vp.mu.mem_read(lab.h.base + 4, 1)[0] if lab.h.base else None
    texts_after = lab.h.texts()[-8:]
    native_menu = any(t in ('Project', 'Play', 'Perform') for t in texts_after)
    rows.append({'id': 'POST-10', 'fw': len(ev), 'st': st, 'native_menu': native_menu,
                 'texts_after': texts_after,
                 'ok': len(ev) == 0 and st == 2})

    # After exit, fw_in_encoder should fire again
    print('POST H4-18', flush=True)
    lab = boot(VALID, 'p18')
    ev = []
    hook_fw(lab, ev)
    life.leave(lab, 'p18')
    for _ in range(3):
        lab.s.turn(1, after_ms=150)
    rows.append({'id': 'POST-18', 'fw': len(ev), 'wmode': lab.h.wmode(),
                 'ok': lab.h.wmode() != gi.WMODE_GENESIS and len(ev) > 0})

    # Valid generate still works
    print('POST gen', flush=True)
    lab = boot(VALID, 'pgen')
    gen = life.generate(lab, 'pgen')
    rows.append({'id': 'POST-GEN', 'phase': gen['audio'].get('phase_name'),
                 'ok': gen['audio'].get('phase_name') == 'DONE'})

    json.dump(rows, open(EV / 'postcheck.json', 'w'), indent=2)
    print('DONE', rows, flush=True)
    return 0 if all(r['ok'] for r in rows) else 1


if __name__ == '__main__':
    sys.exit(main())
