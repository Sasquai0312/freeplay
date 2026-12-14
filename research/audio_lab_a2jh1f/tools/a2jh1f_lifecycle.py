#!/usr/bin/env python3
"""A2J-H1F project lifecycle on the unchanged A2J-H1D image.

Generate and Apply are button presses. Project load uses the stock File >
Open Project gestures from A2J-S0C. This script does not patch firmware.
"""
import hashlib
import json
import os
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [
    os.path.join(ROOT, 'research', 'audio_lab_a2jh1b', 'tools'),
    os.path.join(ROOT, 'cfw', 'vdev'),
    os.path.join(ROOT, 'cfw', 'tests'),
    os.path.join(ROOT, 'research', 'g5c_2', 'diagnostics'),
]

import a2jh1b_ui as ui  # noqa: E402
import flows  # noqa: E402
import g5c2_interact as gi  # noqa: E402

WORK = '/tmp/a2jh1f-vplay'
ui.WORK = WORK
ui.SRC_SNAP = os.path.join(WORK, 'proto.boot.snap')
os.environ['VPLAY_DIR'] = WORK

BTN_NO = 3
BTN_OPEN = flows.BTN_SOFT3
OFF_LIT = 27
OFF_STORED_PATTERN = 102
TARGETS = {
    0x600CD09C: 'project_init',
    0x600CAA16: 'placer',
    0x600CA5FC: 'placer_entry',
}


def project_name(lab):
    app = lab.vp.profile['app']
    proj = lab.vp.r32(app + ui.APP_PATMGR)
    if not (0x20000000 <= proj < 0x20060000):
        return ''
    raw = bytes(lab.vp.mu.mem_read(proj + 0x2C, 32)).split(b'\0')[0]
    return raw.decode('latin1', 'replace')


def sample_rows(lab):
    app = lab.vp.profile['app']
    proj = lab.vp.r32(app + ui.APP_PATMGR)
    if not (0x20000000 <= proj < 0x20060000):
        return []
    pool = lab.vp.r32(proj + 0x418)
    if not (0x20000000 <= pool < 0x20060000):
        return []
    ents = lab.vp.r32(pool + 4)
    if not (0x20000000 <= ents < 0x81000000):
        return []
    rows = []
    for i in range(4):
        e = ents + i * 0x38
        begin, end, frames = lab.vp.r32(e), lab.vp.r32(e + 4), lab.vp.r32(e + 0xC)
        name = bytes(lab.vp.mu.mem_read(e + 0x14, 24)).split(b'\0')[0].decode('latin1', 'replace')
        if not (frames or name or begin != end):
            continue
        digest = None
        ptr = 0
        if 0 < frames <= 4000 and 0x20000000 <= begin < 0x82000000 and end > begin:
            ptr = lab.vp.r32(begin)
            n = frames * 2
            if 0x20000000 <= ptr < 0x82000000 and ptr + n <= 0x82000000 and n <= 20000:
                digest = hashlib.sha256(bytes(lab.vp.mu.mem_read(ptr, n))).hexdigest()
        rows.append({'slot': i, 'name': name, 'frames': frames, 'pcm_sha256': digest, 'ptr': hex(ptr)})
    return rows


def capture(lab, tag):
    lab.locate()
    base = lab.h.base
    view = lab.view() if base else {}
    audio = lab.audio() if base else {}
    steps = lab.read_steps(16)
    on = [s for s in steps if s.get('on')]
    row = {
        'tag': tag,
        'project': project_name(lab),
        'screen': flows.current_screen(lab.s),
        'texts': lab.h.texts()[-8:],
        'wmode': lab.h.wmode(),
        'stopped': bool(lab.vp.stopped),
        'live_pattern': lab.playing(),
        'stored_pattern': lab.vp.r32(base + OFF_STORED_PATTERN) if base else None,
        'lit': lab.h.u8(OFF_LIT) if base else None,
        'view': view,
        'audio': {k: audio.get(k) for k in ('ptr', 'phase', 'phase_name', 'steps', 'bpm_x10')},
        'occupied': on[:8],
        'samples': sample_rows(lab),
    }
    print(tag, 'project', row['project'], 'screen', row['screen'], 'wmode', row['wmode'],
          'st', view.get('st'), 'valid', view.get('prev_valid'), 'nev', view.get('nev'),
          'hash', view.get('dest_hash'), 'confirm', view.get('confirm'),
          'recovery', view.get('recovery'), 'phase', audio.get('phase_name'),
          'pattern', row['live_pattern'], 'lit', row['lit'],
          'texts', row['texts'][-3:], flush=True)
    return row


