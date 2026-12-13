#!/usr/bin/env python3
"""A2J-A2 source-integrity scenarios on the A2J-A image.

Authentic gestures use the stock menu, Genesis buttons, and the encoder.
Harness RAM writes are labeled synthetic. No production timing change.

usage: a2ja2_source.py PPF --out DIR [--only SI10]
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
    os.path.join(ROOT, 'research', 'audio_lab_a2ja', 'tools'),
    os.path.join(ROOT, 'research', 'audio_lab_a2i', 'tools'),
]
import a2ja_lifecycle as L  # noqa: E402
import a2i_native_apply_vdev as H  # noqa: E402

ENT_RATE = 0x10


def hold_done(c):
    """Pace analysis and point the track away just before completion.

    do_generate then returns before generate_audio, leaving phase GA_DONE.
    The track poke is synthetic. The following reads are of the session phase.
    """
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
    return poked, L.audio(c)


def entry_bytes(c, slot):
    addr = c.ctx.slots['a2h_multi']['addr'] if slot == 'a2h_multi' else c.ctx.slots[slot]['addr']
    return bytes(c.vp.mu.mem_read(addr, 0x38))


def run_si1(ctx):
    """Same slot, synthetic frame-count change, while a finished analysis is held."""
    c = L.snap_case(ctx, 'SI1')
    L.arm(c, 'a2h_multi')
    poked, held = hold_done(c)
    slot = ctx.slots['a2h_multi']
    c.vp.w32(slot['addr'] + 0x0C, slot['frames'] - 1)
    c.h.poke(H.OFF_TRACK, bytes([H.MIDI_T]))
    st, ev, toasts = c.analyse()
    c.vp.w32(slot['addr'] + 0x0C, slot['frames'])
    return dict(kind='synthetic_pool_frame_count', poked=poked, held_phase=held.get('phase'),
                second_st=st, second_events=len(ev), second_toasts=toasts[-4:],
                consumed_without_analyzing=not any('Analyzing' in str(t) for t in toasts) and st == 'PREV')


def run_si2(ctx):
    """In-place PCM edit while GA_DONE is held, then Generate. Synthetic."""
    c = L.snap_case(ctx, 'SI2')
    L.arm(c, 'a2h_multi')
    poked, held = hold_done(c)
    pcm = ctx.slots['a2h_multi']['chans'][0]
    old = c.vp.r32(pcm)
    c.vp.w32(pcm, old ^ 0x1111)
    c.h.poke(H.OFF_TRACK, bytes([H.MIDI_T]))
    st, ev, toasts = c.analyse()
    c.vp.w32(pcm, old)
    return dict(kind='synthetic_inplace_pcm_before_consume', poked=poked, held_phase=held.get('phase'),
                second_st=st, second_events=len(ev), second_toasts=toasts[-4:],
                consumed_without_analyzing=not any('Analyzing' in str(t) for t in toasts) and st == 'PREV')


def run_si3(ctx):
    """Preview, then one PCM word, then Apply. Synthetic content write."""
    c = L.snap_case(ctx, 'SI3')
    L.arm(c, 'a2h_multi')
    st, ev, _ = c.analyse()
    pcm = ctx.slots['a2h_multi']['chans'][0]
    old = c.vp.r32(pcm)
    c.vp.w32(pcm, old ^ 0x1111)
    toasts = c.press(H.BTN_BOT, after_ms=500)
    wrote = bool(c.apply_entries)
    c.vp.w32(pcm, old)
    return dict(kind='synthetic_inplace_pcm_after_preview', analysis_st=st, events=len(ev),
                apply_toasts=toasts[-4:], wrote=wrote, stale_toast='Stale preview' in toasts)


def run_si4(ctx):
    """Same pool tuple, different PCM. This is the ABA shape, produced synthetically.

    Authentic Delete-Unused reimport is the A2J-A identity_aba case, reported separately.
    """
    c = L.snap_case(ctx, 'SI4')
    L.arm(c, 'a2h_multi')
    st, ev, _ = c.analyse()
    before = L.audio(c)
    slot = ctx.slots['a2h_multi']
    pcm = slot['chans'][0]
    old = c.vp.r32(pcm)
    c.vp.w32(pcm, old ^ 0x2222)
    matched = bool(c.vp.r32(pcm) != old)
    # tuple the firmware compares: channel pointers, count, frames. Unchanged by the word write.
    tup = (slot['chans'][0], slot.get('channels') or len(slot['chans']), slot['frames'])
    toasts = c.press(H.BTN_BOT, after_ms=500)
    c.vp.w32(pcm, old)
    return dict(kind='synthetic_same_tuple_different_pcm', analysis_st=st, events=len(ev),
                phase_before_apply=before.get('phase'), tuple=tup, word_changed=matched,
                wrote=bool(c.apply_entries), stale_toast='Stale preview' in toasts,
                apply_toasts=toasts[-4:])


def run_si5(ctx):
    return dict(kind='blocked', status='BLOCKED',
                reason='No verified project-load call is wired in the emulator. '
                       'Menu > File > Delete Project does not touch /workspace, the open project. '
                       'flows.py can load samples into the open project and cannot replace it. '
                       'A project switch that skips the Genesis leave tick was not executed.')


def run_si6(ctx):
    """Synthetic sample-rate poke. The consume path compares step_frames; Apply does not."""
    c = L.snap_case(ctx, 'SI6')
    L.arm(c, 'a2h_multi')
    poked, held = hold_done(c)
    slot = ctx.slots['a2h_multi']
    raw = bytes(c.vp.mu.mem_read(slot['addr'] + ENT_RATE, 4))
    # Flip the exponent-adjacent byte so the float changes and stays finite.
    mutated = bytes([raw[0] ^ 0x01, raw[1], raw[2], raw[3]])
    c.vp.mu.mem_write(slot['addr'] + ENT_RATE, mutated)
    c.h.poke(H.OFF_TRACK, bytes([H.MIDI_T]))
    st, ev, toasts = c.analyse()
    consume = dict(st=st, events=len(ev), toasts=toasts[-4:],
                   consumed_without_analyzing=not any('Analyzing' in str(t) for t in toasts) and st == 'PREV')
    # Fresh preview, then the same rate poke, then Apply.
    c.vp.mu.mem_write(slot['addr'] + ENT_RATE, raw)
    st2, ev2, _ = c.analyse()
    c.vp.mu.mem_write(slot['addr'] + ENT_RATE, mutated)
    apply_toasts = c.press(H.BTN_BOT, after_ms=500)
    wrote = bool(c.apply_entries)
    c.vp.mu.mem_write(slot['addr'] + ENT_RATE, raw)
    return dict(kind='synthetic_rate_metadata', poked=poked, held_phase=held.get('phase'),
                consume=consume, preview_st=st2, preview_events=len(ev2),
                apply_toasts=apply_toasts[-4:], wrote=wrote,
                stale_toast='Stale preview' in apply_toasts)


def run_si7(ctx):
    return dict(kind='blocked', status='BLOCKED',
                reason='fw_undo_push records a sequencer edit, not sample PCM. '
                       'No verified sample-content undo or redo notification exists in the CFW surface. '
                       'A PCM undo was not executed.')


def run_si8(ctx):
    """Authentic encoder source change between preview and Apply, then a synthetic PCM change."""
    c = L.snap_case(ctx, 'SI8')
    L.arm(c, 'a2h_multi')
    st, ev, _ = c.analyse()
    other = ctx.slots['a2e_rhy_clean']['slot']
    c.set_param(H.OFF_ASRC, other)
    mid = L.audio(c)
    toasts = c.press(H.BTN_BOT, after_ms=400)
    enc = dict(wrote=bool(c.apply_entries), toasts=toasts[-4:], after=mid)
    c2 = L.snap_case(ctx, 'SI8b')
    L.arm(c2, 'a2h_multi')
    st2, ev2, _ = c2.analyse()
    pcm = ctx.slots['a2h_multi']['chans'][0]
    old = c2.vp.r32(pcm)
    c2.vp.w32(pcm, old ^ 0x1111)
    toasts2 = c2.press(H.BTN_BOT, after_ms=400)
    c2.vp.w32(pcm, old)
    return dict(kind='authentic_encoder_then_synthetic_pcm',
                encoder=dict(analysis_st=st, events=len(ev), **{k: enc[k] for k in ('wrote', 'toasts')},
                             phase=mid.get('phase'), st_after=mid.get('st'), n_ev=mid.get('n_ev')),
                pcm=dict(analysis_st=st2, events=len(ev2), wrote=bool(c2.apply_entries),
                         stale='Stale preview' in toasts2, toasts=toasts2[-4:]))


def run_si9(ctx):
    """Rapid Click then leave. Records whether GA_RUN was visible."""
    c = L.snap_case(ctx, 'SI9')
    L.arm(c, 'a2h_multi')
    c.press(H.BTN_CLICK, after_ms=15)
    during = L.audio(c)
    left = L.leave(c)
    c.open_audio_lab()
    re = L.audio(c)
    st2, ev2, toasts2 = c.analyse()
    return dict(kind='authentic_rapid', during_phase=during.get('phase'), during_st=during.get('st'),
                saw_run=during.get('phase') == 'RUN', leave_phase=left['state'].get('phase'),
                leave_ext=left['ext_allocs'], leave_mallocs=left['mallocs'],
                reopened_phase=re.get('phase'), second_st=st2, second_events=len(ev2),
                second_toasts=toasts2[-3:])


def run_si10(ctx):
    """Exit only after the session is observed in GA_RUN."""
    c = L.snap_case(ctx, 'SI10')
    L.arm(c, 'a2h_multi')
    order = []
    c.pacer.update(k=80, last=-10 ** 9)
    c.press(H.BTN_CLICK, after_ms=30)
    seen = None
    for _ in range(40):
        cur = L.audio(c)
        if cur.get('phase') == 'RUN' and cur.get('st') == 'RUN':
            seen = cur
            break
        c.s.run_ms(20)
    order.append(dict(event='observed_before_back', state=seen or L.audio(c)))
    if not seen:
        return dict(kind='authentic_back_while_run', status='NOT_TESTED', order=order,
                    reason='GA_RUN was not observed before Back')
    t1 = c.press(H.BTN_BACK, after_ms=180)
    after_back = L.audio(c)
    order.append(dict(event='back_while_run', toasts=t1[-3:], state=after_back))
    left = L.leave(c)
    order.append(dict(event='leave_after_cancel', state=left['state'],
                      ext=left['ext_allocs'], mallocs=left['mallocs'],
                      sbrk_before=left['before']['sbrk_end'], sbrk_after=left['after']['sbrk_end']))
    c.pacer['k'] = 0
    c.open_audio_lab()
    re = L.audio(c)
    order.append(dict(event='reopen', state=re))
    st2, ev2, toasts2 = c.analyse()
    order.append(dict(event='generate_after', st=st2, events=len(ev2), toasts=toasts2[-4:]))
    return dict(kind='authentic_back_while_run', saw_run=True, order=order,
                leave_ext=left['ext_allocs'], leave_mallocs=left['mallocs'],
                second_st=st2, second_events=len(ev2),
                cancelled_on_back=after_back.get('phase') == 'CANCELLED' and after_back.get('wmode') == 7)


def run_si11(ctx):
    """Same-visit reuse of a still-bound GA_DONE. Synthetic hold, authentic Generate."""
    c = L.snap_case(ctx, 'SI11')
    L.arm(c, 'a2h_multi')
    poked, held = hold_done(c)
    c.h.poke(H.OFF_TRACK, bytes([H.MIDI_T]))
    st, ev, toasts = c.analyse()
    return dict(kind='synthetic_hold_then_authentic_generate', poked=poked, held_phase=held.get('phase'),
                second_st=st, second_events=len(ev), second_toasts=toasts[-4:],
                consumed_without_analyzing=not any('Analyzing' in str(t) for t in toasts) and st == 'PREV')


def run_si12(ctx):
    """Positive control: fresh analysis, preview, Apply, no source poke."""
    c = L.snap_case(ctx, 'SI12')
    L.arm(c, 'a2h_multi')
    st, ev, toasts = c.analyse()
    n0 = len(c.allocs)
    apply_toasts = c.press(H.BTN_BOT, after_ms=500)
    return dict(kind='authentic', analysis_st=st, events=len(ev), gen_toasts=toasts[-4:],
                wrote=bool(c.apply_entries), apply_entries=len(c.apply_entries),
                apply_toasts=apply_toasts[-4:], ext_allocs_during_apply=len(c.allocs) - n0,
                stale_toast='Stale preview' in apply_toasts)


SCENARIOS = [
    ('SI1', run_si1), ('SI2', run_si2), ('SI3', run_si3), ('SI4', run_si4),
    ('SI5', run_si5), ('SI6', run_si6), ('SI7', run_si7), ('SI8', run_si8),
    ('SI9', run_si9), ('SI10', run_si10), ('SI11', run_si11), ('SI12', run_si12),
]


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
    ctx = L.setup(a.ppf, a.g6d)
    probe = H.Case(ctx, 'entry')
    raw = entry_bytes(probe, 'a2h_multi')
    entry = dict(hex=raw.hex(),
                 ch_begin=hex(int.from_bytes(raw[0:4], 'little')),
                 ch_end=hex(int.from_bytes(raw[4:8], 'little')),
                 word8=hex(int.from_bytes(raw[8:12], 'little')),
                 frames=int.from_bytes(raw[12:16], 'little'),
                 name=raw[0x14:].split(b'\x00', 1)[0].decode('latin1', 'replace'))
    del probe
    print('entry', entry, flush=True)
    only = [x for x in a.only.split(',') if x]
    summary = dict(ppf=a.ppf, ppf_sha256=hashlib.sha256(open(a.ppf, 'rb').read()).hexdigest(),
                   pool_entry=entry, scenarios={})
    t0 = time.time()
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
            'second_st', 'wrote', 'stale_toast', 'consumed_without_analyzing', 'saw_run',
            'cancelled_on_back', 'held_phase', 'reason')}, flush=True)
        json.dump(rec, open(os.path.join(a.out, name + '.json'), 'w'), indent=1, default=str)
    summary['elapsed_s'] = round(time.time() - t0, 1)
    json.dump(summary, open(os.path.join(a.out, 'summary.json'), 'w'), indent=1, default=str)
    print('wrote', a.out, summary['elapsed_s'], flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
