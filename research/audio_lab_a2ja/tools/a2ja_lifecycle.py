#!/usr/bin/env python3
"""A2J-A stale-analysis reproduction and regression on a C2-A image.

Authentic gestures use the stock menu, Genesis buttons, and the encoder.
Harness memory writes are labeled synthetic in the result record.

usage: a2ja_lifecycle.py PPF --out DIR [--only SL1,SL2]
"""
from __future__ import annotations

import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [
    os.path.join(ROOT, 'research', 'audio_lab_a2i', 'tools'),
    '/tmp/freeplay-g6d/cfw/vdev',
    '/tmp/freeplay-g6d/cfw/tests',
    '/tmp/freeplay-g6d/cfw/tools',
    os.path.join(ROOT, 'research', 'g5c_2', 'diagnostics'),
    os.path.join(ROOT, 'research', 'audio_lab_a2f', 'tests'),
    os.path.join(ROOT, 'research', 'audio_lab_a2g', 'tests'),
]

import a2i_native_apply_vdev as H  # noqa: E402

FREE_LIST, SBRK_END = 0x20039B54, 0x2003B198
OFF_LIT, OFF_PREV_VALID = 27, 139
# genesis_audio: src, phase, steps at +32 after the pointer in g->audio
OFF_APHASE, OFF_ASRC_S, OFF_ASTEPS = 33, 32, 34
GA = {0: 'IDLE', 1: 'RUN', 2: 'DONE', 3: 'ERR_READ', 4: 'ERR_CHANGED', 5: 'ERR_ENGINE', 6: 'CANCELLED'}


def wmode(c):
    vp, cfw = c.vp, c.d.cfw_ram
    if vp.r32(cfw + 144) != 0x56494557:
        return 0
    return vp.mu.mem_read(cfw + 144 + 41, 1)[0]


def heap(c):
    return dict(free_list=hex(c.vp.r32(FREE_LIST)), sbrk_end=hex(c.vp.r32(SBRK_END)),
                ext_allocs=len(c.allocs), all_mallocs=c.all_malloc[0])


def chain_malloc(c):
    prev = c.vp.addr_hooks.get(H.MALLOC & ~1)
    c.all_malloc = [0]

    def on_malloc(v):
        c.all_malloc[0] += 1
        if prev:
            prev(v)

    c.vp.addr_hooks[H.MALLOC & ~1] = on_malloc


def audio(c):
    base = c.h.ui()
    rec = dict(
        ui=hex(base) if base else None,
        st=c.st(),
        lab=c.h.u8(H.OFF_LAB) if base else None,
        asrc=c.h.u8(H.OFF_ASRC) if base else None,
        lit=c.h.u8(OFF_LIT) if base else None,
        prev_valid=c.h.u8(138) if base else None,
        prev_valid_139=c.h.u8(139) if base else None,
        n_ev=c.h.u8(H.OFF_NEV) if base else None,
        wmode=wmode(c),
    )
    ap = c.vp.r32(base + H.OFF_AUDIO) if base else 0
    rec['audio'] = hex(ap) if ap else None
    if ap:
        rec['phase'] = GA.get(c.vp.mu.mem_read(ap + OFF_APHASE, 1)[0],
                              c.vp.mu.mem_read(ap + OFF_APHASE, 1)[0])
        rec['bound_src'] = c.vp.mu.mem_read(ap + OFF_ASRC_S, 1)[0]
        rec['bound_steps'] = c.vp.mu.mem_read(ap + OFF_ASTEPS, 1)[0]
        rec['magic'] = hex(c.vp.r32(ap))
    else:
        rec['phase'] = None
    return rec


def leave(c):
    before = heap(c)
    m0 = c.all_malloc[0]
    for _ in range(4):
        if wmode(c) != 7:
            break
        c.press(H.BTN_BACK, after_ms=180)
    c.s.run_ms(200)
    after = heap(c)
    return dict(before=before, after=after, mallocs=c.all_malloc[0] - m0,
                ext_allocs=after['ext_allocs'] - before['ext_allocs'], state=audio(c))