def boot(ppf, tag):
    syms = {}
    for line in open(os.path.join(os.path.dirname(ppf), 'link.map')):
        parts = line.split()
        if len(parts) == 2 and parts[0].startswith('0x'):
            syms[parts[1]] = int(parts[0], 16) & ~1
    ui.prepare_card(ui.gar('s64.gar'))
    lab = ui.Lab(ppf, syms.get('cfw_sample_get', 0))
    tempo, _ = lab.tempo()
    if abs(tempo - 120.0) > 0.05:
        lab.set_tempo(120.0)
    lab.open_audio(64)
    lab.configure(64)
    lab.boot_row = capture(lab, tag + ':entered')
    return lab


def generate(lab, tag):
    lab.press(ui.BTN_CLICK, after_ms=800)
    for _ in range(12):
        lab.locate()
        phase = lab.audio().get('phase')
        if phase in (2, 3, 4, 5, 6) or lab.h.u8(ui.OFF_ST) in (1, 2):
            break
        lab.s.run_ms(200)
    return capture(lab, tag)


def leave(lab, tag):
    notes = []
    for i in range(6):
        lab.locate()
        if lab.h.wmode() != gi.WMODE_GENESIS:
            break
        st = lab.h.u8(ui.OFF_ST)
        notes.append(st)
        lab.h.tap(ui.BTN_BACK, 250)
    lab.s.run_ms(400)
    row = capture(lab, tag)
    row['backs_from_states'] = notes
    return row


def tail(lab, n=12):
    return lab.h.texts()[-n:]


def question_up(lab):
    fresh = tail(lab, 6)
    return any('current project' in t for t in fresh)


def open_browser(lab, tag):
    """Leave Genesis first. Back returns to the menu that opened it, and button 6
    is Enter on that menu, so close it before opening File."""
    flows.close_menu(lab.s)
    flows.open_menu(lab.s)
    flows.enter_item(lab.s, 0)
    flows.enter_item(lab.s, 1, after_ms=900)
    lab.s.run_ms(300)
    row = capture(lab, tag + ':browser')
    row['texts'] = tail(lab)
    row['question'] = question_up(lab)
    return row


def replace_gar(name):
    """Overwrite the on-card record in place. Same 80-byte length, so the directory entry stays."""
    import pyfat
    data = open('/tmp/a2jh1a-gar/' + name, 'rb').read()
    fs = pyfat.Fat32(os.path.join(WORK, 'sd.img'))
    _parent, clus, size = fs._lookup('/AudioLab/source.gar')
    if size != len(data):
        fs.close()
        raise RuntimeError('gar size %s != %s' % (size, len(data)))
    raw = bytearray(fs._read_chain(clus))
    raw[:size] = data
    chain = fs._chain(clus)
    for i, cluster in enumerate(chain):
        fs._write(fs._clus_lba(cluster), bytes(raw[i * fs.csize:(i + 1) * fs.csize]))
    fs.close()
    print('gar', name, hashlib.sha256(data).hexdigest(), flush=True)


def dismiss_save(lab, tag):
    lab.vp.eve.cmd_log.clear()
    lab.s.tap(BTN_NO, hold_ms=50, after_ms=700)
    lab.s.run_ms(250)
    row = capture(lab, tag)
    row['texts'] = tail(lab)
    row['question'] = question_up(lab)
    return row


