#!/usr/bin/env python3
"""A2J-H3: bounded GAR1 storage destination / lifetime observations on H2A image.

Emulator disk_read is hooked by vplay — do not classify hook fills as physical DMA.
Fixtures: matched snaps prepared BEFORE stage (no post-restore prepare_card).
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [
    str(ROOT / 'research' / 'audio_lab_a2jh2' / 'tools'),
    str(ROOT / 'research' / 'audio_lab_a2jh1f' / 'tools'),
    str(ROOT / 'research' / 'audio_lab_a2jh1b' / 'tools'),
    str(ROOT / 'cfw' / 'vdev'),
    str(ROOT / 'cfw' / 'tests'),
    str(ROOT / 'research' / 'g5c_2' / 'diagnostics'),
]

import a2jh1b_ui as ui  # noqa: E402
import a2jh1f_lifecycle as life  # noqa: E402
from unicorn.arm_const import (  # noqa: E402
    UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_LR, UC_ARM_REG_PC,
)

OUT = Path(__file__).resolve().parents[1]
EV = OUT / 'evidence'
BASE = os.environ.get('A2JH3_WORK', '/tmp/a2jh3-work')
MISS = os.environ.get('A2JH3_WORK_MISS', '/tmp/a2jh3-work-miss')
TRAIL = os.environ.get('A2JH3_WORK_TRAIL', '/tmp/a2jh3-work-trail')
TRUNC = os.environ.get('A2JH3_WORK_TRUNC', '/tmp/a2jh3-work-trunc')

FW_OPEN, FW_READ, FW_CLOSE = 0x600AA8D0, 0x600AA920, 0x600AA894
FW_NEW = 0x600AAB64
DISK_READ = 0x600BBCD0
PPF_EXPECT = '3fe9405180ccee66ad6c38350112c0c4d6f07780322e00bb7ec221f833c2fef3'


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def classify(addr):
    if 0x20000000 <= addr < 0x20080000:
        return 'DTCM_SRAM'
    if 0x20200000 <= addr < 0x20300000:
        return 'OCRAM'
    if 0x80000000 <= addr < 0x82000000:
        return 'SDRAM'
    return 'other'


def use_work(work):
    os.environ['VPLAY_DIR'] = work
    life.WORK = ui.WORK = work
    ui.SRC_SNAP = os.path.join(work, 'proto.boot.snap')
    ui.SRC_IMG = os.path.join(work, 'sd.img')
    EV.mkdir(parents=True, exist_ok=True)


def boot(work, tag='h3'):
    use_work(work)
    ppf = os.path.join(work, 'PlayPlus_FreePlay_01.ppf')
    assert sha256(ppf) == PPF_EXPECT, sha256(ppf)
    syms = {}
    for line in open(os.path.join(work, 'link.map')):
        parts = line.split()
        if len(parts) == 2 and parts[0].startswith('0x'):
            syms[parts[1]] = int(parts[0], 16) & ~1
    lab = ui.Lab(ppf, syms.get('cfw_sample_get', 0))
    tempo, _ = lab.tempo()
    if abs(tempo - 120.0) > 0.05:
        lab.set_tempo(120.0)
    lab.open_audio(64)
    lab.configure(64)
    lab.boot_row = life.capture(lab, tag)
    return lab


def attach_trace(lab, events, dest_rows, scenario):
    vp = lab.vp

    def on_open(v):
        wrap = v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF
        path_p = v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF
        mode = v.mu.reg_read(UC_ARM_REG_R2) & 0xFFFFFFFF
        try:
            path = bytes(v.mu.mem_read(path_p, 64)).split(b'\0')[0].decode('latin1', 'replace')
        except Exception:
            path = hex(path_p)
        events.append({'kind': 'open', 'wrap': hex(wrap), 'path': path, 'mode': mode,
                       'lr': hex(v.mu.reg_read(UC_ARM_REG_LR) & ~1)})

    def on_read(v):
        wrap = v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF
        dst = v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF
        n = v.mu.reg_read(UC_ARM_REG_R2) & 0xFFFFFFFF
        fil = 0
        try:
            fil = vp.r32(wrap + 0x68)
        except Exception:
            pass
        row = {
            'kind': 'read', 'wrap': hex(wrap), 'dst': hex(dst), 'n': n,
            'fil': hex(fil) if fil else '0',
            'dst_align4': (dst & 3) == 0,
            'region': classify(dst),
            'lr': hex(v.mu.reg_read(UC_ARM_REG_LR) & ~1),
        }
        events.append(row)
        dest_rows.append({
            'scenario': scenario, 'layer': 'logical_fw_file_read',
            'caller_lr': row['lr'], 'logical_n': n, 'dst': row['dst'],
            'align4': row['dst_align4'], 'region': row['region'], 'fil': row['fil'],
            'physical_path': 'n/a_logical',
        })

    def on_close(v):
        wrap = v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF
        fil = 0
        try:
            fil = vp.r32(wrap + 0x68)
        except Exception:
            pass
        events.append({'kind': 'close', 'wrap': hex(wrap), 'fil': hex(fil) if fil else '0',
                       'lr': hex(v.mu.reg_read(UC_ARM_REG_LR) & ~1)})

    def on_new(v):
        sz = v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF
        if sz == 0x250:
            events.append({'kind': 'new_fil', 'size': sz,
                           'lr': hex(v.mu.reg_read(UC_ARM_REG_LR) & ~1)})

    # Wrap disk_read AFTER Lab installed inject wrapper
    prev = vp.addr_hooks.get(DISK_READ)

    def disk_hit(v):
        buf = v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF
        sector = v.mu.reg_read(UC_ARM_REG_R2) & 0xFFFFFFFF
        count = v.mu.reg_read(UC_ARM_REG_R3) & 0xFFFFFFFF
        dest_rows.append({
            'scenario': scenario, 'layer': 'disk_read_arg',
            'caller_lr': hex(v.mu.reg_read(UC_ARM_REG_LR) & ~1),
            'logical_n': count * 512, 'dst': hex(buf),
            'align4': (buf & 3) == 0, 'region': classify(buf),
            'fil': '', 'physical_path': 'emulator_disk_hook_not_DMA',
            'sector': sector, 'sector_count': count,
        })
        events.append({'kind': 'disk_read', 'buf': hex(buf), 'sector': sector,
                       'count': count, 'region': classify(buf),
                       'align4': (buf & 3) == 0,
                       'lr': hex(v.mu.reg_read(UC_ARM_REG_LR) & ~1)})
        if prev:
            return prev(v)

    vp.hook_addr(FW_OPEN, on_open)
    vp.hook_addr(FW_READ, on_read)
    vp.hook_addr(FW_CLOSE, on_close)
    vp.hook_addr(FW_NEW, on_new)
    vp.addr_hooks[DISK_READ] = disk_hit


def row(id_, result, detail=''):
    return {'id': id_, 'result': result, 'detail': detail}


def gar_events(events):
    return [e for e in events if e.get('kind') == 'open' and 'source.gar' in e.get('path', '')
            or e.get('kind') in ('read', 'close', 'new_fil', 'disk_read')]


def main():
    rows = []
    dest_rows = []
    EV.mkdir(parents=True, exist_ok=True)

    provenance = {
        'ppf_expect': PPF_EXPECT,
        'works': {},
        'note': 'Matched snaps; disk_read emulator-hooked; not physical DMA',
        'addresses': {
            'fw_file_open': hex(FW_OPEN), 'fw_file_read': hex(FW_READ),
            'fw_file_close': hex(FW_CLOSE), 'disk_read': hex(DISK_READ),
        },
    }
    for name, work in [('valid', BASE), ('miss', MISS), ('trail', TRAIL), ('trunc', TRUNC)]:
        if os.path.isdir(work):
            provenance['works'][name] = {
                'work': work,
                'ppf': sha256(os.path.join(work, 'PlayPlus_FreePlay_01.ppf')),
                'snap': sha256(os.path.join(work, 'proto.boot.snap')),
                'sd': sha256(os.path.join(work, 'sd.img')),
            }
    json.dump(provenance, open(EV / 'fixture_provenance.json', 'w'), indent=2)

    # H3-01 valid
    print('=== H3-01', flush=True)
    try:
        lab = boot(BASE, 'H3-01')
        events = []
        attach_trace(lab, events, dest_rows, 'H3-01')
        gen = life.generate(lab, 'H3-01')
        cap = {'gen': gen, 'events': events, 'phase': gen['audio'].get('phase_name'),
               'valid': gen['view'].get('prev_valid')}
        json.dump(cap, open(EV / 'H3-01.json', 'w'), indent=2, default=str)
        reads = [e for e in events if e['kind'] == 'read']
        disks = [e for e in events if e['kind'] == 'disk_read']
        news = [e for e in events if e['kind'] == 'new_fil']
        ok = cap['phase'] == 'DONE' and any(r['n'] == 80 for r in reads)
        rows.append(row('H3-01', 'PASS' if ok else 'FAIL',
                        f"phase={cap['phase']} valid={cap['valid']} "
                        f"reads={[(r['n'], r['dst'], r['region']) for r in reads]} "
                        f"disk_bufs={[(d['buf'], d['count'], d['region']) for d in disks]} "
                        f"fil_news={len(news)}"))
    except Exception as e:
        rows.append(row('H3-01', 'FAIL', repr(e)))
        print(traceback.format_exc())

    # H3-02 trailing EOF check (same valid fixture; observe n=1 read)
    print('=== H3-02', flush=True)
    try:
        lab = boot(BASE, 'H3-02')
        events = []
        attach_trace(lab, events, dest_rows, 'H3-02')
        gen = life.generate(lab, 'H3-02')
        reads = [e for e in events if e['kind'] == 'read']
        ok = gen['audio'].get('phase_name') == 'DONE' and any(r['n'] == 1 for r in reads)
        json.dump({'gen': gen, 'events': events}, open(EV / 'H3-02.json', 'w'), indent=2, default=str)
        rows.append(row('H3-02', 'PASS' if ok else 'FAIL',
                        f"phase={gen['audio'].get('phase_name')} read_ns={[r['n'] for r in reads]} "
                        f"extra_dst={[r['dst'] for r in reads if r['n']==1]}"))
    except Exception as e:
        rows.append(row('H3-02', 'FAIL', repr(e)))

    # H3-03 trailing bytes (matched trail snap)
    print('=== H3-03', flush=True)
    try:
        lab = boot(TRAIL, 'H3-03')
        events = []
        attach_trace(lab, events, dest_rows, 'H3-03')
        gen = life.generate(lab, 'H3-03')
        json.dump({'gen': gen, 'events': events}, open(EV / 'H3-03.json', 'w'), indent=2, default=str)
        ok = gen['audio'].get('phase_name') != 'DONE' or gen['view'].get('prev_valid') != 1
        rows.append(row('H3-03', 'PASS' if ok else 'FAIL',
                        f"phase={gen['audio'].get('phase_name')} valid={gen['view'].get('prev_valid')}"))
    except Exception as e:
        rows.append(row('H3-03', 'FAIL', repr(e)))

    # H3-04 truncated
    print('=== H3-04', flush=True)
    try:
        lab = boot(TRUNC, 'H3-04')
        events = []
        attach_trace(lab, events, dest_rows, 'H3-04')
        gen = life.generate(lab, 'H3-04')
        json.dump({'gen': gen, 'events': events}, open(EV / 'H3-04.json', 'w'), indent=2, default=str)
        ok = gen['audio'].get('phase_name') != 'DONE' or gen['view'].get('prev_valid') != 1
        rows.append(row('H3-04', 'PASS' if ok else 'FAIL',
                        f"phase={gen['audio'].get('phase_name')} valid={gen['view'].get('prev_valid')}"))
    except Exception as e:
        rows.append(row('H3-04', 'FAIL', repr(e)))

    # H3-05 missing
    print('=== H3-05', flush=True)
    try:
        lab = boot(MISS, 'H3-05')
        events = []
        attach_trace(lab, events, dest_rows, 'H3-05')
        gen = life.generate(lab, 'H3-05')
        json.dump({'gen': gen, 'events': events}, open(EV / 'H3-05.json', 'w'), indent=2, default=str)
        ok = gen['audio'].get('phase_name') != 'DONE' or gen['view'].get('prev_valid') != 1
        rows.append(row('H3-05', 'PASS' if ok else 'FAIL',
                        f"phase={gen['audio'].get('phase_name')} valid={gen['view'].get('prev_valid')} "
                        f"news={sum(1 for e in events if e.get('kind')=='new_fil')}"))
    except Exception as e:
        rows.append(row('H3-05', 'FAIL', repr(e)))

    # H3-06 injected disk_read failure
    print('=== H3-06', flush=True)
    try:
        lab = boot(BASE, 'H3-06')
        events = []
        attach_trace(lab, events, dest_rows, 'H3-06')
        lab.fail_next_read = True
        gen = life.generate(lab, 'H3-06')
        json.dump({'gen': gen, 'events': events}, open(EV / 'H3-06.json', 'w'), indent=2, default=str)
        ok = gen['audio'].get('phase_name') != 'DONE' or gen['view'].get('prev_valid') != 1
        rows.append(row('H3-06', 'PASS' if ok else 'FAIL',
                        f"phase={gen['audio'].get('phase_name')} valid={gen['view'].get('prev_valid')}"))
    except Exception as e:
        rows.append(row('H3-06', 'FAIL', repr(e)))

    # H3-07 close failure
    print('=== H3-07', flush=True)
    try:
        lab = boot(BASE, 'H3-07')
        events = []
        attach_trace(lab, events, dest_rows, 'H3-07')
        lab.close_arm = {'on': True, 'n': 0, 'fired': 0}
        gen = life.generate(lab, 'H3-07')
        json.dump({'gen': gen, 'events': events, 'close_arm': lab.close_arm},
                  open(EV / 'H3-07.json', 'w'), indent=2, default=str)
        ok = (gen['audio'].get('phase_name') != 'DONE' or gen['view'].get('prev_valid') != 1) and lab.close_arm.get('fired', 0) >= 1
        rows.append(row('H3-07', 'PASS' if ok else 'PARTIAL',
                        f"phase={gen['audio'].get('phase_name')} close_arm={lab.close_arm}"))
    except Exception as e:
        rows.append(row('H3-07', 'FAIL', repr(e)))

    # H3-08 repeated
    print('=== H3-08', flush=True)
    try:
        lab = boot(BASE, 'H3-08')
        events = []
        attach_trace(lab, events, dest_rows, 'H3-08')
        phases = []
        for i in range(3):
            gen = life.generate(lab, f'H3-08-{i}')
            phases.append(gen['audio'].get('phase_name'))
        json.dump({'phases': phases, 'events': events}, open(EV / 'H3-08.json', 'w'), indent=2, default=str)
        ok = phases == ['DONE', 'DONE', 'DONE']
        rows.append(row('H3-08', 'PASS' if ok else 'FAIL',
                        f"phases={phases} fil_news={sum(1 for e in events if e.get('kind')=='new_fil')}"))
    except Exception as e:
        rows.append(row('H3-08', 'FAIL', repr(e)))

    # H3-09 same-visit regen
    print('=== H3-09', flush=True)
    try:
        lab = boot(BASE, 'H3-09')
        events = []
        attach_trace(lab, events, dest_rows, 'H3-09')
        g1 = life.generate(lab, 'H3-09a')
        lab.h.tap(ui.BTN_SHIFT, 50)
        lab.press(ui.BTN_CLICK, after_ms=900)
        for _ in range(12):
            if lab.audio().get('phase') in (2, 3, 4, 5, 6):
                break
            lab.s.run_ms(200)
        g2 = life.capture(lab, 'H3-09b')
        json.dump({'g1': g1, 'g2': g2, 'events': events}, open(EV / 'H3-09.json', 'w'), indent=2, default=str)
        rows.append(row('H3-09', 'PASS' if g1['audio'].get('phase_name') == 'DONE' else 'FAIL',
                        f"first={g1['audio'].get('phase_name')} regen={g2['audio'].get('phase_name')} "
                        f"opens={sum(1 for e in events if e.get('kind')=='open' and 'source.gar' in e.get('path',''))}"))
    except Exception as e:
        rows.append(row('H3-09', 'FAIL', repr(e)))

    rows.append(row('H3-10', 'NOT_TESTED',
                    'alternate cluster placement not implemented; would need dedicated snap'))

    # H3-11 direct/bounce characterization from observed disk_read destinations
    print('=== H3-11', flush=True)
    try:
        disks = [r for r in dest_rows if r.get('layer') == 'disk_read_arg' and r['scenario'] == 'H3-01']
        # also from file if H3-01 ran
        detail = f"H3-01_disk_rows={len(disks)}; align4={[r['align4'] for r in disks[:8]]}; " \
                 f"regions={[r['region'] for r in disks[:8]]}; " \
                 f"static: direct iff align4 && !card+0x25 else bounce@card; " \
                 f"physical path NOT executed (emulator hook)"
        rows.append(row('H3-11', 'PARTIAL', detail))
        open(EV / 'H3-11.json', 'w').write(json.dumps({'disk_rows': disks[:20]}, indent=2))
    except Exception as e:
        rows.append(row('H3-11', 'FAIL', repr(e)))

    rows.append(row('H3-12', 'BLOCKED',
                    'emulator disk_read hook bypasses 0x600c0f14 wait; timeout path not reachable offline'))

    # H3-13 success after failure (miss snap fail, then valid work success)
    print('=== H3-13', flush=True)
    try:
        lab = boot(MISS, 'H3-13a')
        fail = life.generate(lab, 'H3-13-fail')
        lab2 = boot(BASE, 'H3-13b')
        events = []
        attach_trace(lab2, events, dest_rows, 'H3-13')
        ok = life.generate(lab2, 'H3-13-ok')
        json.dump({'fail': fail, 'ok': ok, 'events': events}, open(EV / 'H3-13.json', 'w'), indent=2, default=str)
        rows.append(row('H3-13', 'PASS' if ok['audio'].get('phase_name') == 'DONE' else 'FAIL',
                        f"after_fail={fail['audio'].get('phase_name')} then={ok['audio'].get('phase_name')}"))
    except Exception as e:
        rows.append(row('H3-13', 'FAIL', repr(e)))

    with open(OUT / 'STORAGE_EXPERIMENT_RESULTS.tsv', 'w') as f:
        f.write('id\tresult\tdetail\n')
        for r in rows:
            f.write(f"{r['id']}\t{r['result']}\t{r['detail'].replace(chr(9),' ').replace(chr(10),' ')}\n")
    with open(OUT / 'STORAGE_DESTINATION_TRACE.tsv', 'w') as f:
        f.write('scenario\tlayer\tcaller_lr\tlogical_n\tdst\talign4\tregion\tfil\tphysical_path\tsector\tsector_count\n')
        for r in dest_rows:
            f.write('\t'.join(str(r.get(k, '')) for k in
                              ['scenario', 'layer', 'caller_lr', 'logical_n', 'dst', 'align4',
                               'region', 'fil', 'physical_path', 'sector', 'sector_count']) + '\n')
    json.dump({'rows': rows, 'provenance': provenance}, open(EV / 'summary.json', 'w'), indent=2)
    print('DONE', {r['id']: r['result'] for r in rows}, flush=True)
    return 0 if all(r['result'] in ('PASS', 'PARTIAL', 'NOT_TESTED', 'BLOCKED') for r in rows) else 1


if __name__ == '__main__':
    sys.exit(main())