def arm(c, fixture='a2h_multi'):
    ok = c.open_audio_lab(16)
    cfg = c.configure(fixture)
    return ok and cfg


def snap_case(ctx, name):
    c = H.Case(ctx, name)
    chain_malloc(c)
    return c


def run_sl1(ctx):
    """Complete analysis, leave, reopen, generate again."""
    c = snap_case(ctx, 'SL1')
    note = 'authentic menu, Shift is not required; Click generates; Back leaves'
    arm(c, 'a2h_multi')
    st, ev, toasts = c.analyse()
    done = audio(c)
    left = leave(c)
    c.open_audio_lab()
    re = audio(c)
    st2, ev2, toasts2 = c.analyse()
    return dict(kind='authentic', note=note, after_analysis=done, leave=left, reopened=re,
                second_st=st2, second_events=len(ev2), first_events=len(ev),
                first_toasts=toasts[-4:], second_toasts=toasts2[-4:],
                same_events=ev2 == ev, same_object=done.get('ui') == re.get('ui'),
                consumed_without_new_run=not any('Analyzing' in str(t) for t in toasts2) and st2 == 'PREV')


def run_sl2(ctx):
    """Leave, synthetically shrink the pool frame count, reopen, generate."""
    c = snap_case(ctx, 'SL2')
    arm(c, 'a2h_multi')
    st, ev, _ = c.analyse()
    done = audio(c)
    leave(c)
    slot = ctx.slots['a2h_multi']
    c.vp.w32(slot['addr'] + 0x0C, slot['frames'] - 1)
    c.open_audio_lab()
    st2, ev2, toasts2 = c.analyse()
    c.vp.w32(slot['addr'] + 0x0C, slot['frames'])
    return dict(kind='synthetic_pool_metadata_while_closed', after_analysis=done,
                second_st=st2, first_events=len(ev), second_events=len(ev2),
                same_events=ev2 == ev, second_toasts=toasts2[-4:],
                phase_on_reopen_generate=audio(c)['phase'])


def run_sl3(ctx):
    """Stay open. Turn the sample parameter. Generate again."""
    c = snap_case(ctx, 'SL3')
    arm(c, 'a2h_multi')
    st, ev, _ = c.analyse()
    other = ctx.slots['a2e_rhy_clean']['slot']
    changed = c.set_param(H.OFF_ASRC, other)
    mid = audio(c)
    st2, ev2, toasts2 = c.analyse()
    return dict(kind='authentic_encoder', changed=changed, after_analysis_st=st,
                after_source_change=mid, second_st=st2, first_events=len(ev),
                second_events=len(ev2), same_events=ev2 == ev, second_toasts=toasts2[-4:])


def run_sl4(ctx):
    """Preview, then change one PCM word in place, then Apply. Synthetic content write."""
    c = snap_case(ctx, 'SL4')
    before = None
    arm(c, 'a2h_multi')
    st, ev, _ = c.analyse()
    slot = ctx.slots['a2h_multi']
    pcm = slot['chans'][0]
    old = c.vp.r32(pcm)
    c.vp.w32(pcm, old ^ 0x1111)
    n_alloc = len(c.allocs)
    toasts = c.press(H.BTN_BOT, after_ms=500)
    wrote = bool(c.apply_entries)
    c.vp.w32(pcm, old)
    return dict(kind='synthetic_inplace_pcm', analysis_st=st, events=len(ev),
                apply_toasts=toasts[-4:], apply_entries=len(c.apply_entries),
                ext_allocs_during_apply=len(c.allocs) - n_alloc, wrote=wrote,
                stale_toast='Stale preview' in toasts)


def run_sl5(ctx):
    return dict(kind='blocked', status='BLOCKED',
                reason='No verified native project-load gesture is wired in the emulator harness. '
                       'The session pointer is not keyed by project. A project switch that does not '
                       'pass the leave tick was not executed.')


