"""A2H native Apply cases (see a2h_native_apply_vdev.py). Each function gets a fresh disposable project."""
import json
import os

from a2h_native_apply_vdev import (BTN_BACK, BTN_BOT, BTN_CLICK, BTN_TOP, FAIL_AFTER_CHORD, FAIL_AFTER_FIRST_WRITE,
                                   FAIL_DURING_RESTORE, FAIL_MID_EDIT, FAIL_PAGE_EDGE, LAB_AUDIO, MIDI_T,
                                   OFF_APPLIED, OFF_ASRC, OFF_AUDIO, OFF_DIAG, OFF_LAB, OFF_NEV, OFF_PAGE, OFF_RECOVERY,
                                   OFF_ROOT, OFF_TRACK, P_NOTE, STEP_VT_SET_PARAM)

APPLY_PARAMS = {6, 0, 1, 10}


def applied_toast(n, track=MIDI_T):
    return f'Applied {n} t{(track + 1) // 10 % 10}{(track + 1) % 10}'


def dump(out, name, obj):
    d = os.path.join(out, 'snapshots')
    os.makedirs(d, exist_ok=True)
    json.dump(obj, open(os.path.join(d, name + '.json'), 'w'), indent=0, default=str)


def audit_ok(c, phases, region, extra_tracks=()):
    """Writes made during the given phases: destination track only, inside the Apply region, only the
    note / velocity / duration / chord fields (set, or chord clear-lock), toggles only there."""
    ws = [w for w in c.audit if w[0] in phases]
    r0, r1 = region
    bad = [w for w in ws if w[2] not in (MIDI_T,) + tuple(extra_tracks) or not (r0 <= w[3] <= r1)
           or (w[1] in ('set', 'clear_lock') and w[4] not in APPLY_PARAMS)]
    params = sorted({w[4] for w in ws if w[1] == 'set'})
    return not bad, dict(writes=len(ws), toggles=sum(w[1] == 'toggle' for w in ws), params=params,
                         outside=bad[:6])


def baseline(c, length, unrelated=True, prefill=None):
    ok = c.open_audio_lab(length)
    c.check('Genesis open on the Audio lab, destination MIDI track 9 (index 8)',
            ok and c.h.u8(OFF_TRACK) == MIDI_T, (c.h.base, c.h.u8(OFF_LAB), c.h.u8(OFF_TRACK)))
    if unrelated:
        c.unrelated()
    if prefill:
        prefill(c)
    return c.snapshot(), c.track_lengths(), c.pcm_hash()


def apply_flow(c, rec, out, fixture, length, cfg=None, policy='empty', unrelated=True, prefill=None,
               shots=None, page_check=False):
    """Select source -> configure -> analyse -> preview -> confirm Apply -> native write -> readback."""
    cfg = cfg or {}
    before, lens0, pcm0 = baseline(c, length, unrelated, prefill)
    c.phase = 'configure'
    c.check(f'configure: Sample = {fixture}, Phrase {length}, {cfg}', c.configure(fixture, length=length, **cfg),
            {k: c.h.u8(o) for k, o in (('asrc', OFF_ASRC), ('root', OFF_ROOT))})
    c.phase = 'analysis'
    st, ev, toasts = c.analyse()
    ref = c.reference_events(fixture)
    c.check('analysis -> preview equal to the S1 engine reference (tick, note, velocity, duration)',
            st == 'PREV' and ev == ref and len(ev) > 0, f'{st}, {len(ev)} events, steps {[e[0] // 480 for e in ev]}')
    prev = c.snapshot()
    c.check('preview: zero pattern changes (all 16 tracks x 64 steps), no Apply entry, no native edit',
            prev == before and not c.apply_entries and not c.edit_labels and not c.writes('configure')
            and not c.writes('analysis'), f'apply entries {len(c.apply_entries)}, edits {c.edit_labels}')
    if page_check and length > 16:
        c.phase = 'navigate'
        c.h.turns(1)
        pg = c.h.u8(OFF_PAGE)
        c.h.turns(-1)
        c.check('preview paging (encoder) reaches page 1 with zero changes', pg == 1 and c.snapshot(range(16)) == before
                and not c.writes('navigate'), pg)
    if shots:
        c.h.shot(os.path.join(out, f'{shots}_preview.png'))
    c.phase = 'apply'
    t = c.press(BTN_BOT, after_ms=700)
    if policy == 'replace':
        mid = c.snapshot()
        c.check('first Bottom on an occupied region: "Replace? Apply again", CONFIRM, zero changes, no write',
                'Replace? Apply again' in t and c.st() == 'CONFIRM' and mid == before and not c.writes('apply')
                and len(c.apply_entries) == 1, (t[-4:], c.st()))
        if shots:
            c.h.shot(os.path.join(out, f'{shots}_confirm.png'))
        c.phase = 'confirm'
        t = c.press(BTN_BOT, after_ms=700)
    after = c.snapshot()
    n = len(ev)
    c.check(f'confirmed Apply: toast "{applied_toast(n)}", state CFG, applied flag set',
            applied_toast(n) in t and c.st() == 'CFG' and c.h.u8(OFF_APPLIED) == 1, t[-4:])
    if shots:
        c.h.shot(os.path.join(out, f'{shots}_applied.png'))
    exp, region = c.oracle(before[MIDI_T], ev, policy)
    bad = c.compare(after[MIDI_T], exp)
    c.check(f'native readback of the destination equals the oracle ({policy}; region {region[0]}..{region[1]}; '
            f'{n} events; note, velocity, quantized step, native duration, chord None)', not bad, bad[:6])
    others = [t_ for t_ in range(16) if t_ != MIDI_T and after[t_] != before[t_]]
    c.check('unrelated tracks unchanged (15 tracks x 64 steps, all fields)', not others, others)
    outside = [i for i in range(64) if not (region[0] <= i <= region[1]) and after[MIDI_T][i] != before[MIDI_T][i]]
    c.check('destination steps outside the region unchanged (all fields)', not outside, outside)
    c.check('track lengths and source PCM unchanged', c.track_lengths() == lens0 and c.pcm_hash() == pcm0)
    phases = ('apply', 'confirm')
    ok, info = audit_ok(c, phases, region)
    c.check('write audit: only the destination track, only inside the region, only note/velocity/duration/chord',
            ok, info)
    native_entries = [e for e in c.apply_entries if e['phase'] in phases]
    c.check('native writer entered through the production Apply path (genesis_midi_apply_ex), one undo edit "Genesis"',
            len(native_entries) == (2 if policy == 'replace' else 1) and native_entries[-1]['track'] == MIDI_T
            and native_entries[-1]['n'] == n and [x[1] for x in c.edit_labels] == ['Genesis'],
            (native_entries, c.edit_labels))
    c.check('no Audio lab allocation outside the analysis; any allocation in thread mode',
            all(ip == 0 for _, ip in c.allocs) and len(c.allocs) <= 1, c.allocs)
    rec.update(fixture=fixture, length=length, cfg=cfg, policy=policy, events=ev, reference=ref, region=region,
               before=before[MIDI_T], after=after[MIDI_T], oracle=exp, mismatches=bad)
    dump(out, f'{c.name}_all_tracks', dict(before=before, after=after))
    return before, after, ev


