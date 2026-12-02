#!/usr/bin/env python3
"""G6D scale-source and seed-acceleration checks on one booted image.

  VPLAY_SNAP=<image>.snap VPLAY_DIR=<private> \\
    python3 research/g6d/diagnostics/g6d_scale_seed.py <image.ppf>
"""
from __future__ import annotations

import os
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [
    os.path.join(ROOT, 'cfw', 'vdev'),
    os.path.join(ROOT, 'cfw', 'tests'),
    os.path.join(ROOT, 'research', 'g5c_2', 'diagnostics'),
]
from g5c2_interact import (  # noqa: E402
    BTN_BACK, BTN_BOT, BTN_CLICK, BTN_SHIFT, BTN_TOP, H, MIDI, NOTE, OFF_LAB,
    OFF_LEN, OFF_NEV, OFF_PARAM, OFF_RECOVERY, OFF_ST,
)

FW_NEW = 0x600AAB64
FW_MILLIS = 0x200064C8
CHORD_IN_SCALE = 0x6010D07C
OFF_ROOT, OFF_SCALE, OFF_SEED = 11, 12, 36
OFF_CMODE, OFF_CFIXED = 3129, 3130
OFF_CID, OFF_EVENTS = 3134, 464
OFF_SEED_MS, OFF_CSRC = 3200, 3204
OFF_EVO = 2028
LAB_CHORD = 6
CHORD = 10