def run_sl6(ctx):
    c = snap_case(ctx, 'SL6')
    arm(c, 'a2h_multi')
    c.pacer.update(k=50, last=-10 ** 9)
    c.press(H.BTN_CLICK, after_ms=80)
    mid = audio(c)
    left = leave(c)
    c.pacer['k'] = 0
    c.open_audio_lab()
    st2, ev2, toasts2 = c.analyse()
    return dict(kind='authentic', during_run=mid, leave=left, second_st=st2,
                second_events=len(ev2), second_toasts=toasts2[-4:],
                second_phase=audio(c)['phase'])


def run_sl7(ctx):
    c = snap_case(ctx, 'SL7')
    arm(c, 'a2h_multi')
    st, ev, _ = c.analyse()
    left = leave(c)
    c.open_audio_lab()
    re = audio(c)
    toasts = c.press(H.BTN_BOT, after_ms=400)
    return dict(kind='authentic', analysis_st=st, events=len(ev), leave_state=left['state'],
                reopened=re, apply_toasts=toasts[-4:],
                preview_survived=bool(re.get('prev_valid')))


def run_sl8(ctx):
    c = snap_case(ctx, 'SL8')
    arm(c, 'a2h_multi')
    st, ev, _ = c.analyse()
    other = ctx.slots['a2e_rhy_clean']['slot']
    c.set_param(H.OFF_ASRC, other)
    mid = audio(c)
    toasts = c.press(H.BTN_BOT, after_ms=400)
    return dict(kind='authentic_encoder', analysis_st=st, events=len(ev), after=mid,
                apply_toasts=toasts[-4:], wrote=bool(c.apply_entries))


def run_sl9(ctx):
    c = snap_case(ctx, 'SL9')
    arm(c, 'a2h_multi')
    st, ev, _ = c.analyse()
    c.toggle(H.MIDI_T, 4)
    toasts = c.press(H.BTN_BOT, after_ms=500)
    return dict(kind='authentic_pad_toggle', analysis_st=st, events=len(ev),
                apply_toasts=toasts[-3:], wrote=bool(c.apply_entries),
                stale='Stale preview' in toasts)


def run_sl10(ctx):
    c = snap_case(ctx, 'SL10')
    visits = []
    arm(c, 'a2h_multi')
    for i in range(3):
        st, ev, toasts = c.analyse()
        rec = dict(i=i, st=st, events=len(ev), toasts=toasts[-3:], state=audio(c))
        rec['leave'] = leave(c)['state']
        c.open_audio_lab()
        rec['reopened'] = audio(c)
        visits.append(rec)
    uis = [v['state'].get('ui') for v in visits]
    return dict(kind='authentic', visits=visits, same_ui=len(set(uis)) == 1)


def run_sl11(ctx):
    c = snap_case(ctx, 'SL11')
    arm(c, 'a2h_multi')
    c.configure(ctx.empty_slot)
    st, _, toasts = c.analyse()
    fail = audio(c)
    leave(c)
    c.open_audio_lab()
    c.configure('a2h_multi')
    st2, ev2, toasts2 = c.analyse()
    return dict(kind='authentic', fail_st=st, fail_toasts=toasts[-3:], fail_state=fail,
                retry_st=st2, retry_events=len(ev2), retry_toasts=toasts2[-3:])


def run_sl12(ctx):
    c = snap_case(ctx, 'SL12')
    arm(c, 'a2h_multi')
    c.press(H.BTN_CLICK, after_ms=15)
    during = audio(c)
    left = leave(c)
    c.open_audio_lab()
    re = audio(c)
    st2, ev2, toasts2 = c.analyse()
    return dict(kind='authentic_rapid', during=during, leave=left['state'], reopened=re,
                mallocs_on_leave=left['mallocs'], ext_on_leave=left['ext_allocs'],
                second_st=st2, second_events=len(ev2), second_toasts=toasts2[-3:])


