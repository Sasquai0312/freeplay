#!/usr/bin/env python3
"""GNI-2A undo probe. Offline virtual Play+ only.

usage: undo_probe.py <image.ppf> <stock|freeplay|euclid> [--snap PATH]
"""
import argparse
import hashlib
import os
import sys

ROOT = '/agent/repos/freeplay'
sys.path.insert(0, os.path.join(ROOT, 'cfw', 'vdev'))
sys.path.insert(0, os.path.join(ROOT, 'cfw', 'tests'))
from vdev_slice import Device, boot_snapshot  # noqa: E402

BTN_FILL, BTN_SHIFT, BTN_BACK, BTN_BOT, BTN_TOP = 1, 10, 7, 3, 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ppf')
    ap.add_argument('mode', choices=('stock', 'freeplay', 'euclid'))
    ap.add_argument('--snap')
    a = ap.parse_args()
    work = os.environ.setdefault('VPLAY_DIR', '/tmp/gni2a-undo')
    os.makedirs(work, exist_ok=True)
    tag = hashlib.sha256(open(a.ppf, 'rb').read()).hexdigest()[:10]
    snap = a.snap or os.path.join(work, f'{os.path.basename(a.ppf)}.{tag}.boot.snap')
    if not os.path.exists(snap):
        boot_snapshot(a.ppf, snap)

    import hle
    d = Device(a.ppf, snap)
    s, vp = d.s, d.vp
    hle.enable_audio(vp)

    def on(t, k):
        return bool(d.is_on(t, k))

    def pattern(t=0, n=16):
        # on-steps, plus the stored note of every step: an all-off pattern can
        # keep notes that the boot pattern does not have.
        ons = tuple(k for k in range(n) if on(t, k))
        notes = tuple(d.param(t, k, 6) for k in range(n))
        return ons, notes

    def close_screens():
        s.tap(BTN_BACK, after_ms=250)
        s.tap(BTN_BACK, after_ms=250)

    def open_fill():
        close_screens()
        s.tap(BTN_FILL, hold_ms=60, after_ms=500)

    def turn(n):
        if n:
            s.turn(n, after_ms=250)

    def apply():
        s.tap(BTN_FILL, hold_ms=60, after_ms=700)

    def shift_back():
        close_screens()
        vp.inputs.button(BTN_SHIFT, 0)
        s.run_ms(80)
        s.tap(BTN_BACK, after_ms=300)
        vp.inputs.button(BTN_SHIFT, 1)
        s.run_ms(250)

    def to_random_plus():
        # Stock consumes upward turns only while the type is below Random+.
        # Once Random+ is showing, one positive encoder event enters the FreePlay
        # types, so first walk down to Beat and only then climb.
        open_fill()
        turn(-8)
        turn(-12)
        turn(20)

    def choose_stock_random():
        to_random_plus()

    def choose_freeplay(kind):
        to_random_plus()
        steps = {'run': 1, 'harm': 2, 'bass': 3, 'walk': 4, 'euclid0': 5, 'euclid5': 5}[kind]
        turn(steps)
        if kind.startswith('euclid'):
            s.tap(BTN_BOT, after_ms=200)
            # a type change stores 0; Euclidean pulses are the second row
            turn(0 if kind == 'euclid0' else 5)
            s.tap(BTN_TOP, after_ms=200)
        elif kind == 'walk':
            s.tap(BTN_BOT, after_ms=200)
            turn(20)
            s.tap(BTN_TOP, after_ms=200)

    def pad_clear():
        close_screens()
        s.pad(0, 19, hold_ms=40, after_ms=200)
        for k in range(16):
            if on(0, k):
                s.pad(0, k, hold_ms=40, after_ms=120)
        # a pad tap selects that step; Fill with a step selection would not
        # rewrite the whole track. Select the track again and drop step pairs.
        s.pad(0, 19, hold_ms=40, after_ms=200)
        pairs = vp.r32(d.sel + 0x04)
        vp.w32(pairs + 0x800, 0)
        vp.w32(d.sel + 0x0c, 1)

    def show(label):
        print(f'{label}: {list(pattern())}', flush=True)

    s.run_ms(300)
    s.pad(0, 19, hold_ms=40, after_ms=300)
    show('boot')

    if a.mode == 'stock':
        choose_stock_random()
        apply()
        first = pattern()
        show('after first stock Random+')
        # Random+ can repeat the same on-steps. Use stock Bass, one type below
        # Random, so the second pattern differs and undo has something to restore.
        open_fill()
        turn(-8)
        turn(-12)
        turn(7)  # stock Euclidean, counted up from Beat
        apply()
        second = pattern()
        show('after stock Bass')
        shift_back()
        show('after undo of second stock Random+')
        print('STOCK_NORMAL_UNDO', pattern() == first, 'first', list(first), 'second', list(second), flush=True)

        choose_stock_random()
        apply()
        before = pattern()
        show('pattern before pad clear')
        pad_clear()
        cleared = pattern()
        show('after pad clear')
        open_fill()
        turn(-8)
        turn(-12)
        turn(7)  # stock Euclidean
        apply()
        show('after stock Euclidean following pad clear')
        shift_back()
        after = pattern()
        show('after undo of Random+ that followed pad clear')
        print('STOCK_ALLOFF_UNDO restored_alloff', after == cleared,
              'restored_boot', after[0] == tuple(),
              'restored_before_clear', after == before, flush=True)
        return

    choose_freeplay('run')
    apply()
    run = pattern()
    show('after Scale Run')
    choose_freeplay('bass')
    apply()
    bass = pattern()
    show('after Bassline')
    shift_back()
    show('after undo of Bassline')
    print('FP_NORMAL_UNDO', pattern() == run, 'run', run, 'bass', bass, flush=True)

    choose_freeplay('run')
    apply()
    show('Scale Run before pad clear')
    pad_clear()
    cleared = pattern()
    show('after pad clear')
    choose_freeplay('bass')
    apply()
    show('Bassline after pad clear')
    shift_back()
    after = pattern()
    show('after undo of Bassline that followed pad clear')
    print('FP_ALLOFF_UNDO restored_alloff', after == cleared,
          'restored_boot_ons', after[0] == tuple(), flush=True)

    if a.mode != 'euclid':
        return

    choose_freeplay('euclid5')
    apply()
    five = pattern()
    show('Euclidean 5')
    shift_back()
    show('undo of one Euclidean 5')
    print('EUCLID_SINGLE_UNDO', pattern()[0] == tuple(), 'after', pattern(), 'five', five, flush=True)

    choose_freeplay('euclid5')
    apply()
    five = pattern()
    show('Euclidean 5 again')
    choose_freeplay('euclid0')
    apply()
    zero = pattern()
    show('Euclidean 0')
    choose_freeplay('euclid5')
    apply()
    show('Euclidean 5 after zero')
    shift_back()
    after = pattern()
    show('undo after Euclidean 0 then 5')
    print('EUCLID_ALLOFF_UNDO restored_zero', after == zero,
          'restored_five', after == five,
          'restored_boot_ons', after[0] == tuple(), flush=True)


if __name__ == '__main__':
    main()