def main():
    ppf = sys.argv[1]
    snap = os.environ['VPLAY_SNAP']
    results = []

    def check(name, ok, detail=''):
        results.append(bool(ok))
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f': {detail}' if detail else ''), flush=True)

    h = H(ppf, snap)
    vp = h.vp
    app = vp.profile['app']
    proj = struct.unpack('<I', bytes(vp.mu.mem_read(app + 0x4430, 4)))[0]

    def native():
        sc, rt = struct.unpack('<II', bytes(vp.mu.mem_read(proj + 0x1e4, 8)))
        filt = vp.mu.mem_read(proj + 0x1f8, 1)[0]
        return sc, rt, filt

    def set_native(scale, root, filt):
        vp.mu.mem_write(proj + 0x1e4, struct.pack('<I', scale))
        vp.mu.mem_write(proj + 0x1e8, struct.pack('<I', root))
        vp.mu.mem_write(proj + 0x1f8, bytes([filt]))

    def chord_fit(scale, root, note, cid):
        pair = vp.call_fn(FW_NEW, 8) & 0xFFFFFFFF
        vp.mu.mem_write(pair, struct.pack('<II', scale, root))
        return vp.call_fn(CHORD_IN_SCALE, pair, note, cid) & 0xFFFFFFFF

    check('native major contains C major', chord_fit(2, 0, 60, 3) == 1)
    check('native minor rejects C major', chord_fit(1, 0, 60, 3) == 0)
    check('C minor quality is outside C major', chord_fit(2, 0, 60, 4) == 0)
    check('C minor quality fits C minor', chord_fit(1, 0, 60, 4) == 1)
    check('voices: C major root is in C minor but the chord is not',
          chord_fit(1, 0, 60, 3) == 0)
    check('chromatic accepts C major', chord_fit(0, 0, 60, 3) == 1)
    check('D tonic rejects a C major chord', chord_fit(2, 2, 60, 3) == 0)
    check('D tonic accepts a D major chord', chord_fit(2, 2, 62, 3) == 1)

    h.arm()
    h.open_genesis()
    h.use_midi()

    def seed():
        return struct.unpack('<H', h.rb(OFF_SEED, 2))[0]

    def set_seed(value):
        vp.mu.mem_write(h.base + OFF_SEED, struct.pack('<H', value))
        vp.mu.mem_write(h.base + OFF_SEED_MS, struct.pack('<I', 0))

    def go(lab):
        for _ in range(10):
            if h.u8(OFF_LAB) == lab and h.u8(OFF_ST) == 0:
                return True
            if h.u8(OFF_ST) != 0:
                h.tap(BTN_BACK, 140)
            else:
                h.tap(BTN_TOP, 160)
        return h.u8(OFF_LAB) == lab and h.u8(OFF_ST) == 0

    def focus(label):
        return h.focus(label, 52)

    def step_note():
        if not h.d.is_on(MIDI, 0):
            return None
        return h.d.param(MIDI, 0, NOTE)

    def generate(shift=False):
        before = native()
        note = step_note()
        if shift:
            vp.inputs.button(BTN_SHIFT, 0)
            h.d.s.run_ms(20)
        m = h.mark()
        h.tap(BTN_CLICK, 450)
        if shift:
            vp.inputs.button(BTN_SHIFT, 1)
            h.d.s.run_ms(20)
        shown = h.since(m)
        return before, native(), shown, note, step_note()

    saved = native()
    # 13. Single-step seed on every lab. 9-12. Acceleration on Melody.
    labs_ok = True
    for lab in range(7):
        if not go(lab):
            labs_ok = False
            break
        if not focus('Seed'):
            labs_ok = False
            break
        s0 = seed()
        h.d.s.turn(1, after_ms=400)
        if seed() != (s0 + 1) & 0xFFFF:
            labs_ok = False
            print(f'  lab {lab} seed {s0} -> {seed()}', flush=True)
            break
    check('13 slow seed step on all seven labs', labs_ok, f'lab {h.u8(OFF_LAB)} seed {seed()}')

    go(0)
    focus('Seed')
    s0 = seed()
    note0 = step_note()
    evo0 = bytes(vp.mu.mem_read(h.base + OFF_EVO, 128))
    h.d.s.turn(1, after_ms=30)
    h.d.s.turn(1, after_ms=40)
    fast = seed()
    check('9 fast positive seed step', fast - s0 == 1001, f'{s0} -> {fast}')
    h.d.s.turn(-1, after_ms=30)
    check('9 direction change is a single step', seed() == fast - 1, seed())
    h.d.s.turn(-1, after_ms=30)
    check('9 fast negative seed step', seed() == fast - 1 - 1000, seed())
    s1 = seed()
    h.d.s.run_ms(400)
    h.d.s.turn(1, after_ms=40)
    check('12 acceleration resets after a pause', seed() == (s1 + 1) & 0xFFFF, seed())
    h.d.s.run_ms(400)
    base = seed()
    h.d.s.turn(1, after_ms=140)
    h.d.s.turn(1, after_ms=40)
    check('moderate gap steps by 10', seed() == base + 11, seed())
    h.d.s.run_ms(400)
    base = seed()
    h.d.s.turn(1, after_ms=70)
    h.d.s.turn(1, after_ms=40)
    check('fast gap steps by 100', seed() == base + 101, seed())
    check('seed edit leaves the native step', step_note() == note0, (note0, step_note()))
    check('seed edit leaves the committed register prefix',
          bytes(vp.mu.mem_read(h.base + OFF_EVO, 128)) == evo0)

    set_seed(65530)
    focus('Seed')
    h.d.s.turn(1, after_ms=30)
    h.d.s.turn(1, after_ms=30)
    check('11 seed clamps at 65535', seed() == 65535, seed())
    h.d.s.turn(1, after_ms=30)
    check('11 seed stays at 65535', seed() == 65535, seed())
    set_seed(5)
    h.d.s.turn(-1, after_ms=30)
    h.d.s.turn(-1, after_ms=30)
    check('11 seed clamps at 0', seed() == 0, seed())

    focus('Dens')
    dens = h.u8(9)
    h.d.s.turn(-1, after_ms=25)
    h.d.s.turn(-1, after_ms=25)
    check('other parameters stay single-step', h.u8(9) == dens - 2, (dens, h.u8(9)))
    focus('Seed')
    s2 = seed()
    vp.inputs.button(BTN_SHIFT, 0)
    h.d.s.run_ms(20)
    h.d.s.turn(1, after_ms=30)
    vp.inputs.button(BTN_SHIFT, 1)
    h.d.s.run_ms(20)
    check('shift turn changes parameter and not the seed', seed() == s2 and h.u8(OFF_PARAM) != 3,
          (seed(), h.u8(OFF_PARAM)))

    # Explicit seed, then Generate twice, then Regenerate.
    go(0)
    focus('Seed')
    set_seed(100)
    h.d.s.turn(1, after_ms=400)
    chosen = seed()
    before, after, shown, n0, n1 = generate()
    nev = h.u8(OFF_NEV)
    ev = bytes(vp.mu.mem_read(h.base + OFF_EVENTS, max(nev, 1) * 12))
    first = struct.unpack_from('<IBBBBI', ev, 0)[1] if nev else None
    h.tap(BTN_BACK, 150)
    before2, after2, shown2, _, _ = generate()
    nev2 = h.u8(OFF_NEV)
    ev2 = bytes(vp.mu.mem_read(h.base + OFF_EVENTS, max(nev2, 1) * 12))
    second = struct.unpack_from('<IBBBBI', ev2, 0)[1] if nev2 else None
    check('14 generate uses the selected seed', h.u8(OFF_ST) == 1 and first == second and chosen == 101,
          (chosen, first, second, h.u8(OFF_ST)))
    check('generate leaves native harmonic bytes', before == after == before2 == after2, (before, after))
    check('seed edit and generate leave the step', n0 == n1, (n0, n1))
    h.tap(BTN_BACK, 150)
    s_before = seed()
    _, _, shown3, _, _ = generate(shift=True)
    check('14 regenerate still changes the seed and previews',
          seed() != s_before and h.u8(OFF_ST) == 1 and 'Preview' in shown3, (s_before, seed(), shown3[:6]))
    h.tap(BTN_BACK, 140)

    # Scale matrix. Enter Chords after the project is set so Native can inherit.
    def enter_chords():
        go(0)
        return go(LAB_CHORD)

    def chord_generate():
        return generate()

    # 1. Filter off, custom, conflicting scales.
    set_native(2, 0, 0)
    enter_chords()
    h.poke(OFF_CSRC, bytes([1]))
    h.poke(OFF_SCALE, bytes([2]))
    h.poke(OFF_ROOT, bytes([60]))
    h.poke(OFF_CMODE, bytes([0]))
    before, after, shown, _, _ = chord_generate()
    check('1 filter off allows a conflicting custom scale',
          h.u8(OFF_ST) == 1 and h.u8(OFF_SCALE) == 2 and before == after, (h.u8(OFF_ST), shown[:4], before, after))
    h.tap(BTN_BACK, 140)

    # 2 and 5. Selecting Native inherits a mapped scale. Custom from the
    # previous case stays until that selection.
    set_native(2, 0, 1)
    enter_chords()
    if h.u8(OFF_CSRC) != 0:
        focus('Src')
        h.d.s.turn(-1, after_ms=80)
    check('5 native source inherits major', h.u8(OFF_CSRC) == 0 and h.u8(OFF_SCALE) == 1 and h.u8(OFF_ROOT) == 60,
          (h.u8(OFF_CSRC), h.u8(OFF_SCALE), h.u8(OFF_ROOT)))
    before, after, shown, _, _ = chord_generate()
    check('2 filter on and a matching inherited scale previews',
          h.u8(OFF_ST) == 1 and 'Preview' in shown and before == after, (h.u8(OFF_ST), h.u8(OFF_SCALE), before, after))
    h.tap(BTN_BACK, 140)

    # 3 and 7. Custom conflict with the filter on.
    h.poke(OFF_CSRC, bytes([1]))
    h.poke(OFF_SCALE, bytes([2]))
    h.poke(OFF_ROOT, bytes([60]))
    before, after, shown, _, _ = chord_generate()
    check('3 filter on rejects a conflicting custom scale',
          h.u8(OFF_ST) == 2 and h.u8(OFF_NEV) == 0 and 'Scale mismatch' in shown and before == after,
          (h.u8(OFF_ST), h.u8(OFF_NEV), shown[:6], before, after))
    h.tap(BTN_BACK, 140)

    # 4. Roots.
    set_native(2, 2, 1)
    h.poke(OFF_CSRC, bytes([1]))
    h.poke(OFF_SCALE, bytes([1]))
    h.poke(OFF_ROOT, bytes([60]))
    before, after, shown, _, _ = chord_generate()
    check('4 a different tonic is a mismatch when the filter is on',
          h.u8(OFF_ST) == 2 and 'Scale mismatch' in shown and before == after, shown[:4])
    h.tap(BTN_BACK, 140)
    h.poke(OFF_ROOT, bytes([62]))
    before, after, shown, _, _ = chord_generate()
    check('4 a matching tonic previews', h.u8(OFF_ST) == 1 and before == after, (h.u8(OFF_ST), h.u8(OFF_ROOT)))
    h.tap(BTN_BACK, 140)

    # Fixed qualities. Native C minor, filter on.
    set_native(1, 0, 1)
    h.poke(OFF_CSRC, bytes([1]))
    h.poke(OFF_SCALE, bytes([2]))
    h.poke(OFF_ROOT, bytes([60]))
    h.poke(OFF_CMODE, bytes([2]))
    h.poke(OFF_CFIXED, bytes([3]))
    before, after, shown, _, _ = chord_generate()
    check('fixed major is outside C minor', h.u8(OFF_ST) == 2 and 'Scale mismatch' in shown and before == after,
          shown[:4])
    h.tap(BTN_BACK, 140)
    h.poke(OFF_CFIXED, bytes([4]))
    before, after, shown, _, _ = chord_generate()
    check('fixed minor fits C minor', h.u8(OFF_ST) == 1 and 'Scale mismatch' not in shown and before == after,
          (h.u8(OFF_ST), shown[:4]))
    h.tap(BTN_BACK, 140)

    # 6. Independent custom scale while the filter is off, including an unmapped native scale.
    set_native(26, 0, 0)
    h.poke(OFF_CSRC, bytes([1]))
    h.poke(OFF_CMODE, bytes([0]))
    h.poke(OFF_SCALE, bytes([1]))
    before, after, shown, _, _ = chord_generate()
    check('6 custom scale is independent while the filter is off',
          h.u8(OFF_ST) == 1 and h.u8(OFF_SCALE) == 1 and before == after, (before, after))
    h.tap(BTN_BACK, 140)
    h.poke(OFF_CSRC, bytes([0]))
    before, after, shown, _, _ = chord_generate()
    check('unmapped native scale is not inherited',
          h.u8(OFF_ST) == 2 and 'Scale mismatch' in shown and before == (26, 0, 0) and before == after,
          (h.u8(OFF_ST), shown[:4], before, after))
    h.tap(BTN_BACK, 140)

    # 8. Turning Root leaves Native and does not write the project.
    set_native(2, 0, 1)
    enter_chords()
    check('re-entry inherits again', h.u8(OFF_CSRC) == 0 and h.u8(OFF_SCALE) == 1)
    focus('Root')
    before = native()
    h.d.s.turn(1, after_ms=80)
    check('8 an explicit root edit selects Custom and keeps the project',
          h.u8(OFF_CSRC) == 1 and native() == before, (h.u8(OFF_CSRC), h.u8(OFF_ROOT), native()))

    # Melody is not gated by the chord filter.
    set_native(1, 0, 1)
    go(0)
    h.poke(OFF_SCALE, bytes([1]))
    before, after, shown, _, _ = generate()
    check('melody ignores the chord filter', h.u8(OFF_ST) == 1 and 'Scale mismatch' not in shown and before == after,
          h.u8(OFF_ST))
    h.tap(BTN_BACK, 120)

    # 16. Recovery lock survives a seed edit and still blocks Apply.
    go(0)
    h.poke(OFF_RECOVERY, bytes([1]))
    focus('Seed')
    h.d.s.turn(1, after_ms=400)
    m = h.mark()
    h.tap(BTN_BOT, 200)
    check('16 recovery lock survives seed edits',
          h.u8(OFF_RECOVERY) == 1 and 'Recovery required' in h.since(m), h.since(m)[:4])
    h.poke(OFF_RECOVERY, bytes([0]))

    # 15. Exact preview Apply under a matching native scale.
    set_native(2, 0, 1)
    for i in range(16):
        if h.d.is_on(MIDI, i):
            h.d.toggle(MIDI, i)
    h.poke(OFF_CSRC, bytes([0]))
    enter_chords()
    check('15 preview starts from the inherited scale',
          h.u8(OFF_CSRC) == 0 and h.u8(OFF_SCALE) == 1 and h.u8(OFF_ROOT) == 60,
          (h.u8(OFF_CSRC), h.u8(OFF_SCALE), h.u8(OFF_ROOT)))
    before, after, shown, _, _ = generate()
    nev = h.u8(OFF_NEV)
    raw = bytes(vp.mu.mem_read(h.base + OFF_EVENTS, nev * 12))
    cids = bytes(vp.mu.mem_read(h.base + OFF_CID, nev))
    expect = []
    for i in range(nev):
        tick, note, _v, _c, _p, _d = struct.unpack_from('<IBBBBI', raw, i * 12)
        expect.append((tick // 480, note, cids[i]))
    h.tap(BTN_BOT, 400)
    got = []
    for i in range(16):
        if h.d.is_on(MIDI, i):
            got.append((i, h.d.param(MIDI, i, NOTE), h.d.param(MIDI, i, CHORD)))
    check('15 exact preview apply', h.u8(OFF_ST) == 0 and got == expect and before == after,
          (h.u8(OFF_ST), got[:4], expect[:4], before, after))

    # Accelerated seed, then Generate, on the chord lab as well.
    h.tap(BTN_BACK, 80) if h.u8(OFF_ST) else None
    go(LAB_CHORD)
    focus('Seed')
    s0 = seed()
    h.d.s.turn(1, after_ms=30)
    h.d.s.turn(1, after_ms=30)
    check('14 chord lab seed also accelerates', seed() == (s0 + 1 + 1000) & 0xFFFF, (s0, seed()))
    before, after, shown, n0, n1 = generate()
    check('14 generate after an accelerated seed leaves the project',
          h.u8(OFF_ST) == 1 and before == after and n0 == n1, (h.u8(OFF_ST), before, after))

    failed = sum(1 for ok in results if not ok)
    print(f'{len(results) - failed}/{len(results)} passed', flush=True)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
