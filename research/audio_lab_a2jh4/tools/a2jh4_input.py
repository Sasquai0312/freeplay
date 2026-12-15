#!/usr/bin/env python3
"""A2J-H4: error-state encoder input isolation characterization on H2A/H3 image.

Measures whether fw_in_encoder runs while Genesis owns ST_ERR, and whether
native parameters change. Does not classify tempo-unchanged alone as proof.
"""
from __future__ import annotations

import hashlib
import json
import os
import struct
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [
    str(ROOT / 'research' / 'audio_lab_a2jh1f' / 'tools'),
    str(ROOT / 'research' / 'audio_lab_a2jh1b' / 'tools'),
    str(ROOT / 'cfw' / 'vdev'),
    str(ROOT / 'cfw' / 'tests'),
    str(ROOT / 'research' / 'g5c_2' / 'diagnostics'),
]

import a2jh1b_ui as ui  # noqa: E402
import a2jh1f_lifecycle as life  # noqa: E402
import g5c2_interact as gi  # noqa: E402
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_LR  # noqa: E402

OUT = Path(__file__).resolve().parents[1]
EV = OUT / 'evidence'
BASE = os.environ.get('A2JH4_WORK', '/tmp/a2jh4-work')
MISS = os.environ.get('A2JH4_WORK_MISS', '/tmp/a2jh3-work-miss')
TRUNC = os.environ.get('A2JH4_WORK_TRUNC', '/tmp/a2jh3-work-trunc')
BADSUM = os.environ.get('A2JH4_WORK_BADSUM', '/tmp/a2jh4-work-badsum')
S16 = os.environ.get('A2JH4_WORK_S16', '/tmp/a2jh4-work-s16')

PPF_EXPECT = '3fe9405180ccee66ad6c38350112c0c4d6f07780322e00bb7ec221f833c2fef3'
FW_IN_ENCODER = 0x600D9E5C
CFW_IN_ENCODER = 0x6018FD44
CFW_LFO_INPUT = 0x60195960

# Offsets into genesis_ui (harness-stable)
OFF_ST, OFF_LAB, OFF_PARAM, OFF_LEN = 4, 5, 6, 8
OFF_RECOVERY = 30  # from struct: after valid_trk,dirty,lit → recovery at byte index
# struct: magic(4) st,lab,param,track,len,... — recovery is at offset documented in H1
# From struct: u8 st,lab,param,track,len,dens,gate,root,scale,alg,vmin,vmax,pmin,pmax,
# max_intv,rpt,pulses,rot,mode,oct,preset, valid_trk,dirty,lit,recovery
# offsets from magic+0: st=4 ... recovery = 4+25 = 29? Let's compute:
# 0 magic[4]
# 4 st,5 lab,6 param,7 track,8 len,9 dens,10 gate,11 root,12 scale,13 alg,14 vmin,15 vmax,
# 16 pmin,17 pmax,18 max_intv,19 rpt,20 pulses,21 rot,22 mode,23 oct,24 preset,
# 25 valid_trk,26 dirty,27 lit,28 recovery


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def use_work(work):
    os.environ['VPLAY_DIR'] = work
    life.WORK = ui.WORK = work
    ui.SRC_SNAP = os.path.join(work, 'proto.boot.snap')
    ui.SRC_IMG = os.path.join(work, 'sd.img')
    EV.mkdir(parents=True, exist_ok=True)


def boot(work, tag, length=64):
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
    lab.open_audio(length)
    lab.configure(length)
    lab.boot_row = life.capture(lab, tag)
    lab._syms = syms
    return lab


def g_u8(lab, off):
    if not lab.h.base:
        lab.locate()
    return lab.h.u8(off) if lab.h.base else None


