#!/usr/bin/env python3
"""A2J-H1D preflight scenarios. Actual UI clicks, plus direct heap calls.

An injected preflight forces genesis_heap_fits(592) to return 0.
That is not organic heap exhaustion. Direct calls read the live free list.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'research', 'audio_lab_a2jh1b', 'tools')]
import a2jh1b_ui as ui  # noqa: E402

from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0  # noqa: E402

PPF = sys.argv[1]
ONLY = sys.argv[2] if len(sys.argv) > 2 else 'core'
OUT = os.path.join(HERE, '..', 'evidence')
FREE, BRK = 0x20039B54, 0x20039B58
LO, HI = 0x2003B264, 0x2005CA64
FIL, REQ = 0x250, ((0x250 + 3) & ~3) + 8
FITS = ui.HEAP_FITS
FITS_RET = 0x6019A90C
os.makedirs(OUT, exist_ok=True)


def u32(mu, addr):
    return int.from_bytes(mu.mem_read(addr, 4), 'little')


def walk(mu):
    c = u32(mu, FREE)
    end = LO
    chunks = []
    guard = 0
    while c:
        guard += 1
        if guard > 1024 or c < end or c >= HI or (c & 3):
            return {'ok': False, 'reason': 'invalid pointer', 'at': hex(c), 'chunks': chunks}
        sz = u32(mu, c)
        if sz < 12 or (sz & 3) or sz > (HI - c):
            return {'ok': False, 'reason': 'invalid size', 'at': hex(c), 'size': sz, 'chunks': chunks}
        chunks.append(sz)
        end = c + sz
        c = u32(mu, c + 4)
    return {
        'ok': True,
        'chunks': len(chunks),
        'largest': max(chunks) if chunks else 0,
        'fits_592': any(sz >= REQ for sz in chunks),
    }


def install(lab):
    lab.fits_reject = False
    lab.fits_log = []

    def on_fits(v):
        sz = v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF
        injected = bool(lab.fits_reject and sz == FIL)
        lab.fits_log.append({'payload': sz, 'injected': injected})
        if injected:
            v.mu.reg_write(UC_ARM_REG_R0, 0)
            v.mu.reg_write(UC_ARM_REG_PC, v.mu.reg_read(UC_ARM_REG_LR))

    def on_ret(v):
        if lab.fits_log:
            lab.fits_log[-1]['returned'] = v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF

    lab.vp.hook_addr(FITS, on_fits)
    lab.vp.hook_addr(FITS_RET, on_ret)


def syms(ppf):
    out = {}
    for line in open(os.path.join(os.path.dirname(ppf), 'link.map')):
        parts = line.split()
        if len(parts) == 2 and parts[0].startswith('0x'):
            out[parts[1]] = int(parts[0], 16) & ~1
    return out


def boot(record, length=64, tempo_fix=True):
    ui.prepare_card(record)
    lab = ui.Lab(PPF, syms(PPF)['cfw_sample_get'])
    install(lab)
    if tempo_fix and abs(lab.tempo()[0] - 120.0) > 0.05:
        lab.set_tempo(120.0)
    got = lab.open_audio(length)
    print('open length', got, 'in_audio', lab.in_audio(), flush=True)
    return lab


def call_fits(lab, n):
    try:
        return lab.vp.call_fn(FITS, n) & 0xFFFFFFFF
    except Exception as exc:
        return 'error:' + str(exc)


def contract(lab):
    mu = lab.vp.mu
    live = walk(mu)
    brk = u32(mu, 0x2003B198)
    initial_base = u32(mu, BRK)
    head = u32(mu, FREE)
    direct = call_fits(lab, FIL)
    saved_head = head
    fake = HI - 16
    saved_fake = bytes(mu.mem_read(fake, 8))
    mu.mem_write(fake, (16).to_bytes(4, 'little') + (0).to_bytes(4, 'little'))
    mu.mem_write(FREE, fake.to_bytes(4, 'little'))
    small = call_fits(lab, FIL)
    mu.mem_write(FREE, saved_head.to_bytes(4, 'little'))
    mu.mem_write(fake, saved_fake)
    odd = None
    mu.mem_write(FREE, (LO + 1).to_bytes(4, 'little'))
    odd = call_fits(lab, FIL)
    mu.mem_write(FREE, saved_head.to_bytes(4, 'little'))
    empty = None
    mu.mem_write(FREE, (0).to_bytes(4, 'little'))
    empty = call_fits(lab, FIL)
    mu.mem_write(FREE, saved_head.to_bytes(4, 'little'))
    restored = walk(mu)
    return {
        'class': 'direct calls on the booted heap, restored afterward',
        'live': live,
        'sbrk_cursor': hex(brk),
        'sbrk_initial_word': hex(initial_base),
        'headroom': (HI - brk) if LO <= brk <= HI else None,
        'direct_fits_592': direct,
        'small_chunk_fits_592': small,
        'odd_pointer_fits_592': odd,
        'empty_list_fits_592': empty,
        'restored_largest': restored.get('largest'),
        'request_payload': FIL,
        'malloc_request': REQ,
    }


def status(lab):
    texts = lab.h.texts()
    interesting = [t for t in texts if t in (
        'No record', 'No memory', 'Record mismatch', 'Recovery required',
        'Click: Generate', 'Bottom: Apply', 'Generate first')]
    return texts[-8:], interesting[-3:]


def row_from(lab, name, mark, dest_before, klass, heap):
    o, a, f, _fired, skipped = mark
    ops = lab.ops[o:]
    allocs = [sz for sz, _ in lab.allocs[a:]]
    frees = [sz for sz, _ in lab.frees[f:]]
    view = lab.view()
    texts, notable = status(lab)
    fits = lab.fits_log[skipped:] if False else lab.fits_log
    # fits_log is not indexed by malloc_skipped. Snapshot length at mark via attribute.
    return {
        'id': name,
        'class': klass,
        'heap': heap,
        'request': FIL,
        'opens': sum(1 for k, _ in ops if k == 'open'),
        'reads': sum(1 for k, _ in ops if k == 'read'),
        'closes': sum(1 for k, _ in ops if k == 'close'),
        'fil_alloc': sum(1 for sz in allocs if sz == FIL),
        'fil_free': sum(1 for sz in frees if sz == FIL),
        'phase': lab.audio().get('phase_name'),
        'valid': view['prev_valid'],
        'nev': view['nev'],
        'dest_hash': view['dest_hash'],
        'confirm': view['confirm'],
        'recovery': view['recovery'],
        'st': view['st'],
        'texts': texts,
        'notable': notable,
        'dest_same': lab.occupied(lab.read_steps()) == dest_before,
        'dest': lab.occupied(lab.read_steps()),
        'events': lab.events(),
        'fits': list(lab.fits_log),
        'malloc_skipped': list(lab.malloc_skipped[skipped:]),
    }


def act(lab, name, fn, klass, heap):
    dest = lab.occupied(lab.read_steps())
    lab.fits_log = []
    mark = lab.begin()
    try:
        fn()
        err = None
    except Exception as exc:
        err = str(exc)
    row = row_from(lab, name, mark, dest, klass, heap)
    row['error'] = err
    lab.fits_reject = False
    lab.fail_next_read = False
    lab.close_arm['on'] = False
    lab.close_arm['n'] = 0
    lab.inject['left'] = 0
    print(name, 'st', row['st'], 'valid', row['valid'], 'nev', row['nev'],
          'phase', row['phase'], 'opens', row['opens'], 'alloc', row['fil_alloc'],
          'free', row['fil_free'], 'confirm', row['confirm'], 'rec', row['recovery'],
          'notable', row['notable'], 'err', err, flush=True)
    return row


def shift_click(lab):
    lab.vp.inputs.button(ui.BTN_SHIFT, 0)
    lab.s.run_ms(30)
    lab.press(ui.BTN_CLICK, after_ms=500)
    lab.vp.inputs.button(ui.BTN_SHIFT, 1)
    lab.s.run_ms(40)


def save(tag, rows):
    path = os.path.join(OUT, tag + '.json')
    with open(path, 'w') as f:
        json.dump(rows, f, indent=2)
    print('saved', path, len(rows), flush=True)


def core():
    base = open('/tmp/a2jh1a-gar/s64.gar', 'rb').read()
    lab = boot(base, 64)
    rows = []
    if not lab.in_audio():
        save('core', [{'id': 'boot', 'error': 'not in audio lab'}])
        return
    rows.append({'id': 'contract', **contract(lab)})
    lab.act('configure', lambda: [str(v) for v in lab.configure(64).values()])
    rows.append(act(lab, 'HD1', lambda: lab.press(ui.BTN_CLICK, after_ms=700),
                    'actual UI, live heap', 'direct fits before the click'))
    rows.append(act(lab, 'HD9', lambda: lab.press(ui.BTN_CLICK, after_ms=400),
                    'actual UI, matching snapshot', 'no new inspection required'))
    rows.append(act(lab, 'regen', lambda: shift_click(lab), 'actual UI Shift+Click', 'live'))
    rows.append(act(lab, 'root_67', lambda: (lab.set_param(ui.OFF_ROOT, 67), lab.press(ui.BTN_CLICK, after_ms=500)),
                    'actual UI', 'live'))
    rows.append(act(lab, 'gate_80', lambda: (lab.set_param(ui.OFF_GATE, 80), lab.press(ui.BTN_CLICK, after_ms=500)),
                    'actual UI', 'live'))
    rows.append(act(lab, 'vmax_100', lambda: (lab.set_param(ui.OFF_VMAX, 100), lab.press(ui.BTN_CLICK, after_ms=500)),
                    'actual UI', 'live'))
    rows.append(act(lab, 'restore_musical', lambda: (
        lab.set_param(ui.OFF_ROOT, 60), lab.set_param(ui.OFF_GATE, 50),
        lab.set_param(ui.OFF_VMAX, 127), lab.press(ui.BTN_CLICK, after_ms=500)),
                    'actual UI', 'live'))
    # Force a fresh acquisition, then reject it by injection.
    def reject():
        lab.fits_reject = True
        lab.set_tempo(110.0)
        lab.press(ui.BTN_CLICK, after_ms=500)
    rows.append(act(lab, 'HD3', reject, 'actual UI, injected preflight', 'injected fits(592)=0'))
    rows.append(act(lab, 'HD3_apply', lambda: lab.press(ui.BTN_BOT, after_ms=400),
                    'actual UI Apply after refusal', 'none'))
    rows.append(act(lab, 'HD8', reject, 'actual UI, second injected refusal', 'injected fits(592)=0'))
    # Restore and acquire again without restarting.
    def recover():
        ui.put_gar(base)
        lab.set_tempo(120.0)
        lab.press(ui.BTN_CLICK, after_ms=700)
    rows.append(act(lab, 'HD7', recover, 'actual UI after disarming the injection', 'live heap'))
    rows.append(act(lab, 'HD7_apply', lambda: lab.press(ui.BTN_BOT, after_ms=800),
                    'actual UI Apply', 'none'))
    # Pending confirmation, then a rejected acquisition.
    lab.write_step(2, note=40, velocity=20, duration=10, on=True)
    rows.append(act(lab, 'HD4_enter', lambda: lab.press(ui.BTN_BOT, after_ms=500),
                    'actual UI, occupied step', 'none'))
    rows.append(act(lab, 'HD4', reject, 'actual UI, injected refusal with confirmation pending',
                    'injected fits(592)=0'))
    rows.append(act(lab, 'HD4_apply', lambda: lab.press(ui.BTN_BOT, after_ms=400),
                    'actual UI Apply after confirmation was cleared', 'none'))
    if lab.d.is_on(ui.MIDI, 2):
        lab.write_step(2, on=False)
    rows.append(act(lab, 'back_after_hd4', lambda: lab.press(ui.BTN_BACK, after_ms=300),
                    'actual UI', 'none'))
    rows.append(act(lab, 'HD10', lambda: (ui.wipe_gar(), lab.set_tempo(110.0), lab.press(ui.BTN_CLICK, after_ms=700)),
                    'actual UI, missing file, live preflight', 'live heap'))
    def read_fail():
        ui.put_gar(base)
        lab.fail_next_read = True
        lab.set_tempo(120.0)
        lab.press(ui.BTN_CLICK, after_ms=700)
    rows.append(act(lab, 'HD11', read_fail, 'actual UI, injected read failure after a live preflight',
                    'live heap, injected disk read'))
    def close_fail():
        ui.put_gar(base)
        lab.close_arm['on'] = True
        lab.set_tempo(110.0)
        lab.press(ui.BTN_CLICK, after_ms=700)
    rows.append(act(lab, 'HD12', close_fail, 'actual UI, injected close failure after a live preflight',
                    'live heap, injected f_close'))
    rows.append(act(lab, 'HD7b', recover, 'actual UI reacquire after close failure', 'live heap'))
    # Configuration mismatch uses the knob, then Generate.
    rows.append(act(lab, 'mismatch_len', lambda: (lab.set_param(ui.OFF_LEN, 32), lab.press(ui.BTN_CLICK, after_ms=700)),
                    'actual UI', 'live'))
    rows.append(act(lab, 'len_back', lambda: lab.set_param(ui.OFF_LEN, 64) or None,
                    'actual UI knob', 'none'))
    # One staleness case: mutate a step after a fresh preview, then Apply.
    rows.append(act(lab, 'stale_preview', lambda: (lab.set_tempo(120.0), ui.put_gar(base),
                                                   lab.press(ui.BTN_CLICK, after_ms=700)),
                    'actual UI', 'live'))
    rows.append(act(lab, 'stale_apply', lambda: (lab.write_step(0, note=50), lab.press(ui.BTN_BOT, after_ms=500)),
                    'actual UI', 'none'))
    save('core', rows)


def lengths(n):
    rec = open('/tmp/a2jh1a-gar/s%d.gar' % n, 'rb').read()
    gate = 100 if n == 16 else 50
    lab = boot(rec, n)
    rows = []
    if not lab.in_audio():
        save('len%d' % n, [{'id': 'boot', 'error': 'not in audio'}])
        return
    lab.configure(n, gate=gate)
    rows.append(act(lab, 'generate_%d' % n, lambda: lab.press(ui.BTN_CLICK, after_ms=700),
                    'actual UI', 'live'))
    rows.append(act(lab, 'apply_%d' % n, lambda: lab.press(ui.BTN_BOT, after_ms=800),
                    'actual UI Apply', 'none'))
    if n == 16:
        rows.append(act(lab, 'back_preview', lambda: lab.press(ui.BTN_BACK, after_ms=300),
                        'actual UI', 'none'))
        rows.append(act(lab, 'leave', lambda: lab.press(ui.BTN_BACK, after_ms=500),
                        'actual UI', 'none'))
        lab.open_audio(n)
        rows.append({'id': 'reenter', 'in_audio': lab.in_audio(), 'view': lab.view()})
        lab.configure(n, gate=gate)
        rows.append(act(lab, 'reenter_generate', lambda: lab.press(ui.BTN_CLICK, after_ms=700),
                        'actual UI', 'live'))
    save('len%d' % n, rows)


def recovery():
    base = open('/tmp/a2jh1a-gar/s64.gar', 'rb').read()
    lab = boot(base, 64)
    rows = []
    if not lab.in_audio():
        save('recovery', [{'error': 'not in audio'}])
        return
    lab.configure(64)
    rows.append(act(lab, 'generate', lambda: lab.press(ui.BTN_CLICK, after_ms=700), 'actual UI', 'live'))
    lab.h.poke(ui.OFF_DIAG, bytes([4]))
    rows.append(act(lab, 'fail4', lambda: lab.press(ui.BTN_BOT, after_ms=800),
                    'actual UI, diagnostic poke 4', 'none'))
    rows.append(act(lab, 'preview_for_lock', lambda: lab.press(ui.BTN_CLICK, after_ms=500),
                    'actual UI', 'live'))
    lab.h.poke(ui.OFF_DIAG, bytes([7]))
    rows.append(act(lab, 'fail7', lambda: lab.press(ui.BTN_BOT, after_ms=800),
                    'actual UI, diagnostic poke 7', 'none'))
    rows.append(act(lab, 'apply_while_locked', lambda: lab.press(ui.BTN_BOT, after_ms=400),
                    'actual UI', 'none'))
    def locked():
        lab.fits_reject = True
        lab.set_tempo(110.0)
        lab.press(ui.BTN_CLICK, after_ms=400)

    rows.append(act(lab, 'HD5', locked,
                    'actual UI, recovery lock already set, injected preflight armed',
                    'injected, not reached if the lock returns first'))
    save('recovery', rows)


def follow():
    """Cursor measurement, regeneration, confirmation refusal, mismatch, staleness."""
    base = open('/tmp/a2jh1a-gar/s64.gar', 'rb').read()
    lab = boot(base, 64)
    rows = [contract(lab)]
    if not lab.in_audio():
        save('follow', rows)
        return
    lab.configure(64)
    rows.append(act(lab, 'generate', lambda: lab.press(ui.BTN_CLICK, after_ms=600),
                    'actual UI', 'live'))
    rows.append(act(lab, 'regen', lambda: shift_click(lab), 'actual UI Shift+Click', 'live'))
    lab.write_step(2, note=40, velocity=20, duration=10, on=True)
    rows.append(act(lab, 'HD4_generate', lambda: lab.press(ui.BTN_CLICK, after_ms=600),
                    'actual UI over an occupied step', 'live'))
    rows.append(act(lab, 'HD4_enter', lambda: lab.press(ui.BTN_BOT, after_ms=500),
                    'actual UI Apply enters confirmation', 'none'))

    def reject():
        lab.fits_reject = True
        lab.set_tempo(110.0)
        lab.press(ui.BTN_CLICK, after_ms=500)

    rows.append(act(lab, 'HD4', reject, 'actual UI, injected refusal while confirmation is pending',
                    'injected fits(592)=0'))
    rows.append(act(lab, 'HD4_apply', lambda: lab.press(ui.BTN_BOT, after_ms=400),
                    'actual UI Apply after the refusal', 'none'))
    rows.append(act(lab, 'back', lambda: lab.press(ui.BTN_BACK, after_ms=300), 'actual UI', 'none'))
    if lab.d.is_on(ui.MIDI, 2):
        lab.write_step(2, on=False)
    ui.put_gar(base)
    lab.set_tempo(120.0)
    rows.append(act(lab, 'reacquire', lambda: lab.press(ui.BTN_CLICK, after_ms=700),
                    'actual UI', 'live'))
    rows.append(act(lab, 'mismatch', lambda: (lab.set_param(ui.OFF_LEN, 32), lab.press(ui.BTN_CLICK, after_ms=700)),
                    'actual UI knob then Generate', 'live'))
    rows.append(act(lab, 'back2', lambda: lab.press(ui.BTN_BACK, after_ms=300), 'actual UI', 'none'))
    rows.append(act(lab, 'len_back', lambda: lab.set_param(ui.OFF_LEN, 64) or None, 'actual UI knob', 'none'))
    rows.append(act(lab, 'stale_preview', lambda: lab.press(ui.BTN_CLICK, after_ms=700),
                    'actual UI', 'live'))
    before = lab.occupied(lab.read_steps())
    rows.append(act(lab, 'stale_apply', lambda: (lab.write_step(0, note=50), lab.press(ui.BTN_BOT, after_ms=500)),
                    'actual UI, destination mutated after preview', 'none'))
    rows[-1]['dest_before_mutate'] = before
    save('follow', rows)


def main():
    if ONLY == 'core':
        core()
    elif ONLY == 'follow':
        follow()
    elif ONLY == 'len16':
        lengths(16)
    elif ONLY == 'len32':
        lengths(32)
    elif ONLY == 'recovery':
        recovery()
    else:
        raise SystemExit('unknown ' + ONLY)


if __name__ == '__main__':
    main()
