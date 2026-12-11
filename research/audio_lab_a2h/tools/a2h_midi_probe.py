#!/usr/bin/env python3
"""A2H §11 probe: what MIDI output the virtual Play+ exposes while a MIDI track plays.

Emulator only. Plays a disposable MIDI track (steps written with the stock fw_step_toggle and the step
setters) with the audio clock enabled, and records:
  - every CPU write to the LPUART1..8 DATA registers (DIN MIDI leaves through an LPUART on the
    i.MX RT1062; the vdev has no UART TX model beyond TDRE/TC status bits),
  - the LPUART CTRL/BAUD register files restored from the boot snapshot (TE, TDMAE),
  - calls of the stock USB MIDI transmit routine (stubbed by the vdev when no USB device exists).

usage: a2h_midi_probe.py PPF BOOT_SNAP --out DIR"""
import argparse
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'cfw', 'vdev'), os.path.join(ROOT, 'cfw', 'tests'),
                os.path.join(ROOT, 'research', 'g5c_2', 'diagnostics')]
from unicorn import arm_const as A  # noqa: E402

LPUART = [0x40184000 + k * 0x4000 for k in range(8)]
BAUD, STAT, CTRL, DATA = 0x10, 0x14, 0x18, 0x1C
USB_MIDI_TX = 0x600c6688
BTN_PLAY = 8
SET_PARAM = 0x10


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ppf')
    ap.add_argument('snap')
    ap.add_argument('--out', required=True)
    ap.add_argument('--uart-irq', action='store_true', help='enable the LPUART4 transmit-completion model')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    import hle
    import g5c2_interact as gi
    h = gi.H(a.ppf, a.snap)
    vp, d, s = h.vp, h.d, h.d.s
    regs = {f'LPUART{k + 1}': {n: vp.mmio_w.get(b + o, 0) for n, o in (('BAUD', BAUD), ('CTRL', CTRL))}
            for k, b in enumerate(LPUART)}
    tx, usb = [], []

    def on_data(vp_, addr, size, value):
        tx.append(dict(ms=vp_.ms, uart=LPUART.index(addr - DATA) + 1, byte=value & 0xFF))
    for b in LPUART:
        vp.write_rules[b + DATA] = on_data
    ctrl_w = []

    def on_ctrl(vp_, addr, size, value):
        ctrl_w.append(dict(ms=vp_.ms, uart=LPUART.index(addr - CTRL) + 1, value=value))
    for b in LPUART:
        vp.write_rules[b + CTRL] = on_ctrl
    model = dict(isr_calls=0)

    def uart_irq(vp_):
        """Opt-in model of LPUART4 transmit completion (not a UART model): while CTRL.TIE or TCIE is
        set and interrupts are unmasked (the NVIC enable for IRQ 23 is not
        checked: ISER0 is write-1-to-set and the vdev keeps only the last value written before the snapshot), run the firmware's own LPUART4
        handler (vector 39) up to 4 times per emulated ms (31 250 baud is ~3 bytes per ms). STAT
        always reads TDRE|TC in the vdev, so each handler run may move one byte to DATA."""
        for _ in range(4):
            c = vp_.mmio_w.get(LPUART[3] + CTRL, 0)
            if not (c & ((1 << 23) | (1 << 22))) or vp_.irq_masked():
                return
            model['isr_calls'] += 1
            vp_.ipsr = 39
            vp_.call_isr(39)
            vp_.ipsr = 0

    stub = vp.addr_hooks[USB_MIDI_TX & ~1]   # one hook per address: chain to the vdev's no-device stub

    def on_usb(v):
        r = [v.mu.reg_read(getattr(A, f'UC_ARM_REG_R{i}')) for i in range(4)]
        mem = {}
        for i, x in enumerate(r):
            try:
                mem[f'r{i}'] = bytes(v.mu.mem_read(x, 8)).hex() if x > 0x1000 else None
            except Exception:
                mem[f'r{i}'] = None
        usb.append(dict(ms=v.ms, regs=[hex(x) for x in r], mem=mem, lr=hex(v.mu.reg_read(A.UC_ARM_REG_LR))))
        stub(v)
    vp.addr_hooks[USB_MIDI_TX & ~1] = on_usb

    h.arm()
    notes = {0: 60, 4: 64, 8: 67, 12: 72}
    for i, n in notes.items():
        if not d.is_on(gi.MIDI, i):
            vp.call_fn(gi.FW_STEP_TOGGLE, d.sel, gi.MIDI, i)
        st = d.step(gi.MIDI, i)
        vp.call_fn(d.vfn(st, SET_PARAM), st, gi.NOTE, n)
    readback = {i: (d.is_on(gi.MIDI, i), d.param(gi.MIDI, i, gi.NOTE)) for i in notes}
    hle.enable_audio(vp)
    if a.uart_irq:
        vp.periodic = list(vp.periodic) + [uart_irq]
    s.run_ms(200)
    tx0, usb0 = len(tx), len(usb)
    s.tap(BTN_PLAY, hold_ms=40, after_ms=100)
    playing = []
    for _ in range(25):
        s.run_ms(100)
        playing.append(vp.r32(vp.profile['app'] + 0x4430 + 0x1c))
    s.tap(BTN_PLAY, hold_ms=40, after_ms=300)
    res = dict(lpuart_registers=regs, written_steps=readback, uart_bytes=tx[tx0:], uart_bytes_before_play=tx[:tx0],
               usb_midi_tx_calls=usb[usb0:], usb_midi_dev=vp.r32(0x200175cc), stopped=vp.stopped,
               ctrl_writes=ctrl_w, playing=playing, audio_blocks=getattr(vp, 'audio_blocks', 0), uart_irq_model=a.uart_irq, isr_calls=model['isr_calls'],
               nvic_iser0=hex(vp.mmio_w.get(0xE000E100, 0)))
    json.dump(res, open(os.path.join(a.out, 'midi_probe.json'), 'w'), indent=1)
    print(json.dumps(dict(uart_bytes=len(tx) - tx0, first=[(t['ms'], hex(t['byte'])) for t in tx[tx0:tx0 + 48]],
                          ctrl=ctrl_w[:12], isr=model['isr_calls'], usb_calls=len(usb) - usb0,
                          usb_first=usb[usb0:usb0 + 3], iser0=res['nvic_iser0'], playing=playing, blocks=res['audio_blocks'])))


if __name__ == '__main__':
    main()