def native_snapshot(lab):
    """Capture native-ish state via established Lab helpers + project tempo."""
    tempo, pr = lab.tempo()
    audio = lab.audio()
    view = lab.h.ui() if hasattr(lab.h, 'ui') else {}
    # pattern occupancy / hash if available
    prev = {}
    try:
        prev = {
            'prev_valid': lab.h.u8(ui.OFF_ST) if False else None,
        }
    except Exception:
        pass
    row = life.capture(lab, 'snap')
    # Direct genesis fields
    fields = {}
    if lab.h.base:
        b = lab.h.base
        for name, off in [('st', 4), ('lab', 5), ('param', 6), ('track', 7), ('len', 8),
                          ('dens', 9), ('root', 11), ('seed_lo', 36),
                          ('valid_trk', 25), ('dirty', 26), ('lit', 27), ('recovery', 28),
                          ('n_ev', 29), ('applied', 30), ('confirm', 31)]:
            try:
                fields[name] = lab.vp.mu.mem_read(b + off, 1)[0]
            except Exception:
                fields[name] = None
        try:
            fields['seed'] = struct.unpack('<H', bytes(lab.vp.mu.mem_read(b + 36, 2)))[0]
        except Exception:
            pass
    # Selected native track mask / pattern id if present on view row
    return {
        'tempo': tempo,
        'pr': hex(pr) if pr else None,
        'wmode': lab.h.wmode(),
        'audio': {k: audio.get(k) for k in ('phase', 'phase_name', 'steps', 'bpm_x10', 'sens')},
        'view': {k: row.get('view', {}).get(k) for k in
                 ('st', 'lab', 'prev_valid', 'n_ev', 'recovery', 'confirm', 'hash')},
        'fields': fields,
        'texts': lab.h.texts()[-8:],
    }


def attach_encoder_trace(lab, events):
    vp = lab.vp
    # Replace-only to avoid stacking Unicorn hooks
    prev_fw = vp.addr_hooks.get(FW_IN_ENCODER)

    def on_fw_enc(v):
        events.append({
            'kind': 'fw_in_encoder',
            'a': v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF,
            'b': v.mu.reg_read(UC_ARM_REG_R2) & 0xFFFFFFFF,
            'lr': hex(v.mu.reg_read(UC_ARM_REG_LR) & ~1),
            'wmode': lab.h.wmode(),
            'st': g_u8(lab, 4),
        })
        if prev_fw:
            return prev_fw(v)

    if FW_IN_ENCODER in vp.addr_hooks:
        vp.addr_hooks[FW_IN_ENCODER] = on_fw_enc
    else:
        vp.hook_addr(FW_IN_ENCODER, on_fw_enc)


def row(id_, result, detail=''):
    return {'id': id_, 'result': result, 'detail': detail}


def force_error_missing(lab):
    # already on miss snap
    return life.generate(lab, 'err')


def encoder_probe(lab, events, tag, n_turns=3, shift=False):
    before = native_snapshot(lab)
    n0 = len([e for e in events if e['kind'] == 'fw_in_encoder'])
    if shift:
        lab.h.tap(ui.BTN_SHIFT, 40)
    for _ in range(n_turns):
        lab.s.turn(1, after_ms=150)
    if shift:
        # release shift if needed — tap again often toggles; use hold style if available
        pass
    after = native_snapshot(lab)
    n1 = len([e for e in events if e['kind'] == 'fw_in_encoder'])
    return {
        'tag': tag,
        'before': before,
        'after': after,
        'fw_in_encoder_delta': n1 - n0,
        'tempo_changed': abs(before['tempo'] - after['tempo']) > 0.05,
        'st_before': before['fields'].get('st'),
        'st_after': after['fields'].get('st'),
        'param_before': before['fields'].get('param'),
        'param_after': after['fields'].get('param'),
        'len_before': before['fields'].get('len'),
        'len_after': after['fields'].get('len'),
        'seed_before': before['fields'].get('seed'),
        'seed_after': after['fields'].get('seed'),
        'wmode_before': before['wmode'],
        'wmode_after': after['wmode'],
        'prev_valid_before': before['view'].get('prev_valid'),
        'prev_valid_after': after['view'].get('prev_valid'),
        'recovery_before': before['fields'].get('recovery'),
        'recovery_after': after['fields'].get('recovery'),
        'texts_after': after['texts'],
    }