def highlight(lab, needle):
    """After the save question is gone, the verified gesture is top, then two rows."""
    lab.vp.eve.cmd_log.clear()
    lab.s.turn(-64, after_ms=200)
    lab.s.turn(2, after_ms=250)
    shown = tail(lab, 16)
    return needle.lower() in ' '.join(shown).lower(), shown


def load_named(lab, needle, tag, turns, dismiss=False, home=True):
    """`dismiss` is only for a question observed when the browser opened.
    The text log keeps the question after No, so it is not rechecked.
    `home` repeats the S0C rewind. Skip it when the browser is already on /.."""
    if dismiss:
        dismiss_save(lab, tag + ':save-no')
    lab.vp.eve.cmd_log.clear()
    if home:
        lab.s.turn(-64, after_ms=200)
    if turns:
        lab.s.turn(turns, after_ms=250)
    shown = tail(lab, 16)
    before = project_name(lab)
    try:
        lab.s.shot('/tmp/a2jh1f-vplay/%s-highlight.png' % tag.replace(':', '_'), scale=2)
    except Exception as exc:
        print('shot', exc, flush=True)
    lab.s.tap(BTN_OPEN, hold_ms=40, after_ms=4000)
    for _ in range(12):
        if project_name(lab) != before:
            break
        lab.s.run_ms(400)
    row = capture(lab, tag)
    row['texts'] = tail(lab)
    row['listed_texts'] = shown
    row['name_before'] = before
    row['needle'] = needle
    return row


def direct_calls(lab):
    data = bytes(lab.vp.mu.mem_read(0x60080000, 0x100000))
    base = 0x60080000
    hits = {name: [] for name in TARGETS.values()}
    i = 0
    while i + 4 <= len(data):
        hw1 = data[i] | (data[i + 1] << 8)
        hw2 = data[i + 2] | (data[i + 3] << 8)
        if (hw1 & 0xF800) == 0xF000 and (hw2 & 0xD000) == 0xD000:
            s = (hw1 >> 10) & 1
            imm10 = hw1 & 0x3FF
            j1 = (hw2 >> 13) & 1
            j2 = (hw2 >> 11) & 1
            imm11 = hw2 & 0x7FF
            i1 = 1 - (j1 ^ s)
            i2 = 1 - (j2 ^ s)
            imm = (s << 24) | (i1 << 23) | (i2 << 22) | (imm10 << 12) | (imm11 << 1)
            if s:
                imm -= 1 << 25
            target = (base + i + 4 + imm) & 0xFFFFFFFF
            name = TARGETS.get(target)
            if name and len(hits[name]) < 16:
                hits[name].append(hex(base + i))
        i += 2
    return {k: {'count_capped': len(v), 'sites': v} for k, v in hits.items()}


def run_main(lab, rows):
    rows.append(capture(lab, 'HF1:before-generate'))
    rows.append(generate(lab, 'HF1:preview'))
    live = lab.playing()
    lab.set_playing(live + 1)
    rows.append(capture(lab, 'pattern-switch:id-changed'))
    lab.press(ui.BTN_BOT, after_ms=400)
    rows.append(capture(lab, 'pattern-switch:apply'))
    lab.set_playing(live)
    rows.append(generate(lab, 'HF1:preview-restored'))
    before = project_name(lab)
    lab.h.tap(flows.BTN_MENU, 400)
    row = capture(lab, 'HF15:menu-while-genesis')
    row['project_before'] = before
    rows.append(row)
    rows.append(leave(lab, 'HF2:left'))
    rows.append(open_browser(lab, 'HF3'))
    closed = flows.close_menu(lab.s)
    row = capture(lab, 'HF4:cancelled')
    row['menu_closed'] = closed
    rows.append(row)
    rows.append(open_browser(lab, 'HF5'))
    rows.append(load_named(lab, 'Gamma', 'HF5:loaded', 2))
    flows.close_menu(lab.s)
    lab.open_audio(64)
    rows.append(capture(lab, 'HF6:reentered'))
    notes_before = lab.read_steps(8)
    lab.press(ui.BTN_BOT, after_ms=400)
    row = capture(lab, 'HF8:apply-without-preview')
    row['notes_unchanged'] = lab.read_steps(8) == notes_before
    rows.append(row)
    rows.append(generate(lab, 'HF9:fresh'))
    notes_before = lab.read_steps(8)
    lab.press(ui.BTN_BOT, after_ms=700)
    row = capture(lab, 'HF10:apply')
    row['notes_changed'] = lab.read_steps(8) != notes_before
    row['occupied_after'] = lab.occupied(lab.read_steps(16))[:8]
    rows.append(row)


