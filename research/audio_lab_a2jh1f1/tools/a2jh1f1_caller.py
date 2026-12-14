#!/usr/bin/env python3
"""Watch the Save Project caller at 0x60102b10. Does not patch firmware."""
import json
import os
import sys

from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_SP

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'research', 'audio_lab_a2jh1f', 'tools')]

import a2jh1f_lifecycle as life  # noqa: E402
import flows  # noqa: E402

FN = 0x60102B10
INIT = 0x600CD09C
MENU = 0x600E6B24
DIALOG = 0x601059C4


def snap(lab, kind, vp):
    lab.locate()
    base = lab.h.base
    view = lab.view() if base else {}
    audio = lab.audio() if base else {}
    return {
        'kind': kind,
        'lr': hex(vp.mu.reg_read(UC_ARM_REG_LR) & ~1),
        'r0': hex(vp.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF),
        'r1': vp.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF,
        'r2': vp.mu.reg_read(UC_ARM_REG_R2) & 0xFFFFFFFF,
        'project': life.project_name(lab),
        'wmode': lab.h.wmode(),
        'st': view.get('st'),
        'valid': view.get('prev_valid'),
        'nev': view.get('nev'),
        'hash': view.get('dest_hash'),
        'confirm': view.get('confirm'),
        'recovery': view.get('recovery'),
        'lit': lab.h.u8(life.OFF_LIT) if base else None,
        'phase': audio.get('phase_name'),
        'audio': hex(audio.get('ptr') or 0),
        'texts': life.tail(lab, 6),
    }


def plant_saved_project():
    """Give the boot project an on-disk settings file so Save can take the existing-file branch."""
    sys.path.insert(0, os.path.join(ROOT, 'cfw', 'vdev'))
    import pyfat
    img = os.path.join(life.WORK, 'sd.img')
    fs = pyfat.Fat32(img)
    src = fs.read_file('/Projects/Gamma/SETTINGS')
    for path in ('/Project/settings', '/Projects/Project/settings'):
        if fs._lookup(path) is None:
            fs.write_file(path, src or b'set\n')
            print('planted', path, len(src or b''), flush=True)
        else:
            print('present', path, flush=True)
    fs.close()


def project_fields(lab, obj):
    inner = lab.vp.r32(obj)
    project = lab.vp.r32(inner + 4)
    def cstr(addr):
        raw = bytes(lab.vp.mu.mem_read(addr, 80)).split(b'\x00', 1)[0]
        return raw.decode('latin1', 'replace')
    return {
        'project_ptr': hex(project),
        'name': cstr(project + 0x2C),
        'parent': cstr(project + 0xE4),
        'dirty': lab.vp.mu.mem_read(project + 0x1EC, 1)[0],
    }


def main():
    ppf = sys.argv[1]
    plant_saved_project()
    lab = life.boot(ppf, 'caller')
    hits = []
    vp = lab.vp

    def watch(kind):
        def hit(v):
            r1 = v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF
            if kind == 'dialog' and r1 not in (0, 3):
                return
            if len(hits) >= 40:
                return
            row = snap(lab, kind, v)
            if kind == 'save-menu':
                row['fields'] = project_fields(lab, row['r0'] and int(row['r0'], 16))
                print('FIELDS', row['fields'], flush=True)
            hits.append(row)
            print('HIT', kind, row['lr'], 'r0', row['r0'], 'r1', r1, 'proj', row['project'],
                  'wmode', hits[-1]['wmode'], 'valid', hits[-1]['valid'],
                  'phase', hits[-1]['phase'], 'hash', hits[-1]['hash'], flush=True)
        return hit

    vp.hook_addr(MENU, watch('save-menu'))
    vp.hook_addr(FN, watch('saving-fn'))
    vp.hook_addr(INIT, watch('project-init'))
    vp.hook_addr(DIALOG, watch('dialog'))
    def built(v):
        if not hits or any(h['kind'] == 'built-path' for h in hits):
            return
        sp = v.mu.reg_read(UC_ARM_REG_SP)
        raw = bytes(v.mu.mem_read(sp + 8, 120)).split(b'\x00', 1)[0]
        hits.append({'kind': 'built-path', 'path': raw.decode('latin1', 'replace')})
        print('BUILT', hits[-1]['path'], flush=True)
    vp.hook_addr(0x600CCB74, built)
    vp.hook_addr(0x600E6B3A, watch('path-test-result'))
    vp.hook_addr(0x600E6B4E, watch('missing-path-branch'))
    vp.hook_addr(0x600E6B7C, watch('dirty-existing-branch'))

    life.generate(lab, 'preview')
    before = len(hits)
    lab.h.tap(flows.BTN_MENU, 400)
    print('after menu-while-genesis new hits', len(hits) - before, flush=True)
    row = life.capture(lab, 'while-genesis')
    life.leave(lab, 'left')
    flows.close_menu(lab.s)
    lab.set_tempo(90.0)
    life.capture(lab, 'dirtied')
    flows.open_menu(lab.s)
    flows.enter_item(lab.s, 0)
    before = len(hits)
    flows.enter_item(lab.s, 2, after_ms=1200)
    print('after save item new hits', len(hits) - before, 'screen', flows.current_screen(lab.s), flush=True)
    life.capture(lab, 'after-save-item')
    if life.question_up(lab):
        before = len(hits)
        lab.s.tap(0, hold_ms=50, after_ms=1500)
        print('after yes new hits', len(hits) - before, flush=True)
        life.capture(lab, 'after-yes')
    out = os.path.join(os.path.dirname(__file__), '..', 'evidence')
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, 'caller.json')
    with open(path, 'w') as f:
        json.dump({'hits': hits, 'rows': lab.rows if hasattr(lab, 'rows') else []}, f, indent=2)
    # life.capture does not store on lab.rows. Write hits only plus last texts.
    with open(path, 'w') as f:
        json.dump({'hits': hits}, f, indent=2)
    print('saved', path, 'hits', len(hits), flush=True)


if __name__ == '__main__':
    main()
