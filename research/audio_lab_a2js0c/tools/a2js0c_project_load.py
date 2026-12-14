#!/usr/bin/env python3
"""Finish the native save prompt and load a disposable one-sample project.

The card is the A2J-S0C emulator image. Gamma is created here and is not an
owner project. The outer allocator is watched. PCM is hashed only while a pool
row still names the span.
"""
import hashlib
import json
import os
import sys
import time

from unicorn import UC_HOOK_MEM_WRITE

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'cfw', 'vdev'), os.path.join(ROOT, 'cfw', 'tests')]

PPF = '/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf'
WORK = '/tmp/a2js0c-vplay'
OUT = '/tmp/a2js0c-run'
CURSOR, REMAIN = 0x20004D14, 0x20004D18
ALLOC, RESET = 0x600AB610, 0x600AB63C
DIALOG = 0x601059C4
END = 0x82000000
BIG, BIG_N = 0x804D900C, 0x1B25E74
ENTRY = 0x38


def prepare():
    sys.path.insert(0, os.path.join(ROOT, 'cfw', 'vdev'))
    import pyfat
    fs = pyfat.Fat32(os.path.join(WORK, 'sd.img'))
    if fs._lookup('/Projects/Gamma') is None:
        fs.mkdir('/Projects/Gamma')
        fs.mkdir('/Projects/Gamma/SAMPLES')
        settings = bytearray(fs.read_file('/Projects/Beta/SETTINGS'))
        settings = settings.replace(b'\x07Project', b'\x07Gamma01', 1)
        fs.write_file('/Projects/Gamma/SETTINGS', bytes(settings))
        fs.write_file('/Projects/Gamma/SAMPLES/000 gamma.wav', fs.read_file('/Samples/aa_short.wav'))
        fs.write_file('/Projects/Gamma/SAMPLES/samplesMetadata',
                      fs.read_file('/Projects/Beta/SAMPLES/samplesMetadata'))
    fs.close()


def meta(vp):
    cur, rem = vp.r32(CURSOR), vp.r32(REMAIN)
    return dict(cursor=hex(cur), remaining=hex(rem), consistent=(cur + rem == END))


def pool(vp):
    proj = vp.r32(vp.profile['app'] + 0x4430)
    p = vp.r32(proj + 0x418)
    name = bytes(vp.mu.mem_read(proj + 0x2C, 32)).split(b'\0')[0].decode('latin1', 'replace')
    words = [hex(vp.r32(p + 4 * i)) for i in range(8)]
    ents = vp.r32(p + 4)
    rows = []
    for i in range(8):
        e = ents + i * ENTRY
        begin, end, frames = vp.r32(e), vp.r32(e + 4), vp.r32(e + 0xC)
        nm = bytes(vp.mu.mem_read(e + 0x14, 24)).split(b'\0')[0].decode('latin1', 'replace')
        n = (end - begin) // 4
        chans = []
        if 0 < n <= 8 and 0x20000000 <= begin < END:
            chans = [hex(vp.r32(begin + 4 * k)) for k in range(n)]
        if frames or nm or begin != end:
            rows.append(dict(slot=i, name=nm, frames=frames, chans=chans))
    return dict(project=name, words=words, rows=rows)


def span_hash(vp, row):
    if not row['chans'] or not row['frames']:
        return None
    ptr = int(row['chans'][0], 16)
    n = row['frames'] * 2 * max(1, len(row['chans']))
    if not (BIG <= ptr < BIG + BIG_N) or ptr + n > BIG + BIG_N or n > 2_000_000:
        return dict(ptr=hex(ptr), refused=True)
    return dict(ptr=hex(ptr), nbytes=n, sha256=hashlib.sha256(bytes(vp.mu.mem_read(ptr, n))).hexdigest())