def run_confirm(lab, rows):
    # Occupy before preview so the destination hash matches at Apply.
    # Occupying after preview is a stale destination, and Apply invalidates
    # instead of arming replacement confirmation.
    lab.write_step(0, note=64, velocity=80, duration=120, on=True)
    rows.append(generate(lab, 'HF12:preview'))
    lab.press(ui.BTN_BOT, after_ms=500)
    rows.append(capture(lab, 'HF12:confirm'))
    lab.h.tap(ui.BTN_BACK, 250)
    rows.append(capture(lab, 'HF12:back-clears-confirm'))
    rows.append(leave(lab, 'HF12:left'))
    opened = open_browser(lab, 'HF12:browser')
    rows.append(opened)
    rows.append(load_named(lab, 'Delta', 'HF11:loaded-delta', 1,
                           dismiss=opened.get('question'), home=False))
    flows.close_menu(lab.s)
    lab.open_audio(64)
    rows.append(capture(lab, 'HF11:reentered'))


def run_recovery(lab, rows):
    rows.append(generate(lab, 'HF13:preview'))
    lab.locate()
    lab.vp.mu.mem_write(lab.h.base + 32, bytes([7]))
    lab.press(ui.BTN_BOT, after_ms=500)
    row = capture(lab, 'HF13:locked')
    row['invocation'] = 'controlled diag_fail_at poke, then Apply'
    rows.append(row)
    rows.append(leave(lab, 'HF13:left'))
    opened = open_browser(lab, 'HF13:browser')
    rows.append(opened)
    rows.append(load_named(lab, 'Gamma', 'HF13:loaded', 2,
                           dismiss=opened.get('question'), home=False))
    flows.close_menu(lab.s)
    lab.open_audio(64)
    rows.append(capture(lab, 'HF13:reentered'))
    lab.press(ui.BTN_BOT, after_ms=400)
    rows.append(capture(lab, 'HF13:apply-while-locked'))


def run_load(lab, rows):
    rows.append(generate(lab, 'HF1:preview'))
    rows.append(leave(lab, 'HF2:left'))
    # Back from Genesis returns into the menu that opened it. Button 6 is Enter there.
    closed = flows.close_menu(lab.s)
    row = capture(lab, 'HF2:menu-closed')
    row['menu_closed'] = closed
    rows.append(row)
    opened = open_browser(lab, 'HF3')
    rows.append(opened)
    if opened.get('question'):
        gone = dismiss_save(lab, 'HF4:save-no')
        rows.append(gone)
    try:
        lab.s.shot('/tmp/a2jh1f-vplay/hf4.png', scale=2)
    except Exception as exc:
        print('shot', exc, flush=True)
    # Stay in this browser. Another Menu press leaves /Projects.
    rows.append(load_named(lab, 'Gamma', 'HF5:loaded', 2, dismiss=False, home=False))
    flows.close_menu(lab.s)
    lab.open_audio(64)
    rows.append(capture(lab, 'HF6:reentered'))
    notes_before = lab.read_steps(8)
    lab.press(ui.BTN_BOT, after_ms=400)
    row = capture(lab, 'HF8:apply-without-preview')
    row['notes_unchanged'] = lab.read_steps(8) == notes_before
    row['texts'] = tail(lab)
    rows.append(row)
    replace_gar('s16.gar')
    rows.append(generate(lab, 'HF9:fresh'))
    notes_before = lab.read_steps(8)
    lab.press(ui.BTN_BOT, after_ms=700)
    row = capture(lab, 'HF10:apply')
    row['notes_changed'] = lab.read_steps(8) != notes_before
    row['occupied_after'] = lab.occupied(lab.read_steps(16))[:8]
    row['texts'] = tail(lab)
    rows.append(row)


