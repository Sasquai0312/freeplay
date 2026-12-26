#!/usr/bin/env python3
"""GNI-1 Euclidean Fill on the virtual Play+.
TYPE Euclidean sits after Melodic Walk. PULSES is the Fill second row. Rotation stays 0.
The pattern is the Genesis Bresenham placement at rotate 0. Apply is the Fill key.
Undo is Shift+Back. Multi-track and noncontiguous cases write the native selection
object the Fill path reads; the single-track and no-selection cases use the pads.
usage: vdev_euclid.py <patched.ppf>
"""
import argparse
import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'vdev'))
sys.path.insert(0, HERE)
from vdev_slice import Device, boot_snapshot  # noqa: E402

APP = 0x20018c18
SCR = 0x81fff000
BTN_TOP, BTN_BOT, BTN_FILL, BTN_SHIFT, BTN_BACK = 0, 3, 1, 10, 7
SEL_PAIRS, SEL_TRACKS, SEL_COUNT = 0x04, 0x0c, 0x800
SP_FILTER, SP_NOTE, SP_START = 2, 6, 10  # track 1 is a sample track: param 10 is Sample Start
LEDOBJ = 0x20004d80


def hits(steps, pulses):
    if pulses <= 0 or steps <= 0:
        return []
    if pulses >= steps:
        return list(range(steps))
    bucket, out = 0, []
    for i in range(steps):
        bucket += pulses
        if bucket >= steps:
            bucket -= steps
            out.append(i)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ppf')
    a = ap.parse_args()
    work = os.environ.setdefault('VPLAY_DIR', os.path.join('/tmp', 'vplay-euclid'))
    os.makedirs(work, exist_ok=True)
    tag = hashlib.sha256(open(a.ppf, 'rb').read()).hexdigest()[:10]
    snap = os.path.join(work, f'{os.path.basename(a.ppf)}.{tag}.boot.snap')
    if not os.path.exists(snap):
        boot_snapshot(a.ppf, snap)
    results = []

    def check(name, ok, detail=''):
        results.append(bool(ok))
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f': {detail}' if detail and not ok else ''), flush=True)

    import hle
    d = Device(a.ppf, snap)
    s, vp = d.s, d.vp
    sym = {}
    for ln in open(os.path.join(os.path.dirname(a.ppf), 'link.map')):
        p = ln.split()
        if len(p) == 2 and p[0].startswith('0x'):
            sym[p[1]] = int(p[0], 16)
    hle.enable_audio(vp)

    def step(t, k):
        trk = vp.call_fn(sym['cfw_app_track'] | 1, APP, t, 0)
        return vp.call_fn(vp.r32(vp.r32(trk)), trk, k) if trk else 0

    def length(t):
        trk = vp.call_fn(sym['cfw_app_track'] | 1, APP, t, 0)
        return vp.call_fn(vp.r32(vp.r32(trk) + 4), trk) if trk else 0

    def on(t, k):
        st = step(t, k)
        return bool(st) and bool(vp.call_fn(vp.r32(vp.r32(st) + 0x0c), st) & 0xff)

    def param(t, k, pid):
        st = step(t, k)
        if not st:
            return None
        vp.mu.mem_write(SCR, b'\0\0')
        ok = vp.call_fn(vp.r32(vp.r32(st) + 0x18), st, pid, SCR) & 0xff
        if not ok:
            return None
        return struct.unpack('<h', bytes(vp.mu.mem_read(SCR, 2)))[0]

    def set_param(t, k, pid, val):
        st = step(t, k)
        vp.call_fn(vp.r32(vp.r32(st) + 0x10), st, pid, val)  # STEP_VT_SET_PARAM

    def locked_mask(t, k):
        st = step(t, k)
        return struct.unpack('<I', bytes(vp.mu.mem_read(st + 0x26, 4)))[0] & 0x7fffffff

    def ons(t, n):
        return [k for k in range(n) if on(t, k)]

    def turn(n):
        s.turn(n, after_ms=250)

    def fillx():
        vp.w32(SCR, 0)
        e = vp.call_fn(sym['cfw_pages_fillx'] | 1, SCR)
        return e, vp.r32(SCR)

    def close_screens():
        s.tap(BTN_BACK, after_ms=250)
        s.tap(BTN_BACK, after_ms=250)

    def open_fill():
        close_screens()
        s.tap(BTN_FILL, hold_ms=60, after_ms=500)

    def ensure_fill():
        open_fill()
        e, _ = fillx()
        if e == 0 and fillx()[0] == 0:
            # screen may have been closed by the previous apply; one more press opens it
            pass
        return fillx()

    def choose(pulses):
        open_fill()
        e, v = fillx()
        if e == 0:
            turn(20)  # stock types stop at Random+
            e, v = fillx()
        if e != 5:
            turn(5 - e if e else 5)
        e, v = fillx()
        check('Fill type is Euclidean', e == 5, f'type {e} pulses {v}')
        s.tap(BTN_BOT, after_ms=200)
        _, v = fillx()
        turn(int(pulses) - int(v))
        s.run_ms(200)  # the page tick clamps the stored value
        e, v = fillx()
        shown = v if v < 65 else 64
        check(f'PULSES set to {pulses}', e == 5 and shown == min(pulses, 64), f'type {e} pulses {v}')
        s.tap(BTN_TOP, after_ms=200)

    def apply():
        s.tap(BTN_FILL, hold_ms=60, after_ms=700)

    def shift_back():
        vp.inputs.button(BTN_SHIFT, 0)
        s.run_ms(80)
        s.tap(BTN_BACK, after_ms=300)
        vp.inputs.button(BTN_SHIFT, 1)
        s.run_ms(200)

    def undo_until(pred, limit=6):
        close_screens()
        n = 0
        while n < limit and not pred():
            shift_back()
            n += 1
            print('undo step', n, pattern(0, 16), flush=True)
        return pred()

    def clear_sel():
        pairs = vp.r32(d.sel + SEL_PAIRS)
        vp.w32(pairs + SEL_COUNT, 0)
        vp.w32(d.sel + SEL_TRACKS, 0)

    def select_tracks(mask):
        clear_sel()
        vp.w32(d.sel + SEL_TRACKS, mask)

    def select_steps(pairs_):
        clear_sel()
        blob = vp.r32(d.sel + SEL_PAIRS)
        for i, (t, k) in enumerate(pairs_):
            vp.mu.mem_write(blob + 2 * i, bytes([t & 0xff, k & 0xff]))
        vp.w32(blob + SEL_COUNT, len(pairs_))

    def dirty():
        a = vp.r32(d.ctrl + 0x1c)
        b = vp.r32(d.ctrl + 0x24)
        return (vp.mu.mem_read(a + 0x1c4, 1)[0], vp.mu.mem_read(b + 0x24, 1)[0])

    def clear_dirty():
        a = vp.r32(d.ctrl + 0x1c)
        b = vp.r32(d.ctrl + 0x24)
        vp.mu.mem_write(a + 0x1c4, b'\0')
        vp.mu.mem_write(b + 0x24, b'\0')

    def led_lit(col, row=0):
        buf = vp.r32(LEDOBJ + 8)
        raw = bytes(vp.mu.mem_read(buf + (row * 20 + col) * 0x30, 0x30))

        def ch(o):
            v = 0
            for i in range(1, 9):
                v = (v << 1) | (raw[o + i] == 7)
            return v
        return ch(0x10) | ch(0) | ch(0x20)

    def pattern(t, n):
        return [(on(t, k), param(t, k, SP_NOTE), param(t, k, SP_START), param(t, k, SP_FILTER), locked_mask(t, k))
                for k in range(n)]

    s.run_ms(300)
    s.pad(0, 19, hold_ms=40, after_ms=300)  # track 1
    check('default track 1 length is 16', length(0) == 16, str(length(0)))

    # Track length is edited from the home page, before Fill takes the knobs.
    s.touch(10)
    s.run_ms(400)
    s.knob(10, 80, after_ms=600)
    check('track length reaches 64', length(0) == 64, str(length(0)))
    if length(0) == 64:
        choose(7)
        select_tracks(1 << 0)
        apply()
        check('7 pulses on 64 steps', ons(0, 64) == hits(64, 7), str(ons(0, 64)))
        check('steps past 16 are included', any(k >= 16 for k in ons(0, 64)), str(ons(0, 64)))
    s.touch(10)
    s.run_ms(400)
    s.knob(10, -32, after_ms=500)
    check('track length set to 32', length(0) == 32, str(length(0)))
    if length(0) == 32:
        choose(5)
        select_tracks(1 << 0)
        apply()
        check('5 pulses on 32 steps', ons(0, 32) == hits(32, 5), str(ons(0, 32)))
        past = [k for k in range(32, 64) if on(0, k)]
        check('steps past the shortened length keep their stored triggers',
              past == [k for k in hits(64, 7) if k >= 32], str(past))

    # Fill leaves the length knob on another page. Reload the boot snapshot for the 16-step contract.
    d = Device(a.ppf, snap)
    s, vp = d.s, d.vp
    hle.enable_audio(vp)
    s.run_ms(300)
    s.pad(0, 19, hold_ms=40, after_ms=300)
    check('reloaded track 1 length is 16', length(0) == 16, str(length(0)))

    # Undo is checked before any zero-pulse clear. A fill that follows an all-off
    # track does not undo back to that all-off pattern; pad-clearing every step
    # and then applying Bassline shows the same native undo result.
    pre = pattern(0, 16)
    choose(5)
    select_tracks(1 << 0)
    apply()
    restored = undo_until(lambda: pattern(0, 16) == pre, limit=2)
    check('Shift+Back restores the pattern from before one Euclidean apply', restored, str(pattern(0, 16)))

    # zero pulses clears track 1 and leaves track 2 alone
    s.pad(0, 0, hold_ms=40, after_ms=200)
    before_t2 = pattern(1, 16)
    choose(0)
    select_tracks(1 << 0)
    clear_dirty()
    apply()
    check('zero pulses: track 1 all off', ons(0, 16) == [], str(ons(0, 16)))
    check('zero pulses: track 2 unchanged', pattern(1, 16) == before_t2, str(pattern(1, 16)))
    da, db = dirty()
    check('Euclidean apply sets the project dirty flags', da == 1 and db == 1, f'{da} {db}')

    choose(5)
    select_tracks(1 << 0)
    apply()
    want = hits(16, 5)
    check('5 pulses on 16 steps', ons(0, 16) == want, f'{ons(0, 16)} want {want}')
    s.run_ms(400)
    lit_on = led_lit(want[0])
    lit_off = led_lit(0 if 0 not in want else 1)
    check('pad LEDs follow the filled steps', lit_on and not lit_off, f'on {lit_on:#x} off {lit_off:#x}')

    choose(5)
    select_tracks(1 << 0)
    apply()
    check('second apply is deterministic', ons(0, 16) == want, str(ons(0, 16)))

    stay = want[0]
    set_param(0, stay, SP_NOTE, 62)
    set_param(0, stay, SP_START, 40)
    set_param(0, stay, SP_FILTER, -12)
    note_before = param(0, stay, SP_NOTE)
    start_before = param(0, stay, SP_START)
    filter_before = param(0, stay, SP_FILTER)
    mask_before = locked_mask(0, stay)
    check('stay-on locks were written',
          note_before == 62 and start_before == 40 and filter_before == -12,
          f'note {note_before} start {start_before} filter {filter_before}')
    choose(5)
    select_tracks(1 << 0)
    apply()
    check('step that stays on keeps note, sample start and filter lock',
          on(0, stay) and param(0, stay, SP_NOTE) == 62 and param(0, stay, SP_START) == 40
          and param(0, stay, SP_FILTER) == -12 and locked_mask(0, stay) == mask_before,
          f'on {on(0, stay)} note {param(0, stay, SP_NOTE)} start {param(0, stay, SP_START)} '
          f'filter {param(0, stay, SP_FILTER)} mask {locked_mask(0, stay):#x}')

    off = next(k for k in range(16) if k not in want)
    if not on(0, off):
        s.pad(0, off, hold_ms=40, after_ms=150)
    set_param(0, off, SP_NOTE, 67)
    set_param(0, off, SP_FILTER, 9)
    stored = param(0, off, SP_NOTE)
    stored_filter = param(0, off, SP_FILTER)
    stored_mask = locked_mask(0, off)
    check('turned-off locks were written', stored == 67 and stored_filter == 9,
          f'note {stored} filter {stored_filter}')
    choose(5)
    select_tracks(1 << 0)
    apply()
    check('step turned off keeps its stored note and filter lock',
          (not on(0, off)) and param(0, off, SP_NOTE) == 67 and param(0, off, SP_FILTER) == 9
          and locked_mask(0, off) == stored_mask,
          f'on {on(0, off)} note {param(0, off, SP_NOTE)} filter {param(0, off, SP_FILTER)}')

    choose(16)
    select_tracks(1 << 0)
    apply()
    check('16 pulses: every step on', ons(0, 16) == list(range(16)), str(ons(0, 16)))
    check('re-enabled step takes stock Fill defaults',
          on(0, off) and param(0, off, SP_NOTE) != 67 and param(0, off, SP_NOTE) is not None,
          f'note {param(0, off, SP_NOTE)} filter {param(0, off, SP_FILTER)} mask {locked_mask(0, off):#x}')

    choose(40)
    select_tracks(1 << 0)
    apply()
    check('pulses above the length clamp to full', ons(0, 16) == list(range(16)), str(ons(0, 16)))

    choose(1)
    select_tracks(1 << 0)
    apply()
    check('one pulse lands on the last step', ons(0, 16) == hits(16, 1), str(ons(0, 16)))

    choose(0)
    select_tracks((1 << 0) | (1 << 1) | (1 << 2))
    apply()
    before3 = pattern(2, 16)
    choose(4)
    select_tracks((1 << 0) | (1 << 1))
    apply()
    check('multi-track: track 1', ons(0, 16) == hits(16, 4), str(ons(0, 16)))
    check('multi-track: track 2', ons(1, 16) == hits(16, 4), str(ons(1, 16)))
    check('multi-track: track 3 untouched', pattern(2, 16) == before3, str(pattern(2, 16)))

    choose(0)
    select_tracks(1 << 0)
    apply()
    close_screens()
    s.pad(0, 1, hold_ms=40, after_ms=150)
    held = on(0, 1)
    held_note = param(0, 1, SP_NOTE)
    choose(2)
    select_steps([(0, 5), (0, 0), (0, 2)])
    apply()
    sel_hits = [k for k, pos in zip([0, 2, 5], range(3)) if pos in hits(3, 2)]
    check('noncontiguous selection uses sorted step order',
          [k for k in (0, 2, 5) if on(0, k)] == sel_hits,
          f'ons {[k for k in (0, 2, 5) if on(0, k)]} want {sel_hits}')
    check('unselected step keeps its on state and note', on(0, 1) == held and param(0, 1, SP_NOTE) == held_note,
          f'on {on(0, 1)} note {param(0, 1, SP_NOTE)}')

    choose(0)
    select_tracks(1 << 0)
    apply()
    close_screens()
    s.pad(0, 4, hold_ms=40, after_ms=200)  # tapping a step clears the stock selection
    clear_sel()
    choose(3)
    clear_sel()
    apply()
    check('no selection falls back to the current track', ons(0, 16) == hits(16, 3), str(ons(0, 16)))

    vp.inputs.button(BTN_SHIFT, 0)
    s.run_ms(60)
    s.tap(2, after_ms=200)
    vp.inputs.button(BTN_SHIFT, 1)
    s.run_ms(200)
    s.pad(0, 19, hold_ms=40, after_ms=300)  # track 9
    n9 = length(8)
    choose(0)
    select_tracks(1 << 8)
    apply()
    choose(5)
    select_tracks(1 << 8)
    apply()
    check('synth/MIDI track 9 uses its own length', ons(8, n9) == hits(n9, min(5, n9)),
          f'len {n9} ons {ons(8, n9)}')

    k = hits(n9, min(5, n9))[0] if n9 else 0
    was = on(8, k)
    s.pad(0, k % 16, hold_ms=40, after_ms=200)
    check('a later pad tap still edits a filled step', on(8, k) != was, f'was {was} now {on(8, k)}')

    print(f'{sum(results)}/{len(results)} passed')
    sys.exit(0 if all(results) else 1)


if __name__ == '__main__':
    main()