def run_leave_done(ctx):
    """Hold GA_DONE with the synthetic track poke, then leave and generate.

    Frozen C2-A leaves that phase untouched, so the next Generate can consume it
    without a new analysis. The correction retires GA_DONE on the leave tick.
    """
    c = snap_case(ctx, 'SL_LEAVE_DONE')
    arm(c, 'a2h_multi')
    c.pacer.update(k=30, last=-10 ** 9)
    c.press(H.BTN_CLICK, after_ms=40)
    guard = 0
    poked = False
    while c.h.u8(H.OFF_ST) == 4 and guard < 2000:
        ap = c.vp.r32(c.h.ui() + H.OFF_AUDIO) if c.h.ui() else 0
        if ap:
            pos, limit = c.vp.r32(ap + 20), c.vp.r32(ap + 24)
            if limit and pos + 2048 >= limit and not poked:
                c.h.poke(H.OFF_TRACK, bytes([0]))
                poked = True
        c.s.run_ms(20)
        guard += 1
    c.pacer['k'] = 0
    c.s.run_ms(200)
    held = audio(c)
    c.h.poke(H.OFF_TRACK, bytes([H.MIDI_T]))
    left = leave(c)
    c.open_audio_lab()
    re = audio(c)
    st2, ev2, toasts2 = c.analyse()
    return dict(kind='synthetic_hold_then_authentic_leave', poked=poked, held=held,
                leave_phase=left['state'].get('phase'), leave_ext=left['ext_allocs'],
                leave_mallocs=left['mallocs'], reopened=re, second_st=st2,
                second_events=len(ev2), second_toasts=toasts2[-4:],
                consumed_without_analyzing=not any('Analyzing' in str(t) for t in toasts2) and st2 == 'PREV')


def run_unconsumed(ctx):
    """Synthetic: point the track at a sample track just as analysis finishes.

    do_generate then returns before generate_audio, which is the path that can
    leave phase at GA_DONE. The following Click is an authentic Generate.
    """
    c = snap_case(ctx, 'SL_UNCONSUMED')
    arm(c, 'a2h_multi')
    c.pacer.update(k=30, last=-10 ** 9)
    c.press(H.BTN_CLICK, after_ms=40)
    guard = 0
    poked = False
    while c.h.u8(H.OFF_ST) == 4 and guard < 2000:
        ap = c.vp.r32(c.h.ui() + H.OFF_AUDIO) if c.h.ui() else 0
        if ap:
            pos, limit = c.vp.r32(ap + 20), c.vp.r32(ap + 24)
            if limit and pos + 2048 >= limit and not poked:
                c.h.poke(H.OFF_TRACK, bytes([0]))
                poked = True
        c.s.run_ms(20)
        guard += 1
    c.pacer['k'] = 0
    c.s.run_ms(200)
    held = audio(c)
    c.h.poke(H.OFF_TRACK, bytes([H.MIDI_T]))
    st2, ev2, toasts2 = c.analyse()
    return dict(kind='synthetic_track_poke_then_authentic_generate', poked=poked,
                held=held, second_st=st2, second_events=len(ev2), second_toasts=toasts2[-4:],
                consumed_without_analyzing=not any('Analyzing' in str(t) for t in toasts2) and st2 == 'PREV')


SCENARIOS = [
    ('SL1', run_sl1), ('SL2', run_sl2), ('SL3', run_sl3), ('SL4', run_sl4),
    ('SL5', run_sl5), ('SL6', run_sl6), ('SL7', run_sl7), ('SL8', run_sl8),
    ('SL9', run_sl9), ('SL10', run_sl10), ('SL11', run_sl11),     ('SL12', run_sl12),
    ('SL_UNCONSUMED', run_unconsumed),
    ('SL_LEAVE_DONE', run_leave_done),
]