# ---- §6 / §7: native Apply and pattern lengths -----------------------------------------------------
def l16_edges(c, rec, out):
    apply_flow(c, rec, out, 'a2h_edges', 16, shots='l16')
    rec['midi'] = m = c.capture_playback()
    c.check('playback model (opt-in LPUART4 completion, firmware handler): sequencer starts; the firmware emits '
            'transport CC 123 on 16 channels; no MIDI-track note message is dispatched in the vdev',
            m['played'] and m['stopped'] and m['messages'] and all(x[0] & 0xF0 == 0xB0 and x[1] == 0x7B for x in m['messages'])
            and not m['note_messages'], dict(wmode=m['wmode_after_back'], played=m['played'], bytes=m['uart_bytes'], messages=len(m['messages']),
                                             notes=len(m['note_messages']), usb_calls=m['usb_midi_tx_calls']))


def l32_edges(c, rec, out):
    apply_flow(c, rec, out, 'a2h_edges', 32, cfg=dict(root=48, vmin=105, vmax=120, gate=50), shots='l32',
               page_check=True)


def l64_edges(c, rec, out):
    apply_flow(c, rec, out, 'a2h_edges', 64, shots='l64', page_check=True)


def l64_dense_max(c, rec, out):
    _, after, ev = apply_flow(c, rec, out, 'a2h_dense', 64, shots='l64_dense')
    c.check('maximum event count: 64 events written, every one of the 64 steps on', len(ev) == 64
            and all(s[0] == 1 for s in after[MIDI_T]), len(ev))