def run_arm(lab, rows):
    for i in range(16):
        lab.write_step(i, note=60, velocity=100, duration=40, on=True)
    rows.append(generate(lab, 'HF12:preview-occupied'))
    lab.press(ui.BTN_BOT, after_ms=500)
    row = capture(lab, 'HF12:confirm')
    row['texts'] = tail(lab, 16)
    rows.append(row)
    lab.h.tap(ui.BTN_BACK, 300)
    row = capture(lab, 'HF12:back')
    row['texts'] = tail(lab, 12)
    rows.append(row)
    rows.append(leave(lab, 'HF12:left'))


def run_cancel(lab, rows):
    rows.append(leave(lab, 'HF4:left'))
    closed = flows.close_menu(lab.s)
    row = capture(lab, 'HF4:pattern')
    row['menu_closed'] = closed
    rows.append(row)
    opened = open_browser(lab, 'HF4')
    rows.append(opened)
    if opened.get('question'):
        rows.append(dismiss_save(lab, 'HF4:save-no'))
    for i in range(4):
        lab.s.tap(flows.BTN_BACK, after_ms=400)
        row = capture(lab, 'HF4:back-%d' % (i + 1))
        row['texts'] = tail(lab)
        rows.append(row)
    try:
        lab.s.shot('/tmp/a2jh1f-vplay/hf4-cancel.png', scale=2)
    except Exception as exc:
        print('shot', exc, flush=True)


def run_encoder(lab, rows):
    ui.wipe_gar()
    lab.press(ui.BTN_CLICK, after_ms=700)
    before = capture(lab, 'encoder:error')
    tempo_before = lab.tempo()[0]
    lab.s.turn(3, after_ms=200)
    row = capture(lab, 'encoder:after-turn')
    row['tempo_before'] = tempo_before
    row['tempo_after'] = lab.tempo()[0]
    row['stayed_in_genesis'] = row['wmode'] == gi.WMODE_GENESIS and row['view'].get('st') == before['view'].get('st')
    rows.append(before)
    rows.append(row)
    rows.append(leave(lab, 'encoder:left'))
    rows.append(open_browser(lab, 'encoder:menu-after-back'))
    flows.close_menu(lab.s)


def run_fail(lab, rows):
    rows.append(leave(lab, 'HF14:left'))
    opened = open_browser(lab, 'HF14:browser')
    rows.append(opened)
    try:
        rows.append(load_named(lab, 'Nope', 'HF14:open-nope', 3,
                               dismiss=opened.get('question'), home=False))
    except Exception as exc:
        rows.append({'tag': 'HF14:exception', 'error': str(exc)})
    row = capture(lab, 'HF14:after')
    rows.append(row)


def main():
    ppf = sys.argv[1]
    which = sys.argv[2]
    out = os.path.join(os.path.dirname(__file__), '..', 'evidence')
    os.makedirs(out, exist_ok=True)
    rows = []
    lab = boot(ppf, which)
    rows.append(lab.boot_row)
    if which == 'main':
        rows.append({'tag': 'direct-calls', 'calls': direct_calls(lab)})
        print('calls', rows[-1]['calls'], flush=True)
        run_main(lab, rows)
    elif which == 'load':
        run_load(lab, rows)
    elif which == 'confirm':
        run_confirm(lab, rows)
    elif which == 'recovery':
        run_recovery(lab, rows)
    elif which == 'encoder':
        run_encoder(lab, rows)
    elif which == 'fail':
        run_fail(lab, rows)
    elif which == 'cancel':
        run_cancel(lab, rows)
    elif which == 'arm':
        run_arm(lab, rows)
    else:
        raise SystemExit('unknown session ' + which)
    path = os.path.join(out, which + '.json')
    with open(path, 'w') as f:
        json.dump(rows, f, indent=2)
    print('saved', path, flush=True)


if __name__ == '__main__':
    main()