def setup(ppf, g6d):
    import re
    import struct
    work = os.environ.setdefault('VPLAY_DIR', '/tmp/a2h-vplay')
    os.makedirs(work, exist_ok=True)
    ctx = H.Ctx()
    ctx.ppf = ppf
    ctx.log = lambda msg: print(msg, flush=True)
    ctx.syms = {}
    for line in open(os.path.join(g6d, 'cfw', 'targets', 'playplus-1.3.0', 'symbols.ld')):
        m = re.match(r'\s*(\w+)\s*=\s*(0x[0-9a-fA-F]+)\s*;', line)
        if m:
            ctx.syms[m.group(1)] = int(m.group(2), 16)
    map_path = os.path.join(os.path.dirname(os.path.abspath(ppf)), 'link.map')
    for line in open(map_path):
        p = line.split()
        if len(p) >= 2 and p[0].startswith('0x'):
            ctx.syms[p[-1]] = int(p[0], 16)
    ctx.fx = {}
    for d_ in (os.path.join(ROOT, 'research', 'audio_lab_a2e', 'fixtures'), '/tmp/a2h-fixtures'):
        for line in open(os.path.join(d_, 'manifest.txt')):
            if not line.startswith('#'):
                n, ch, fr, _, _ = line.split()
                ctx.fx[n] = dict(ch=int(ch), frames=int(fr))
    ctx.import_snap = os.path.join(work, os.path.basename(ppf) + '.a2h.imported.snap')
    if not os.path.exists(ctx.import_snap):
        raise SystemExit('missing import snapshot ' + ctx.import_snap)
    probe = H.Case(ctx, 'probe')
    ctx.slots = {}
    for i in range(H.SLOTS):
        en = probe.entry(i)
        if en['frames'] and en['chans']:
            for n in H.FIXTURES:
                if en['name'].lower().startswith(n) and n not in ctx.slots:
                    ctx.slots[n] = dict(en, slot=i)
    vp = probe.vp
    proj = vp.r32(vp.profile['app'] + H.APP_PATMGR)
    ctx.tempo = struct.unpack('<f', bytes(vp.mu.mem_read(proj + H.PROJ_TEMPO, 4)))[0]
    ctx.empty_slot = next(i for i in range(H.SLOTS) if not probe.entry(i)['frames'])
    del probe
    return ctx


def main():
    import argparse
    import hashlib
    ap = argparse.ArgumentParser()
    ap.add_argument('ppf')
    ap.add_argument('--out', required=True)
    ap.add_argument('--only', default='')
    ap.add_argument('--g6d', default='/tmp/freeplay-g6d')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    ctx = setup(a.ppf, a.g6d)
    print('slots', [(n, v['slot']) for n, v in ctx.slots.items()], 'empty', ctx.empty_slot, flush=True)
    only = [x for x in a.only.split(',') if x]
    summary = dict(ppf=a.ppf, ppf_sha256=hashlib.sha256(open(a.ppf, 'rb').read()).hexdigest(),
                   scenarios={})
    for name, fn in SCENARIOS:
        if only and name not in only:
            continue
        print('====', name, flush=True)
        try:
            rec = fn(ctx)
            rec['status'] = rec.get('status', 'RAN')
        except Exception:
            rec = dict(status='ERROR', trace=traceback.format_exc()[-2000:])
        summary['scenarios'][name] = rec
        print(name, rec.get('status'), {k: rec[k] for k in rec if k in (
            'second_st', 'same_events', 'consumed_without_new_run', 'preview_survived',
            'stale', 'stale_toast', 'wrote', 'fail_st', 'retry_st', 'reason')}, flush=True)
        json.dump(rec, open(os.path.join(a.out, name + '.json'), 'w'), indent=1, default=str)
    summary['elapsed_s'] = round(time.time() - t0, 1)
    json.dump(summary, open(os.path.join(a.out, 'summary.json'), 'w'), indent=1, default=str)
    print('wrote', a.out, summary['elapsed_s'], flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