def l16_multi(c, rec, out):
    apply_flow(c, rec, out, 'a2h_multi', 16)
    steps = [e[0] // 480 for e in rec['events']]
    c.check('several transients inside one step quantize to one event per step (one native note each)',
            len(steps) == len(set(steps)), steps)


def l16_long_capacity(c, rec, out):
    apply_flow(c, rec, out, 'a2h_long', 16)
    c.check('source longer than the destination: analysis is limited to the 16-step phrase; nothing beyond step 15',
            all(e[0] // 480 < 16 for e in rec['events']), [e[0] // 480 for e in rec['events']])


def l64_long_capacity(c, rec, out):
    apply_flow(c, rec, out, 'a2h_long', 64)
    c.check('64-step destination: transients at steps 64 and 70 (beyond the pattern) produce no event',
            [e[0] // 480 for e in rec['events']] == [0, 40, 63], [e[0] // 480 for e in rec['events']])


def empty_result(c, rec, out):
    before, _, _ = baseline(c, 16)
    c.phase = 'configure'
    c.configure('a2e_imp_mono')
    c.phase = 'analysis'
    st, ev, toasts = c.analyse()
    c.phase = 'apply'
    t = c.press(BTN_BOT, after_ms=400)
    c.check('empty transcription: "No onsets", error state; Bottom does nothing; zero changes, no Apply entry',
            st == 'ERR' and 'No onsets' in toasts and c.snapshot() == before and not c.apply_entries
            and not c.writes('apply'), (st, toasts[-3:], t[-3:]))


# ---- §8 edit policies ---------------------------------------------------------------------------------
def occupied(c):
    """a2h_multi events land on steps 2, 6, 10, 13 (region 2..13)."""
    c.prefill(MIDI_T, 2, 70, 90, 30, chord=3)    # conflicting note on an event step, with a chord lock
    c.prefill(MIDI_T, 4, 72, 80, 120)            # existing note inside the region, not an event step
    c.latent_chord(MIDI_T, 8, 5)                 # off step with a latent chord id inside the region
    for i, n in ((0, 50), (1, 51), (14, 52), (15, 53)):
        c.prefill(MIDI_T, i, n, 64, 60)          # notes outside the region


def policy_replace(c, rec, out):
    apply_flow(c, rec, out, 'a2h_multi', 16, policy='replace', prefill=occupied, shots='replace')


def policy_cancel_repeat(c, rec, out):
    before, _, _ = baseline(c, 16, prefill=lambda c_: c_.prefill(MIDI_T, 6, 77, 70, 60))
    c.phase = 'configure'
    c.configure('a2h_multi')
    c.phase = 'analysis'
    st, ev, _ = c.analyse()
    c.phase = 'apply'
    t1 = c.press(BTN_BOT, after_ms=500)
    t2 = c.press(BTN_BACK, after_ms=400)
    c.check('cancelled confirmation: Bottom -> "Replace? Apply again", Back -> "Replace cancelled", state PREV; '
            'zero changes, no write',
            'Replace? Apply again' in t1 and 'Replace cancelled' in t2 and c.st() == 'PREV'
            and c.snapshot() == before and not c.writes('apply'), (t1[-2:], t2[-2:], c.st()))
    t3 = c.press(BTN_BOT, after_ms=500)
    c.phase = 'confirm'
    n0 = len(c.apply_entries)
    t4 = c.press(BTN_BOT, hold_ms=30, after_ms=20)
    t5 = c.press(BTN_BOT, hold_ms=30, after_ms=600)
    after1 = c.snapshot()
    exp, region = c.oracle(before[MIDI_T], ev, 'replace')
    c.check('repeated confirmation (two Bottom presses 50 ms apart): exactly one replace, then "Generate first"',
            'Replace? Apply again' in t3 and len(c.apply_entries) - n0 == 1 and applied_toast(len(ev)) in t4 + t5
            and 'Generate first' in t5 and not c.compare(after1[MIDI_T], exp), (t4[-2:], t5[-2:]))
    c.phase = 'repeat'
    t6 = c.press(BTN_BOT, after_ms=400)
    c.check('Bottom after a completed Apply: "Generate first", zero changes, no Apply entry',
            'Generate first' in t6 and c.snapshot() == after1 and not c.writes('repeat'), t6[-2:])
    st2, ev2, _ = c.analyse()
    t7 = c.press(BTN_BOT, after_ms=500)
    t8 = c.press(BTN_BOT, after_ms=600)
    after2 = c.snapshot()
    c.check('repeated Apply of the same analysis over its own notes: replace confirmation, identical pattern',
            ev2 == ev and 'Replace? Apply again' in t7 and applied_toast(len(ev)) in t8 and after2 == after1,
            (t7[-2:], t8[-2:]))
    rec.update(before=before[MIDI_T], after_first=after1[MIDI_T], after_repeat=after2[MIDI_T], events=ev)


def bounce_empty(c, rec, out):
    before, _, _ = baseline(c, 16)
    c.phase = 'configure'
    c.configure('a2h_multi')
    c.phase = 'analysis'
    st, ev, _ = c.analyse()
    c.phase = 'apply'
    t1 = c.press(BTN_BOT, hold_ms=30, after_ms=20)
    t2 = c.press(BTN_BOT, hold_ms=30, after_ms=600)
    exp, _ = c.oracle(before[MIDI_T], ev, 'empty')
    c.check('input bounce on an empty region (two Bottom presses 50 ms apart): one Apply, then "Generate first"',
            len(c.apply_entries) == 1 and applied_toast(len(ev)) in t1 + t2 and 'Generate first' in t2
            and not c.compare(c.snapshot()[MIDI_T], exp), (t1[-2:], t2[-2:], len(c.apply_entries)))


def failed_analysis(c, rec, out):
    before, _, _ = baseline(c, 16)
    tgt = c.ctx.slots['a2h_multi']
    c.phase = 'configure'
    c.configure('a2h_multi')
    c.phase = 'analysis'
    c.pacer.update(k=60, last=-10 ** 9)
    m = c.h.mark()
    c.press(BTN_CLICK, after_ms=200)
    was = c.st()
    c.vp.w32(tgt['addr'] + 0xc, tgt['frames'] - 1)
    c.s.run_ms(200)
    c.vp.w32(tgt['addr'] + 0xc, tgt['frames'])
    c.pacer['k'] = 0
    toasts = c.h.since(m)
    c.phase = 'apply'
    t = c.press(BTN_BOT, after_ms=400)
    c.check('source invalidated during analysis: "Sample changed", error; Bottom does nothing; zero changes',
            was == 'RUN' and c.st() == 'ERR' and 'Sample changed' in toasts and c.snapshot() == before
            and not c.apply_entries, (was, c.st(), t[-2:]))
    c.press(BTN_BACK, after_ms=300)
    c.phase = 'configure'
    c.configure(c.ctx.empty_slot)
    c.phase = 'analysis'
    st, _, toasts = c.analyse()
    c.phase = 'apply'
    c.press(BTN_BOT, after_ms=400)
    c.check('read failure (empty pool slot): "No sample"; Bottom does nothing; zero changes',
            st == 'ERR' and 'No sample' in toasts and c.snapshot() == before and not c.apply_entries, (st, toasts[-2:]))


def invalid_destination(c, rec, out):
    before, _, _ = baseline(c, 16)
    c.phase = 'configure'
    c.configure('a2h_multi', track=0)
    c.phase = 'analysis'
    st, ev, toasts = c.analyse()
    c.phase = 'apply'
    t = c.press(BTN_BOT, after_ms=400)
    c.check('invalid destination (sample track 1): "Need MIDI track" before analysis; Bottom does nothing; zero changes',
            'Need MIDI track' in toasts and c.st() != 'PREV' and c.snapshot() == before and not c.apply_entries,
            (st, toasts[-3:], t[-2:]))
    c.phase = 'configure'
    c.press(BTN_BACK, after_ms=300)
    c.configure(track=MIDI_T)
    c.phase = 'analysis'
    st, ev, _ = c.analyse()
    c.phase = 'param_change'
    c.h.shift_turns(1)
    st_after = c.st()
    t = c.press(BTN_BOT, after_ms=400)
    c.check('parameter change after preview (Shift+turn) drops the preview; Bottom then writes nothing',
            st == 'PREV' and st_after == 'CFG' and 'Generate first' in t and c.snapshot() == before
            and not c.apply_entries, (st, st_after, t[-2:]))


def stale_destination(c, rec, out):
    before, _, _ = baseline(c, 16)
    c.phase = 'configure'
    c.configure('a2h_multi')
    c.phase = 'analysis'
    st, ev, _ = c.analyse()
    c.toggle(MIDI_T, 4)                          # occupancy change inside the region after the preview
    mid = c.snapshot()
    c.phase = 'apply'
    t = c.press(BTN_BOT, after_ms=500)
    c.check('destination occupancy changed after the preview: "Stale preview", preview dropped, no native write',
            'Stale preview' in t and c.snapshot() == mid and not c.apply_entries and not c.writes('apply'),
            (t[-2:], c.st()))
    rec['occupancy_case'] = dict(before=before[MIDI_T], after=c.snapshot()[MIDI_T])


def stale_note_only(c, rec, out):
    """The preview fingerprint records occupancy only (capture_fp/fp_same). A note edit on an occupied step
    inside the confirmed region between confirmation and Apply is not detected."""
    before, _, _ = baseline(c, 16, prefill=lambda c_: c_.prefill(MIDI_T, 4, 72, 80, 120))
    c.phase = 'configure'
    c.configure('a2h_multi')
    c.phase = 'analysis'
    st, ev, _ = c.analyse()
    c.phase = 'apply'
    t1 = c.press(BTN_BOT, after_ms=500)
    c.phase = 'fixture'
    st_ = c.d.step(MIDI_T, 4)
    c.vp.call_fn(c.d.vfn(st_, STEP_VT_SET_PARAM), st_, P_NOTE, 90)
    edited = c.snapshot()
    c.phase = 'confirm'
    t2 = c.press(BTN_BOT, after_ms=600)
    after = c.snapshot()
    exp, region = c.oracle(edited[MIDI_T], ev, 'replace')
    c.check('FINDING: a note-only edit (occupancy unchanged) inside the confirmed region after the preview is not '
            'detected; the confirmed replace clears that step as the confirmation said',
            'Replace? Apply again' in t1 and applied_toast(len(ev)) in t2 and not c.compare(after[MIDI_T], exp)
            and after[MIDI_T][4][0] == 0, (t1[-1:], t2[-1:], edited[MIDI_T][4], after[MIDI_T][4]))
    rec.update(before=before[MIDI_T], edited=edited[MIDI_T], after=after[MIDI_T], events=ev)


def source_changed_after_preview(c, rec, out):
    tgt = c.ctx.slots['a2h_multi']
    before, _, pcm0 = baseline(c, 16)
    c.phase = 'configure'
    c.configure('a2h_multi')
    c.phase = 'analysis'
    st, ev, _ = c.analyse()
    c.vp.w32(tgt['addr'] + 0xc, tgt['frames'] - 1)
    c.phase = 'apply'
    n_alloc = len(c.allocs)
    t = c.press(BTN_BOT, after_ms=600)
    c.vp.w32(tgt['addr'] + 0xc, tgt['frames'])
    exp, _ = c.oracle(before[MIDI_T], ev, 'empty')
    c.check('FINDING: a source change after the preview does not block Apply; Apply writes the previewed events '
            '(no PCM read, no session use, no allocation at Apply)',
            applied_toast(len(ev)) in t and not c.compare(c.snapshot()[MIDI_T], exp) and len(c.allocs) == n_alloc
            and c.pcm_hash() == pcm0, t[-2:])


def partial_failure(c, rec, out):
    """Fault injection through the production diag_fail_at byte (one-shot), on a replace with existing notes."""
    before, _, _ = baseline(c, 16, prefill=occupied)
    c.phase = 'configure'
    c.configure('a2h_multi')
    c.phase = 'analysis'
    st, ev, _ = c.analyse()
    rec['stages'] = {}
    for stage, name in ((FAIL_AFTER_FIRST_WRITE, 'after first write'), (FAIL_MID_EDIT, 'mid edit'),
                        (FAIL_AFTER_CHORD, 'after first chord write')):
        c.phase = f'apply_{stage}'
        t1 = c.press(BTN_BOT, after_ms=500)
        c.h.poke(OFF_DIAG, bytes([stage]))
        n_edits = len(c.edit_labels)
        t2 = c.press(BTN_BOT, after_ms=700)
        now = c.snapshot()
        wrote = [w for w in c.audit if w[0] == c.phase]
        labels = [x[1] for x in c.edit_labels[n_edits:]]
        c.check(f'injected failure {name} (stage {stage}): native writes happened, then the snapshot restore; '
                f'pattern identical to before in every field; "Apply failed"; preview kept',
                'Replace? Apply again' in t1 and 'Apply failed' in t2 and now == before and len(wrote) > 0
                and labels == ['Genesis', 'GenesisRestore'] and c.st() == 'PREV' and c.h.u8(OFF_RECOVERY) == 0,
                (t2[-2:], labels, len(wrote), c.st()))
        rec['stages'][stage] = dict(writes=len(wrote), labels=labels, identical=now == before)
    c.phase = 'apply_restore_skipped'
    c.press(BTN_BOT, after_ms=500)
    c.h.poke(OFF_DIAG, bytes([FAIL_DURING_RESTORE]))
    t = c.press(BTN_BOT, after_ms=700)
    after = c.snapshot()
    exp, _ = c.oracle(before[MIDI_T], ev, 'replace')
    c.check('restore failure (stage 7): writes committed and not restored -> "Pattern may differ", recovery lock; '
            'the pattern equals the replace result (no transactional rollback is claimed)',
            'Pattern may differ' in t and c.h.u8(OFF_RECOVERY) == 1 and not c.compare(after[MIDI_T], exp), t[-2:])
    c.phase = 'locked'
    t = c.press(BTN_BOT, after_ms=400)
    c.check('recovery lock: Bottom gives "Recovery required", no Apply entry, zero changes',
            'Recovery required' in t and not [e for e in c.apply_entries if e['phase'] == 'locked']
            and c.snapshot() == after, t[-2:])
    rec.update(before=before[MIDI_T], after_restore_failure=after[MIDI_T], events=ev)


def partial_failure_page_edge(c, rec, out):
    before, _, _ = baseline(c, 32)
    c.phase = 'configure'
    c.configure('a2h_edges', length=32)
    c.phase = 'analysis'
    st, ev, _ = c.analyse()
    c.phase = 'apply'
    c.h.poke(OFF_DIAG, bytes([FAIL_PAGE_EDGE]))
    t = c.press(BTN_BOT, after_ms=700)
    wrote = c.writes('apply')
    c.check('injected failure at the page edge (first write at step >= 16): writes on page 0, then restore; pattern '
            'identical; "Apply failed"', 'Apply failed' in t and c.snapshot() == before and len(wrote) > 0
            and any(w[3] >= 16 for w in wrote if w[1] == 'toggle'), (t[-2:], len(wrote)))


# ---- §9 scale and chord ---------------------------------------------------------------------------------
def in_scale(c, scale, root_pc, note):
    """The stock fw_chord_in_scale with chord id 0 (None): is the single note in the project scale."""
    vp = c.vp
    pair = c.d.out_word - 8
    vp.w32(pair, scale)
    vp.w32(pair + 4, root_pc)
    r = vp.call_fn(c.ctx.syms['fw_chord_in_scale'], pair, note, 0) & 0xFF
    vp.w32(pair, 0)
    vp.w32(pair + 4, 0)
    return bool(r)


def scale_match(c, rec, out):
    def prep(c_):
        c_.set_project_scale(1, 0)
    _, after, ev = apply_flow(c, rec, out, 'a2h_multi', 16, cfg=dict(root=60), prefill=prep)
    rec['in_scale'] = {n: in_scale(c, 1, 0, n) for n in (60, 61)}
    c.check('native scale filter on (project scale 1, root C), Audio root C4 (in scale per the stock '
            'fw_chord_in_scale): notes written unchanged as the root', rec['in_scale'][60]
            and all(e[1] == 60 for e in ev) and all(after[MIDI_T][e[0] // 480][1] == 60 for e in ev), rec['in_scale'])


def scale_conflict(c, rec, out):
    def prep(c_):
        c_.set_project_scale(1, 0)
    _, after, ev = apply_flow(c, rec, out, 'a2h_multi', 16, cfg=dict(root=61), prefill=prep)
    rec['in_scale'] = {n: in_scale(c, 1, 0, n) for n in (60, 61)}
    c.check('FINDING: scale filter on and an Audio root outside the project scale (C#4 against scale 1 on C): Genesis '
            'does not transform the trigger note and does not refuse; the note is stored as C#4 (61)',
            not rec['in_scale'][61] and all(after[MIDI_T][e[0] // 480][1] == 61 for e in ev), rec['in_scale'])


def scale_off(c, rec, out):
    _, after, ev = apply_flow(c, rec, out, 'a2h_multi', 16, cfg=dict(root=61))
    c.check('scale filter off (stock default): root C#4 written unchanged', all(e[1] == 61 for e in ev))


def chord_destination(c, rec, out):
    def prep(c_):
        for i, ch in ((2, 3), (6, 7), (10, 12), (13, 1)):
            c_.prefill(MIDI_T, i, 60, 100, 60, chord=ch)
        c_.latent_chord(MIDI_T, 8, 9)
    _, after, ev = apply_flow(c, rec, out, 'a2h_multi', 16, policy='replace', prefill=prep)
    c.check('native chord locks on the destination: every Audio lab note is written with chord None (locked), latent '
            'chord ids in the region are cleared; the trigger note is not harmonised',
            all(after[MIDI_T][e[0] // 480][4] == 0x80 for e in ev) and after[MIDI_T][8][4] == 0x80,
            [after[MIDI_T][i][4] for i in (2, 6, 8, 10, 13)])


def genesis_scale_ignored(c, rec, out):
    baseline(c, 16)
    c.phase = 'configure'
    c.configure('a2h_multi', root=60)
    c.phase = 'analysis'
    st, ev0, _ = c.analyse()
    c.press(BTN_BACK, after_ms=300)
    for _ in range(8):
        if c.h.u8(OFF_LAB) == 0:
            break
        c.h.tap(BTN_TOP, 160)
    c.h.focus('Scale', limit=60)
    c.h.turns(3)
    sc = c.h.rb(12, 1)[0]
    for _ in range(10):
        if c.h.u8(OFF_LAB) == LAB_AUDIO:
            break
        c.h.tap(BTN_TOP, 160)
    st, ev1, _ = c.analyse()
    c.check('Genesis Scale (set in the Melody lab, hidden in the Audio lab) does not change Audio lab events',
            ev0 == ev1 and len(ev0) > 0 and c.h.u8(OFF_LAB) == LAB_AUDIO, dict(genesis_scale=sc, n=len(ev1)))


# ---- §10 preview isolation -----------------------------------------------------------------------------
def isolation(c, rec, out):
    """Snapshot (all tracks) after every non-confirming operation; zero changes before the confirmation."""
    before, _, _ = baseline(c, 32)
    log = []

    def snap(op):
        same = c.snapshot() == before
        log.append(dict(op=op, unchanged=same, state=c.st(), apply_entries=len(c.apply_entries),
                        writes=len([w for w in c.audit if w[0] not in ('fixture', 'setup')])))
        return same
    c.phase = 'ops'
    c.configure('a2h_edges')
    snap('select source')
    c.configure(length=32, root=55, vmin=10, vmax=120, gate=75, dens=60)
    snap('configure Phrase/Root/V.min/V.max/Gate%/Sens')
    c.pacer.update(k=60, last=-10 ** 9)
    c.press(BTN_CLICK, after_ms=300)
    snap('analysis started (paced)')
    c.s.run_ms(300)
    snap('analysis progress')
    c.press(BTN_BACK, after_ms=200)
    c.pacer['k'] = 0
    snap('analysis cancelled (Back)')
    c.analyse()
    snap('re-analysis -> preview')
    c.h.turns(1)
    snap('preview page 2')
    c.h.turns(-1)
    snap('preview page 1')
    c.h.shift_turns(1)
    snap('parameter change after preview (preview dropped)')
    c.analyse()
    c.press(BTN_BOT, after_ms=20)
    after_apply = c.snapshot()
    log.append(dict(op='confirmed Apply (empty region)', unchanged=after_apply == before, state=c.st(),
                    apply_entries=len(c.apply_entries)))
    c.check('isolation: every operation before the confirmation leaves all 16 tracks unchanged, with no native '
            'write and no Apply entry', all(x['unchanged'] and x['apply_entries'] == 0 and x['writes'] == 0
                                            for x in log[:-1]), log)
    c.check('isolation: the single confirmation performs exactly one Apply', len(c.apply_entries) == 1
            and after_apply != before, len(c.apply_entries))
    for _ in range(6):
        c.h.turns(1)
        c.h.turns(-1)
    c.press(BTN_BACK, after_ms=200)
    c.press(BTN_BACK, after_ms=400)
    c.open_audio_lab()
    c.check('rapid navigation, leaving and re-entering Genesis after Apply: no further write',
            c.snapshot() == after_apply and len(c.apply_entries) == 1)
    rec['ops'] = log


# ---- §15: fw_millis rollover (controlled offline time-state manipulation) --------------------------
CFW_RAM, CFW_RAM_END, FW_MILLIS = 0x20002700, 0x20002800, 0x200064C8
PG_MAGIC, GA_MAGIC_OFF = 0x50414731, 0


def ram_ptr(a):
    return not a & 3 and (0x20000000 <= a < 0x20080000 or 0x20200000 <= a < 0x20300000 or 0x80000000 <= a < 0x82000000)


def chain(c):
    """cfw_ram -> pages state (PG_MAGIC) -> Genesis UI (GN_MAGIC) -> Audio lab session, by pointer walk."""
    vp, gn = c.vp, c.gi.GN_MAGIC
    pg = next((w for w in (vp.r32(a) for a in range(CFW_RAM, CFW_RAM_END, 4)) if ram_ptr(w) and vp.r32(w) == PG_MAGIC),
              0)
    ui = 0
    if pg:
        ui = next((w for w in (vp.r32(pg + o) for o in range(0, 0x1000, 4)) if ram_ptr(w) and vp.r32(w) == gn), 0)
    audio = vp.r32(ui + OFF_AUDIO) if ui else 0
    return dict(pg=pg, ui=ui, audio=audio, layout=vp.r32(CFW_RAM), alive_ms=vp.r32(CFW_RAM + 4),
                fw_millis=vp.r32(FW_MILLIS))


FREE_LIST, SBRK_START, SBRK_END = 0x20039B54, 0x20039B58, 0x2003B198


def heap_chunks(c):
    """newlib-nano arena walk: chunks tile [sbrk start, sbrk end) as {size, ...}; free = on the free list.
    Returns ({chunk start: size}, set of free chunk starts) or (None, None) if the walk is not well formed."""
    vp = c.vp
    lo, hi = vp.r32(SBRK_START), vp.r32(SBRK_END)
    chunks, a = {}, lo
    while lo and a < hi:
        sz = vp.r32(a)
        if sz < 12 or sz & 3 or a + sz > hi:
            return None, None
        chunks[a] = sz
        a += sz
    free, f, guard = set(), vp.r32(FREE_LIST), 0
    while f and guard < 4096:
        free.add(f)
        f, guard = vp.r32(f + 4), guard + 1
    return chunks, free


def chunk_of(c, addr, chunks=None, free=None):
    """The chunk containing addr: dict(start, size, free) or None (not in the arena walk)."""
    if chunks is None:
        chunks, free = heap_chunks(c)
    for st, sz in (chunks or {}).items():
        if st <= addr < st + sz:
            return dict(start=st, size=sz, free=st in free)
    return None


def chunk(c, p):
    """newlib-nano chunk of user pointer p (size word at p-4, or a negative alignment offset there)."""
    if not p:
        return None
    ch = chunk_of(c, p - 4)
    return dict(start=hex(ch['start']), size=ch['size'], in_use=not ch['free'], user_off=p - ch['start']) \
        if ch else None


def owned_objects(c):
    """Heap objects reachable from cfw_ram: its pointer words, one level into each (pages slots), and the Audio
    lab session pointer in the Genesis UI. {user pointer: (path, first word)}."""
    vp = c.vp
    chunks, free = heap_chunks(c)
    found = {}

    def add(p, path):
        if p in found or not ram_ptr(p):
            return False
        ch = chunk_of(c, p - 4, chunks, free)
        if not ch or ch['free'] or p - ch['start'] not in (4, 8):
            return False
        found[p] = (path, hex(vp.r32(p)), ch['size'])
        return True

    def cfw_owned(p):
        # a first word inside the image code (a vtable) marks a stock-protocol object (widget, menu item) that a
        # stock container owns and that cfw_ram only refers to; CFW-owned state starts with an ASCII magic
        return not 0x60000000 <= int(found[p][1], 16) < 0x60400000
    for a in range(CFW_RAM, CFW_RAM_END, 4):
        p = vp.r32(a)
        if add(p, f'cfw_ram+{a - CFW_RAM:#x}'):
            for o in range(0, found[p][2] - 8, 4):
                add(vp.r32(p + o), f'cfw_ram+{a - CFW_RAM:#x} -> +{o:#x}')
    for p, (path, magic, _) in list(found.items()):
        if int(magic, 16) == c.gi.GN_MAGIC:
            add(vp.r32(p + OFF_AUDIO), path + f' -> +{OFF_AUDIO} (Audio lab session)')
    stock = {p: v for p, v in found.items() if not cfw_owned(p)}
    return {p: v for p, v in found.items() if p not in stock}, stock


def ram_image(c):
    return {lo: bytes(c.vp.mu.mem_read(lo, size)) for lo, size in ((0x20000000, 0x80000), (0x20200000, 0x80000))}


def refs_outside(c, targets, leaked, start=None):
    """Words in RAM equal to one of the targets, outside the leaked chunks and outside cfw_ram, each classified
    by the heap chunk holding it (free chunk: stale bytes, not a reference)."""
    chunks, free = heap_chunks(c)
    hits = []
    for lo, size in ((0x20000000, 0x80000), (0x20200000, 0x80000)):
        blob = bytes(c.vp.mu.mem_read(lo, size))
        for t in targets:
            pat = t.to_bytes(4, 'little')
            i = blob.find(pat)
            while i >= 0:
                a = lo + i
                if not a % 4 and not any(st <= a < st + sz for st, sz in leaked) and not CFW_RAM <= a < CFW_RAM_END:
                    ch = chunk_of(c, a, chunks, free)
                    where = ('free heap chunk' if ch['free'] else 'allocated heap chunk') if ch else \
                        ('heap arena outside the walk' if 0x2003B264 <= a < 0x2005CA64 else 'static RAM or stack')
                    if start is not None and start['words'].get((lo, i)) is None:
                        start['words'][(lo, i)] = start['ram'][lo][i:i + 4]
                    if start is not None and start['words'][(lo, i)] == pat and start['free_then'].get(t):
                        where += ' (value already present at case start while the target chunk was free: a stale ' \
                                 'word, not a reference to the object)'
                    hits.append(dict(value=hex(t), at=hex(a), where=where,
                                     chunk=dict(start=hex(ch['start']), size=ch['size'], first=hex(c.vp.r32(ch['start'] + 4)))
                                     if ch else None))
                i = blob.find(pat, i + 4)
    return hits


def rollover_wrap(c, rec, out):
    ram0, c0_heap = ram_image(c), heap_chunks(c)
    c.open_audio_lab(16)
    c.phase = 'configure'
    c.configure('a2h_multi')
    c.phase = 'analysis'
    st, ev, _ = c.analyse()
    c0 = chain(c)
    c.check('before: session exists (pages -> Genesis UI -> Audio lab session), one Audio lab allocation (1256 B)',
            c0['pg'] and c0['ui'] == c.h.base and c0['audio'] and [a for a, _ in c.allocs] == [1256] and st == 'PREV',
            {k: hex(v) for k, v in c0.items()})
    n_new0, n_alloc0 = len(c.news), len(c.allocs)
    chunks0 = {k: chunk(c, c0[k]) for k in ('pg', 'ui', 'audio')}
    owned0, stock0 = owned_objects(c)
    c.phase = 'rollover'
    c.vp.w32(FW_MILLIS, 0xFFFFFFFF - 1500)
    c.s.run_ms(4000)
    c1 = chain(c)
    c.check('fw_millis wrapped by the firmware SysTick (poked to 2^32-1501, ran 4 s): cfw_ram_check saw now < alive_ms, '
            'zeroed cfw_ram and re-stamped the layout; the chain root is gone (pages pointer not found)',
            c1['fw_millis'] < 10000 and c1['alive_ms'] < 10000 and c1['layout'] == c0['layout'] and c1['pg'] != c0['pg']
            and not c1['ui'] and not any(vp_w == c0['pg'] for vp_w in (c.vp.r32(a) for a in range(CFW_RAM, CFW_RAM_END, 4))),
            {k: hex(v) for k, v in c1.items()})
    chunks1 = {k: chunk(c, c0[k]) for k in ('pg', 'ui', 'audio')}
    still = {hex(p): (v[0], v[1], v[2], (chunk(c, p) or {}).get('in_use')) for p, v in owned0.items()}
    c.check('every heap object cfw_ram owned before the wrap (pages state and its slot objects, Genesis UI, Audio lab '
            'session) is still allocated and no longer reachable from cfw_ram: leaked, not freed (no deallocator)',
            all(x[3] for x in still.values()) and all(chunks1[k] and chunks1[k]['in_use'] for k in chunks1), still)
    owned1, stock1 = owned_objects(c)
    c.observe('stock-owned objects cfw_ram referred to before the wrap (vtable-headed: kept alive by their stock '
              'container, forgotten by CFW), with their chunk state after the wrap',
              {hex(p): (v[0], v[1], v[2], (chunk(c, p) or {}).get('in_use')) for p, v in stock0.items()})
    c.observe('heap objects reachable from cfw_ram after the wrap (re-created by their owners)',
              {hex(p): v for p, v in owned1.items()})
    c.observe('leaked bytes per wrap (sum of chunk sizes of the objects cfw_ram owned before the wrap)',
              dict(total=sum(v[2] for v in owned0.values()), objects=len(owned0),
                   audio_lab=sum(v[2] for p, v in owned0.items() if p in (c0['ui'], c0['audio']))))
    c.phase = 'after_wrap_input'
    snap0 = c.snapshot()
    t = c.press(BTN_BOT, after_ms=500)
    c.check('after the wrap: Bottom does not reach the old preview (no Apply entry, zero pattern changes)',
            not [e for e in c.apply_entries if e['phase'] == 'after_wrap_input'] and c.snapshot() == snap0, t[-2:])
    news_wrap = c.news[n_new0:]
    c.phase = 'reopen'

    def live_ui():
        return chain(c)['ui']
    c.h.pin = live_ui
    ok = c.open_audio_lab(16)
    c2 = chain(c)
    c.phase = 'configure2'
    c.configure('a2h_multi')
    c.phase = 'analysis2'
    st2, ev2, _ = c.analyse()
    c3 = chain(c)
    c.check('reopening allocates a new pages state and Genesis UI (operator new) and, at the first analysis, a new '
            'Audio lab session (_malloc_r 1256); new addresses differ from the leaked ones',
            ok and c3['pg'] and c3['ui'] and c3['audio'] and c3['pg'] != c0['pg'] and c3['ui'] != c0['ui']
            and c3['audio'] != c0['audio'] and [a for a, _ in c.allocs[n_alloc0:]] == [1256],
            dict(new_chain={k: hex(v) for k, v in c3.items()}, operator_new=c.news[n_new0:],
                 malloc=c.allocs[n_alloc0:]))
    c.check('the new session analyses correctly (preview equals the S1 reference)', st2 == 'PREV' and ev2 == ev,
            (st2, len(ev2)))
    c.phase = 'apply'
    before = c.snapshot()
    t = c.press(BTN_BOT, after_ms=700)
    after = c.snapshot()
    exp, _ = c.oracle(before[MIDI_T], ev2, 'empty')
    c.check('native Apply through the new chain is correct', applied_toast(len(ev2)) in t
            and not c.compare(after[MIDI_T], exp), t[-2:])
    leaked = [(int(ch['start'], 16), ch['size']) for ch in (chunk(c, p) for p in owned0) if ch]
    free_then = {}
    for p in owned0:
        ch = chunk_of(c, p - 4, *c0_heap) if c0_heap[0] else None
        free_then[p] = bool(ch and ch['free'])
    refs = refs_outside(c, list(owned0), leaked, dict(ram=ram0, words={}, free_then=free_then))
    live = [r for r in refs if r['where'] != 'free heap chunk' and 'stale word' not in r['where']]
    c.check('no reference to any leaked object outside the leaked chunks (no dangling pointer). Scan of all DTCM/OCRAM '
            'words; matches inside free heap chunks are stale bytes, not references', not live, refs[:12])
    rec.update(before=c0, after_wrap=c1, after_reopen=c3, chunks=chunks0, owned_before={hex(p): v for p, v in owned0.items()},
               owned_after_wrap={hex(p): v for p, v in owned1.items()},
               stock_refs_before={hex(p): v for p, v in stock0.items()},
               free_at_case_start={hex(p): v for p, v in free_then.items()},
               leaked_bytes=sum(v[2] for v in owned0.values()), leaked_chunks=[(hex(a), s_) for a, s_ in leaked],
               operator_new_during_wrap=news_wrap, operator_new_total=c.news, mallocs=c.allocs, refs=refs)


def rollover_forward_jump(c, rec, out):
    """Control: a forward jump of fw_millis without wrapping keeps cfw_ram and the session."""
    c.open_audio_lab(16)
    c.configure('a2h_multi')
    st, ev, _ = c.analyse()
    c0 = chain(c)
    c.phase = 'jump'
    c.vp.w32(FW_MILLIS, 0x80000000)
    c.s.run_ms(2000)
    c1 = chain(c)
    c.check('fw_millis jumped forward to 2^31 (no wrap): cfw_ram kept, same pages / UI / session, preview intact',
            c1['pg'] == c0['pg'] and c1['ui'] == c0['ui'] and c1['audio'] == c0['audio'] and c.st() == 'PREV'
            and c1['alive_ms'] >= 0x80000000, {k: hex(v) for k, v in c1.items()})
    rec.update(before=c0, after=c1)


# ---- §16: source identity (ABA) with disposable synthetic fixtures on a private card copy ------------
def identity_aba(c, rec, out):
    """Delete Unused Samples, then re-import the same file names in the same order, with the bytes of
    /Samples/a2h_multi.wav replaced (same size, same clusters, private card copy) by a2e_rhy_clean.wav:
    a different synthetic sample at a previously valid pool location. Pool PCM is written only by the
    stock importer."""
    import hashlib
    import shutil
    import pyfat
    import flows
    from a2h_native_apply_vdev import FIXTURES, MENU_SAMPLES_DELETE_UNUSED
    vp, s, fx = c.vp, c.s, c.ctx.fx
    card = vp.card
    priv = os.path.join(os.path.dirname(card.path), f'aba_{os.getpid()}.img')
    card.f.flush()
    shutil.copyfile(card.path, priv)
    card.f.close()
    card.f, card.path = open(priv, 'r+b'), priv

    def ident(i):
        e = c.entry(i)
        return (tuple(e['chans']), len(e['chans']), e['frames'], e['name'])

    def pool():
        return {i: ident(i) for i in range(64) if c.entry(i)['frames']}

    def entry_pcm(i):
        e = c.entry(i)
        return b''.join(bytes(vp.mu.mem_read(p_, e['frames'] * 2)) for p_ in e['chans'])
    p0 = pool()
    slot = next(i for i, v in p0.items() if v[3] == 'a2h_multi')
    raw_multi, raw_clean = fx['a2h_multi']['raw'], fx['a2e_rhy_clean']['raw']
    c.check('before: the a2h_multi pool entry holds the a2h_multi PCM', entry_pcm(slot) == raw_multi,
            dict(slot=slot, identity=[list(map(hex, p0[slot][0])), p0[slot][1], p0[slot][2]]))
    new, old = open(fx['a2e_rhy_clean']['wav'], 'rb').read(), open(fx['a2h_multi']['wav'], 'rb').read()
    fs = pyfat.Fat32(priv)
    try:
        _, first, size = fs._lookup('/Samples/a2h_multi.wav')
        clus = fs._chain(first)
        for k, cl in enumerate(clus):
            part = new[k * fs.csize:(k + 1) * fs.csize]
            if part:
                fs._write(fs._clus_lba(cl), part.ljust(fs.csize, b'\0') if len(part) < fs.csize else part)
        fs.f.flush()
    finally:
        fs.close()
    on_card = pyfat.Fat32(priv)
    try:
        got = on_card.read_file('/Samples/a2h_multi.wav')
    finally:
        on_card.close()
    c.check('private card copy: /Samples/a2h_multi.wav now holds the a2e_rhy_clean bytes (same size, same clusters)',
            len(new) == len(old) == size and got == new, (len(new), len(old), size, len(clus)))
    c.phase = 'delete'
    flows.close_menu(s)
    flows.open_menu(s)
    m = c.h.mark()
    for index, after in ((flows.MENU_SAMPLES, 400), (MENU_SAMPLES_DELETE_UNUSED, 3000)):
        for _ in range(24):
            s.turn(-1, after_ms=60)
        for _ in range(index):
            s.turn(1, after_ms=120)
        s.tap(flows.BTN_ENTER, after_ms=after)
    flows.close_menu(s)
    drawn = list(dict.fromkeys(t for t in c.h.since(m) if t.strip()))
    p1 = pool()
    c.check('stock "Delete Unused Samples" removed the fixture entries', 'Deleting samples' in drawn and slot not in p1,
            sorted(p1))
    c.phase = 'reimport'
    flows.load_samples(s, list(range(len(FIXTURES))), settle_ms=8000)
    p2 = pool()
    names0 = sorted(v[3] for v in p0.values())
    names2 = sorted(v[3] for v in p2.values())
    c.check('re-import: every fixture name is back in the pool', set(names0) <= set(names2) | {p0[i][3] for i in p1},
            dict(before=names0, after=names2))
    new_slot = next((i for i, v in p2.items() if v[3] == 'a2h_multi'), None)
    pcm_new = entry_pcm(new_slot) if new_slot is not None else b''
    content = ('a2e_rhy_clean' if pcm_new == raw_clean else 'a2h_multi' if pcm_new == raw_multi else
               'other' if pcm_new else None)
    c.check('the stock importer loaded the replaced bytes for /Samples/a2h_multi.wav', content == 'a2e_rhy_clean',
            dict(slot_before=slot, slot_after=new_slot, content=content))
    reuse = []
    for i, v in sorted(p2.items()):
        for j, u in sorted(p0.items()):
            if v[:3] == u[:3]:
                reuse.append(dict(identity=[list(map(hex, v[0])), v[1], v[2]], slot_before=j, name_before=u[3],
                                  slot_after=i, name_after=v[3]))
    same = sorted(r['slot_after'] for r in reuse)
    c.observe('identity tuples (channel pointers, channel count, frame count) that existed before Delete Unused and '
              'exist again after re-import', reuse)
    old_multi = p0[slot][:3]
    aba_sites = [r for r in reuse if r['slot_before'] == slot]
    aba = bool(aba_sites) and content == 'a2e_rhy_clean' and new_slot is not None and p2[new_slot][:3] == old_multi
    c.observe('the old a2h_multi identity tuple now designates different PCM (ABA at the identity level)',
              dict(aba=aba, old_identity=[list(map(hex, old_multi[0])), old_multi[1], old_multi[2]],
                   new_identity=([list(map(hex, p2[new_slot][0])), p2[new_slot][1], p2[new_slot][2]]
                                 if new_slot is not None else None), matches=aba_sites))
    c.phase = 'analysis'
    c.h.pin = None
    c.open_audio_lab(16)
    c.configure(new_slot)
    st, ev, _ = c.analyse()
    ref = c.reference_events(content) if content in ('a2e_rhy_clean', 'a2h_multi') else None
    c.check('a new analysis of the re-imported entry binds to its current content (preview equals the reference '
            'for the PCM the pool now holds)', st == 'PREV' and ref is not None and ev == ref,
            (st, len(ev), len(ref) if ref is not None else None, content))
    rec.update(slot=slot, slot_after=new_slot, content_after=content,
               pool_before={str(k): [list(map(hex, v[0])), v[1], v[2], v[3]] for k, v in p0.items()},
               pool_after_delete=sorted(p1),
               pool_after={str(k): [list(map(hex, v[0])), v[1], v[2], v[3]] for k, v in p2.items()},
               identical_identity_slots=same, identity_reuse=reuse, aba=aba, drawn_delete=drawn)
    card.f.close()
    os.remove(priv)


CASES = [
    ('l16_edges', l16_edges), ('l32_edges', l32_edges), ('l64_edges', l64_edges), ('l64_dense_max', l64_dense_max),
    ('l16_multi', l16_multi), ('l16_long_capacity', l16_long_capacity), ('l64_long_capacity', l64_long_capacity),
    ('empty_result', empty_result), ('policy_replace', policy_replace), ('policy_cancel_repeat', policy_cancel_repeat),
    ('bounce_empty', bounce_empty), ('failed_analysis', failed_analysis), ('invalid_destination', invalid_destination),
    ('stale_destination', stale_destination), ('stale_note_only', stale_note_only),
    ('source_changed_after_preview', source_changed_after_preview), ('partial_failure', partial_failure),
    ('partial_failure_page_edge', partial_failure_page_edge), ('scale_off', scale_off), ('scale_match', scale_match),
    ('scale_conflict', scale_conflict), ('chord_destination', chord_destination),
    ('genesis_scale_ignored', genesis_scale_ignored), ('isolation', isolation),
    ('rollover_wrap', rollover_wrap), ('rollover_forward_jump', rollover_forward_jump),
    ('identity_aba', identity_aba),
]