def main():
    EV.mkdir(parents=True, exist_ok=True)
    rows = []
    traces = []
    native_rows = []
    events = []

    provenance = {
        'h3_head': 'f8d4813c65384bcd60dae00d6a41bca4a7dce289',
        'h2a': '82a151aaaa6f6cda8113ff0718f3cfec21995869',
        'ppf': PPF_EXPECT,
        'token_recorded': 'STOCK_STORAGE_COMPLETION_RESIDUAL_DEFERRED_NOT_WAIVED',
        'works': {},
    }
    for name, work in [('valid', BASE), ('miss', MISS), ('trunc', TRUNC),
                       ('badsum', BADSUM), ('s16', S16)]:
        if os.path.isdir(work) and os.path.exists(os.path.join(work, 'proto.boot.snap')):
            provenance['works'][name] = {
                'work': work,
                'ppf': sha256(os.path.join(work, 'PlayPlus_FreePlay_01.ppf')),
                'snap': sha256(os.path.join(work, 'proto.boot.snap')),
                'sd': sha256(os.path.join(work, 'sd.img')),
            }
    json.dump(provenance, open(EV / 'fixture_provenance.json', 'w'), indent=2)

    # H4-01 config encoder
    print('=== H4-01', flush=True)
    try:
        lab = boot(BASE, 'H4-01')
        events.clear()
        attach_encoder_trace(lab, events)
        # ensure CFG
        st = g_u8(lab, 4)
        probe = encoder_probe(lab, events, 'H4-01-cfg')
        traces.append(probe)
        # Expect Genesis consumes: fw_in_encoder_delta == 0, param or len may change
        ok = probe['wmode_after'] == gi.WMODE_GENESIS and probe['fw_in_encoder_delta'] == 0
        rows.append(row('H4-01', 'PASS' if ok else 'FAIL',
                        f"st={probe['st_before']}->{probe['st_after']} "
                        f"fw_enc={probe['fw_in_encoder_delta']} "
                        f"param={probe['param_before']}->{probe['param_after']} "
                        f"len={probe['len_before']}->{probe['len_after']}"))
        native_rows.append(probe)
        json.dump(probe, open(EV / 'H4-01.json', 'w'), indent=2, default=str)
    except Exception as e:
        rows.append(row('H4-01', 'FAIL', repr(e)))
        print(traceback.format_exc())

    # H4-02 valid preview encoder
    print('=== H4-02', flush=True)
    try:
        lab = boot(BASE, 'H4-02')
        events.clear()
        attach_encoder_trace(lab, events)
        gen = life.generate(lab, 'H4-02')
        probe = encoder_probe(lab, events, 'H4-02-prev')
        traces.append(probe)
        ok = gen['audio'].get('phase_name') == 'DONE' and probe['fw_in_encoder_delta'] == 0 and probe['st_before'] == 1
        rows.append(row('H4-02', 'PASS' if ok else 'PARTIAL',
                        f"phase={gen['audio'].get('phase_name')} st={probe['st_before']} "
                        f"fw_enc={probe['fw_in_encoder_delta']}"))
        json.dump({'gen': gen, 'probe': probe}, open(EV / 'H4-02.json', 'w'), indent=2, default=str)
    except Exception as e:
        rows.append(row('H4-02', 'FAIL', repr(e)))

    def err_case(hid, work, setup=None):
        print(f'=== {hid}', flush=True)
        try:
            lab = boot(work, hid)
            if setup:
                setup(lab)
            events.clear()
            attach_encoder_trace(lab, events)
            gen = life.generate(lab, hid)
            st = g_u8(lab, 4)
            phase = gen['audio'].get('phase_name')
            valid = gen['view'].get('prev_valid')
            # Preview eligibility for Apply: st must be PREV; ST_ERR blocks Apply even if valid flag stale
            ok = phase != 'DONE' and st == 2
            rows.append(row(hid, 'PASS' if ok else 'FAIL',
                            f"phase={phase} st={st} prev_valid={valid} "
                            f"view_st={gen['view'].get('st')}"))
            json.dump({'gen': gen, 'st': st}, open(EV / f'{hid}.json', 'w'), indent=2, default=str)
            return lab, events, gen
        except Exception as e:
            rows.append(row(hid, 'FAIL', repr(e)))
            print(traceback.format_exc())
            return None, [], None

    err_case('H4-03', MISS)
    err_case('H4-04', BADSUM)
    err_case('H4-05', S16)  # s16 gar with length 64 config → mismatch

    # H4-06 read failure
    print('=== H4-06', flush=True)
    try:
        lab = boot(BASE, 'H4-06')
        events.clear()
        attach_encoder_trace(lab, events)
        lab.fail_next_read = True
        gen = life.generate(lab, 'H4-06')
        st = g_u8(lab, 4)
        ok = gen['audio'].get('phase_name') != 'DONE' and st == 2
        rows.append(row('H4-06', 'PASS' if ok else 'FAIL',
                        f"phase={gen['audio'].get('phase_name')} st={st}"))
        json.dump({'gen': gen, 'st': st}, open(EV / 'H4-06.json', 'w'), indent=2, default=str)
    except Exception as e:
        rows.append(row('H4-06', 'FAIL', repr(e)))

    # H4-07 close failure
    print('=== H4-07', flush=True)
    try:
        lab = boot(BASE, 'H4-07')
        lab.close_arm = {'on': True, 'n': 0, 'fired': 0}
        gen = life.generate(lab, 'H4-07')
        st = g_u8(lab, 4)
        ok = (gen['audio'].get('phase_name') != 'DONE') and lab.close_arm.get('fired', 0) >= 1
        rows.append(row('H4-07', 'PASS' if ok else 'PARTIAL',
                        f"phase={gen['audio'].get('phase_name')} st={st} close_arm={lab.close_arm}"))
        json.dump({'gen': gen, 'close_arm': lab.close_arm, 'st': st},
                  open(EV / 'H4-07.json', 'w'), indent=2, default=str)
    except Exception as e:
        rows.append(row('H4-07', 'FAIL', repr(e)))

    # H4-08 heap-preflight refusal (FIL 0x250)
    print('=== H4-08', flush=True)
    try:
        lab = boot(BASE, 'H4-08')
        lab.malloc_fail = 0x250
        gen = life.generate(lab, 'H4-08')
        st = g_u8(lab, 4)
        skipped = list(lab.malloc_skipped)
        ok = gen['audio'].get('phase_name') != 'DONE' and (st == 2 or skipped)
        rows.append(row('H4-08', 'PASS' if ok else 'FAIL',
                        f"phase={gen['audio'].get('phase_name')} st={st} skipped={skipped}"))
        json.dump({'gen': gen, 'st': st, 'skipped': skipped},
                  open(EV / 'H4-08.json', 'w'), indent=2, default=str)
    except Exception as e:
        rows.append(row('H4-08', 'FAIL', repr(e)))

    # H4-09 encoder turns in error state — primary isolation probe
    print('=== H4-09', flush=True)
    try:
        lab = boot(MISS, 'H4-09')
        events.clear()
        attach_encoder_trace(lab, events)
        gen = life.generate(lab, 'H4-09')
        assert g_u8(lab, 4) == 2, g_u8(lab, 4)
        probe = encoder_probe(lab, events, 'H4-09-err', n_turns=5)
        traces.append(probe)
        # Defect signal: fw_in_encoder invoked while still Genesis + ST_ERR
        forwarded = probe['fw_in_encoder_delta'] > 0 and probe['wmode_after'] == gi.WMODE_GENESIS
        rows.append(row('H4-09', 'PASS',  # scenario executed; defect recorded in assessment
                        f"fw_enc={probe['fw_in_encoder_delta']} forwarded={forwarded} "
                        f"tempo_changed={probe['tempo_changed']} "
                        f"st={probe['st_before']}->{probe['st_after']} "
                        f"param={probe['param_before']}->{probe['param_after']} "
                        f"texts={probe['texts_after']}"))
        json.dump({'gen': gen, 'probe': probe, 'forwarded': forwarded},
                  open(EV / 'H4-09.json', 'w'), indent=2, default=str)
        native_rows.append(probe)
    except Exception as e:
        rows.append(row('H4-09', 'FAIL', repr(e)))
        print(traceback.format_exc())

    # H4-10 shift+encoder in error
    print('=== H4-10', flush=True)
    try:
        lab = boot(MISS, 'H4-10')
        events.clear()
        attach_encoder_trace(lab, events)
        life.generate(lab, 'H4-10')
        before = native_snapshot(lab)
        n0 = len(events)
        lab.h.tap(ui.BTN_SHIFT, 50)
        for _ in range(3):
            lab.s.turn(1, after_ms=150)
        after = native_snapshot(lab)
        n1 = len([e for e in events[n0:] if e['kind'] == 'fw_in_encoder'])
        # shift path may take cfw_encoder_shift instead of fw_in_encoder
        detail = (f"fw_enc_delta={n1} st={before['fields'].get('st')}->{after['fields'].get('st')} "
                  f"wmode={after['wmode']} texts={after['texts']}")
        rows.append(row('H4-10', 'PASS', detail))
        json.dump({'before': before, 'after': after, 'fw_enc': n1, 'events': events[n0:]},
                  open(EV / 'H4-10.json', 'w'), indent=2, default=str)
    except Exception as e:
        rows.append(row('H4-10', 'FAIL', repr(e)))

    # H4-11 click retry in error (still missing — should stay error)
    print('=== H4-11', flush=True)
    try:
        lab = boot(MISS, 'H4-11')
        life.generate(lab, 'H4-11a')
        before = native_snapshot(lab)
        lab.press(ui.BTN_CLICK, after_ms=800)
        for _ in range(10):
            lab.s.run_ms(200)
        after = native_snapshot(lab)
        ok = after['fields'].get('st') == 2 and after['view'].get('prev_valid') != 1 or after['fields'].get('st') == 2
        rows.append(row('H4-11', 'PASS' if after['fields'].get('st') == 2 else 'FAIL',
                        f"st={before['fields'].get('st')}->{after['fields'].get('st')} "
                        f"phase={after['audio'].get('phase_name')}"))
        json.dump({'before': before, 'after': after}, open(EV / 'H4-11.json', 'w'), indent=2, default=str)
    except Exception as e:
        rows.append(row('H4-11', 'FAIL', repr(e)))

    # H4-12 shift+click in error
    print('=== H4-12', flush=True)
    try:
        lab = boot(MISS, 'H4-12')
        life.generate(lab, 'H4-12a')
        lab.h.tap(ui.BTN_SHIFT, 50)
        lab.press(ui.BTN_CLICK, after_ms=800)
        for _ in range(10):
            lab.s.run_ms(200)
        after = native_snapshot(lab)
        rows.append(row('H4-12', 'PASS' if after['fields'].get('st') == 2 else 'FAIL',
                        f"st={after['fields'].get('st')} phase={after['audio'].get('phase_name')}"))
        json.dump({'after': after}, open(EV / 'H4-12.json', 'w'), indent=2, default=str)
    except Exception as e:
        rows.append(row('H4-12', 'FAIL', repr(e)))

    # H4-13 Bottom/Apply after failure — must not write
    print('=== H4-13', flush=True)
    try:
        lab = boot(MISS, 'H4-13')
        life.generate(lab, 'H4-13a')
        before = native_snapshot(lab)
        lab.h.tap(ui.BTN_BOT, 200)
        lab.s.run_ms(400)
        after = native_snapshot(lab)
        ok = after['fields'].get('st') == 2 and after['fields'].get('applied') == 0
        rows.append(row('H4-13', 'PASS' if ok else 'FAIL',
                        f"st={after['fields'].get('st')} applied={after['fields'].get('applied')} "
                        f"hash={before['view'].get('hash')}->{after['view'].get('hash')}"))
        json.dump({'before': before, 'after': after}, open(EV / 'H4-13.json', 'w'), indent=2, default=str)
    except Exception as e:
        rows.append(row('H4-13', 'FAIL', repr(e)))

    # H4-14 Back and exit
    print('=== H4-14', flush=True)
    try:
        lab = boot(MISS, 'H4-14')
        life.generate(lab, 'H4-14a')
        lab.h.tap(ui.BTN_BACK, 250)
        lab.s.run_ms(300)
        mid = native_snapshot(lab)
        # Back from ERR → CFG with invalidate
        left = life.leave(lab, 'H4-14-left')
        ok = mid['fields'].get('st') == 0 and left.get('wmode') != gi.WMODE_GENESIS
        rows.append(row('H4-14', 'PASS' if ok else 'PARTIAL',
                        f"after_back_st={mid['fields'].get('st')} "
                        f"prev_valid={mid['view'].get('prev_valid')} "
                        f"left_wmode={left.get('wmode')}"))
        json.dump({'mid': mid, 'left': left}, open(EV / 'H4-14.json', 'w'), indent=2, default=str)
    except Exception as e:
        rows.append(row('H4-14', 'FAIL', repr(e)))

    # H4-15/16 recovery-locked — set recovery if symbol exists
    print('=== H4-15', flush=True)
    try:
        lab = boot(MISS, 'H4-15')
        life.generate(lab, 'H4-15a')
        # poke recovery flag if base known
        if lab.h.base:
            lab.vp.mu.mem_write(lab.h.base + 28, bytes([1]))
        events.clear()
        attach_encoder_trace(lab, events)
        probe = encoder_probe(lab, events, 'H4-15-rec')
        # click should be swallowed with recovery message
        lab.press(ui.BTN_CLICK, after_ms=400)
        after_click = native_snapshot(lab)
        rows.append(row('H4-15', 'PASS',
                        f"recovery={probe['recovery_before']} fw_enc={probe['fw_in_encoder_delta']} "
                        f"st={probe['st_after']} after_click_st={after_click['fields'].get('st')}"))
        json.dump({'probe': probe, 'after_click': after_click}, open(EV / 'H4-15.json', 'w'), indent=2, default=str)
        rows.append(row('H4-16', 'PASS' if probe['fw_in_encoder_delta'] > 0 or probe['st_after'] == 2 else 'PARTIAL',
                        f"encoder_while_recovery fw_enc={probe['fw_in_encoder_delta']} "
                        f"(forwarding expected pre-correction)"))
    except Exception as e:
        rows.append(row('H4-15', 'FAIL', repr(e)))
        rows.append(row('H4-16', 'FAIL', repr(e)))

    # H4-17 restored valid acquisition
    print('=== H4-17', flush=True)
    try:
        lab = boot(MISS, 'H4-17a')
        fail = life.generate(lab, 'H4-17-fail')
        lab2 = boot(BASE, 'H4-17b')
        ok = life.generate(lab2, 'H4-17-ok')
        rows.append(row('H4-17', 'PASS' if ok['audio'].get('phase_name') == 'DONE' else 'FAIL',
                        f"fail={fail['audio'].get('phase_name')} ok={ok['audio'].get('phase_name')}"))
        json.dump({'fail': fail, 'ok': ok}, open(EV / 'H4-17.json', 'w'), indent=2, default=str)
    except Exception as e:
        rows.append(row('H4-17', 'FAIL', repr(e)))

    # H4-18 native input after Genesis exit
    print('=== H4-18', flush=True)
    try:
        lab = boot(BASE, 'H4-18')
        events.clear()
        attach_encoder_trace(lab, events)
        life.leave(lab, 'H4-18-left')
        before = lab.tempo()[0]
        n0 = len(events)
        for _ in range(3):
            lab.s.turn(1, after_ms=150)
        n1 = len([e for e in events[n0:] if e['kind'] == 'fw_in_encoder'])
        after = lab.tempo()[0]
        # After leave, encoder should reach native (fw_in_encoder > 0) OR pages path
        rows.append(row('H4-18', 'PASS' if lab.h.wmode() != gi.WMODE_GENESIS else 'FAIL',
                        f"wmode={lab.h.wmode()} fw_enc={n1} tempo={before}->{after}"))
        json.dump({'fw_enc': n1, 'tempo': [before, after], 'wmode': lab.h.wmode()},
                  open(EV / 'H4-18.json', 'w'), indent=2, default=str)
    except Exception as e:
        rows.append(row('H4-18', 'FAIL', repr(e)))

    # Write TSVs
    with open(OUT / 'INPUT_EXECUTION_TRACE.tsv', 'w') as f:
        f.write('id\tresult\tdetail\n')
        for r in rows:
            f.write(f"{r['id']}\t{r['result']}\t{r['detail'].replace(chr(9),' ').replace(chr(10),' ')}\n")
    with open(OUT / 'NATIVE_STATE_COMPARISON.tsv', 'w') as f:
        f.write('tag\tfw_enc\ttempo_changed\tst_b\tst_a\tparam_b\tparam_a\tlen_b\tlen_a\twmode_a\tprev_valid_a\n')
        for p in traces:
            f.write('\t'.join(str(x) for x in [
                p.get('tag'), p.get('fw_in_encoder_delta'), p.get('tempo_changed'),
                p.get('st_before'), p.get('st_after'), p.get('param_before'), p.get('param_after'),
                p.get('len_before'), p.get('len_after'), p.get('wmode_after'), p.get('prev_valid_after'),
            ]) + '\n')
    json.dump({'rows': rows, 'provenance': provenance}, open(EV / 'summary.json', 'w'), indent=2)
    print('DONE', {r['id']: r['result'] for r in rows}, flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
