#!/usr/bin/env python3
"""Observe allocator entries on the unchanged A2J-H1D image.

Hooks record the caller and the emulator's exception number. They do not
change allocator behavior, except HE6, which forces the existing preflight
to return 0. The emulator raises SysTick between millisecond chunks. It does
not preempt an instruction inside _malloc_r.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [
    os.path.join(ROOT, 'research', 'audio_lab_a2jh1d', 'tools'),
    os.path.join(ROOT, 'cfw', 'vdev'),
]
import a2jh1d_ui as h1d  # noqa: E402
import a2jh1b_ui as ui  # noqa: E402
from hle import enable_audio, PLAYPLUS_130  # noqa: E402
from unicorn.arm_const import (  # noqa: E402
    UC_ARM_REG_CPSR, UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1,
)

PPF = sys.argv[1]
OUT = os.path.join(HERE, '..', 'evidence')
os.makedirs(OUT, exist_ok=True)
FREE = 0x20039B54
HOLDERS = (0x200064C0, 0x20005DF0, 0x20005DF4)
VECTORS = (15, 16, 98, 116, 128, 129)


def main():
    base = open('/tmp/a2jh1a-gar/s64.gar', 'rb').read()
    ui.prepare_card(base)
    syms = h1d.syms(PPF)
    lab = ui.Lab(PPF, syms['cfw_sample_get'])
    vp = lab.vp
    events = []
    active = {'name': 'boot'}
    reject = {'on': False}
    busy = {'malloc': 0}

    def state():
        return {
            'ipsr': vp.ipsr,
            'primask': (vp.mu.reg_read(UC_ARM_REG_CPSR) >> 7) & 1,
            'free_head': vp.r32(FREE),
            'holders': [vp.r32(a) for a in HOLDERS],
            'audio_blocks': getattr(vp, 'audio_blocks', 0),
        }

    def rec(kind, **extra):
        events.append({'scenario': active['name'], 'kind': kind, **state(), **extra})

    def replace(addr, fn):
        vp.addr_hooks[addr & ~1] = fn

    def on_malloc(v):
        # Entry hook only. The body is not inside this call, so the depth
        # cannot show a preemption that happens before _malloc_r returns.
        rec('malloc', lr=v.mu.reg_read(UC_ARM_REG_LR) & ~1,
            size=v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF)

    def on_new(v):
        rec('new', lr=v.mu.reg_read(UC_ARM_REG_LR) & ~1,
            size=v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF)

    def on_free(v):
        rec('free', lr=v.mu.reg_read(UC_ARM_REG_LR) & ~1,
            size=v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF,
            during_malloc=busy['malloc'] > 0)

    def on_fits(v):
        sz = v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF
        injected = bool(reject['on'] and sz == 0x250)
        rec('fits', lr=v.mu.reg_read(UC_ARM_REG_LR) & ~1, size=sz, injected=injected,
            during_malloc=busy['malloc'] > 0)
        if injected:
            v.mu.reg_write(UC_ARM_REG_R0, 0)
            v.mu.reg_write(UC_ARM_REG_PC, v.mu.reg_read(UC_ARM_REG_LR))

    def on_open(v):
        rec('file_open', lr=v.mu.reg_read(UC_ARM_REG_LR) & ~1)
    def on_close(v):
        rec('file_close', lr=v.mu.reg_read(UC_ARM_REG_LR) & ~1)
    def on_usb(v):
        rec('usb_task', lr=v.mu.reg_read(UC_ARM_REG_LR) & ~1)

    replace(ui.MALLOC, on_malloc)
    replace(ui.NEW, on_new)
    replace(ui.FREE, on_free)
    replace(ui.OPEN, on_open)
    replace(ui.CLOSE, on_close)
    vp.hook_addr(ui.HEAP_FITS, on_fits)
    usb = PLAYPLUS_130['usb_task'] & ~1
    previous_usb = vp.addr_hooks.get(usb)

    def on_usb_keep(v):
        on_usb(v)
        if previous_usb:
            previous_usb(v)

    vp.addr_hooks[usb] = on_usb_keep

    vtor = vp.vtor
    vectors = {str(vec): hex(vp.r32(vtor + 4 * vec)) for vec in VECTORS}

    def mark(name, fn):
        active['name'] = name
        start = len(events)
        before = state()
        err = None
        try:
            fn()
        except Exception as exc:
            err = str(exc)
        chunk = events[start:]
        kinds = {}
        for e in chunk:
            kinds[e['kind']] = kinds.get(e['kind'], 0) + 1
        summary = {
            'id': name,
            'error': err,
            'events': len(chunk),
            'kinds': kinds,
            'ipsr_values': sorted({e['ipsr'] for e in chunk}),
            'primask_values': sorted({e['primask'] for e in chunk}),
            'during_malloc': sum(1 for e in chunk if e.get('during_malloc')),
            'holders_after': [hex(x) for x in state()['holders']],
            'audio_delta': state()['audio_blocks'] - before['audio_blocks'],
            'fil_new': sum(1 for e in chunk if e['kind'] == 'new' and e.get('size') == 0x250),
            'fits_592': sum(1 for e in chunk if e['kind'] == 'fits' and e.get('size') == 0x250),
            'fits_injected': sum(1 for e in chunk if e.get('injected')),
            'file_open': kinds.get('file_open', 0),
            'usb_task': kinds.get('usb_task', 0),
        }
        print(name, summary['kinds'], 'ipsr', summary['ipsr_values'],
              'fil', summary['fil_new'], 'audio', summary['audio_delta'], 'err', err, flush=True)
        return summary

    rows = []
    rows.append(mark('HE1', lambda: lab.s.run_ms(300)))
    rows.append(mark('HE2_enter', lambda: lab.open_audio(64)))
    rows.append(mark('HE2_leave', lambda: (
        lab.press(ui.BTN_BACK, after_ms=300), lab.press(ui.BTN_BACK, after_ms=400))))
    rows.append(mark('HE2_reenter', lambda: lab.open_audio(64)))
    lab.configure(64)
    rows.append(mark('HE3_HE4', lambda: lab.press(ui.BTN_CLICK, after_ms=700)))
    rows.append(mark('HE5', lambda: lab.press(ui.BTN_CLICK, after_ms=400)))

    def do_reject():
        reject['on'] = True
        lab.set_tempo(110.0)
        lab.press(ui.BTN_CLICK, after_ms=500)
        reject['on'] = False
    rows.append(mark('HE6', do_reject))

    def read_fail():
        ui.put_gar(base)
        lab.fail_next_read = True
        lab.set_tempo(120.0)
        lab.press(ui.BTN_CLICK, after_ms=700)
        lab.fail_next_read = False
    rows.append(mark('HE7', read_fail))

    enable_audio(vp)

    def play():
        lab.press(ui.BTN_BACK, after_ms=300)
        lab.press(ui.BTN_BACK, after_ms=400)
        lab.vp.inputs.button(8, 0)
        lab.s.run_ms(80)
        lab.vp.inputs.button(8, 1)
        lab.s.run_ms(400)
    rows.append(mark('HE8', play))

    def during():
        lab.open_audio(64)
        lab.configure(64)
        lab.set_tempo(120.0)
        ui.put_gar(base)
        lab.press(ui.BTN_CLICK, after_ms=700)
    rows.append(mark('HE9', during))

    def repeat():
        lab.set_tempo(110.0)
        lab.press(ui.BTN_CLICK, after_ms=600)
        lab.set_tempo(120.0)
        ui.put_gar(base)
        lab.press(ui.BTN_CLICK, after_ms=600)
        lab.press(ui.BTN_CLICK, after_ms=400)
    rows.append(mark('HE12', repeat))

    alloc = [e for e in events if e['kind'] in ('malloc', 'new', 'free', 'fits')]
    payload = {
        'vtor': hex(vtor),
        'vectors': vectors,
        'usb_task_entries': sum(1 for e in events if e['kind'] == 'usb_task'),
        'nonzero_ipsr': sorted({e['ipsr'] for e in events if e['ipsr']}),
        'rows': rows,
        'allocator_events': alloc,
    }
    path = os.path.join(OUT, 'trace.json')
    with open(path, 'w') as f:
        json.dump(payload, f)
    print('saved', path, 'alloc_events', len(alloc), flush=True)


if __name__ == '__main__':
    main()