def main():
    prepare()
    os.environ['VPLAY_DIR'] = WORK
    import flows
    from vdev_slice import Device
    d = Device(PPF, os.path.join(WORK, 'stock.boot.snap'))
    s, vp = d.s, d.vp
    vp.eve.max_log = 2_000_000
    events = []
    writes = {'cpu': 0, 'host': 0, 'cpu_lo': None, 'cpu_hi': None, 'host_lo': None, 'host_hi': None}
    calls = []
    orig = vp.mu.mem_write

    def host_write(addr, data):
        data = bytes(data)
        if addr < BIG + BIG_N and addr + len(data) > BIG:
            writes['host'] += len(data)
            lo, hi = max(addr, BIG), min(addr + len(data), BIG + BIG_N)
            writes['host_lo'] = lo if writes['host_lo'] is None else min(writes['host_lo'], lo)
            writes['host_hi'] = hi if writes['host_hi'] is None else max(writes['host_hi'], hi)
        return orig(addr, data)

    vp.mu.mem_write = host_write

    def on_cpu(mu, access, addr, size, value, _):
        writes['cpu'] += size
        writes['cpu_lo'] = addr if writes['cpu_lo'] is None else min(writes['cpu_lo'], addr)
        writes['cpu_hi'] = addr + size if writes['cpu_hi'] is None else max(writes['cpu_hi'], addr + size)

    vp.mu.hook_add(UC_HOOK_MEM_WRITE, on_cpu, begin=BIG, end=BIG + BIG_N - 1)
    vp.hook_addr(ALLOC, lambda v: calls.append(dict(kind='alloc', ms=v.ms, size=v.mu.reg_read(1) & 0xFFFFFFFF)))
    vp.hook_addr(RESET, lambda v: calls.append(dict(kind='reset', ms=v.ms)))

    from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3

    def on_dialog(v):
        r0 = v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF
        r1 = v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF
        r2 = v.mu.reg_read(UC_ARM_REG_R2) & 0xFFFFFFFF
        r3 = v.mu.reg_read(UC_ARM_REG_R3) & 0xFFFFFFFF
        child = v.r32(r0 + 4) if 0x20000000 <= r0 < 0x20080000 else 0
        sel = bytes(v.mu.mem_read(child + 0xB8, 1))[0] if child else None
        mode = bytes(v.mu.mem_read(r0 + 8, 1))[0] if 0x20000000 <= r0 < 0x20080000 else None
        if len(events) < 80:
            events.append(dict(ms=v.ms, r1=r1, r2=r2, r3=r3, mode=mode, sel=sel))

    vp.hook_addr(DIALOG, on_dialog)

    def question_showing():
        vp.eve.cmd_log.clear()
        s.run_ms(80)
        return 'the current project?' in d.texts()

    # One live sample so the load has something it can overwrite.
    flows.open_menu(s)
    flows.enter_item(s, flows.MENU_SAMPLES)
    flows.enter_item(s, flows.SAMPLES_LOAD_FILES, after_ms=800)
    s.turn(1, after_ms=150)  # browser index 0, alphabetical: aa_short is not wanted
    s.turn(1, after_ms=150)  # index 1: bb_long, confirmed by the first run
    s.tap(flows.BTN_SOFT3, after_ms=800)
    s.tap(flows.BTN_ENTER, after_ms=800)
    s.tap(flows.BTN_SOFT3, after_ms=500)
    s.tap(flows.BTN_ENTER, after_ms=2500)
    flows.close_menu(s)
    before = dict(meta=meta(vp), pool=pool(vp))
    before['hashes'] = [span_hash(vp, r) for r in before['pool']['rows']]
    before_writes = dict(writes)
    print('imported', before['pool']['rows'], flush=True)

    flows.close_menu(s)
    vp.eve.cmd_log.clear()
    s.tap(flows.BTN_MENU, after_ms=400)
    flows.enter_item(s, 0, after_ms=400)
    flows.enter_item(s, 1, after_ms=700)
    attempts = []
    # Side keys are the dialog's Yes (+0x10) and No (+0x14). Try the bottom key, then a
    # one-step encoder move plus the top key. Stop when a fresh frame no longer asks.
    for name, action in (
        ('bottom', lambda: s.tap(3, hold_ms=50, after_ms=500)),
        ('encoder-one', lambda: s.turn(1, after_ms=250)),
        ('top-after-encoder', lambda: s.tap(0, hold_ms=50, after_ms=500)),
        ('soft3', lambda: s.tap(9, hold_ms=40, after_ms=400)),
    ):
        if not question_showing():
            attempts.append(dict(name='already-down', texts=d.texts()[-12:]))
            break
        n0 = len(events)
        action()
        showing = question_showing()
        attempts.append(dict(name=name, showing=showing, texts=d.texts()[-12:], events=events[n0:]))
        print(name, 'showing' if showing else 'gone', d.texts()[-6:], events[n0:], flush=True)
        if not showing:
            break

    load = dict(reached=not question_showing())
    if load['reached']:
        # /.., /Beta, /Gamma in alphabetical order.
        s.turn(-8, after_ms=80)
        s.turn(2, after_ms=150)
        s.tap(flows.BTN_ENTER, after_ms=4000)
        if pool(vp)['project'] == 'Project':
            s.run_ms(8000)
        load['texts'] = d.texts()[-16:]
        load['project'] = pool(vp)['project']
    after = dict(meta=meta(vp), pool=pool(vp))
    after['hashes'] = [span_hash(vp, r) for r in after['pool']['rows']]
    report = dict(before=before, attempts=attempts, load=load, after=after, calls=calls,
                  writes=writes, events=events, before_writes=before_writes)
    with open(os.path.join(OUT, 'project_load.json'), 'w') as f:
        json.dump(report, f, indent=1)
    print('project', after['pool']['project'], 'rows', after['pool']['rows'], 'cursor', after['meta'])


if __name__ == '__main__':
    t0 = time.time()
    main()
    print('elapsed', round(time.time() - t0, 1))
