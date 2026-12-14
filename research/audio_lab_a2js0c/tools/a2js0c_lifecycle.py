#!/usr/bin/env python3
"""A2J-S0C: two-sample placement, an actual Delete Unused, and a project load.

Disposable emulator card only. Does not patch firmware, take the edit lock, or
mask interrupts. PCM is hashed only while a pool entry still names the span.
"""
import collections
import hashlib
import json
import os
import shutil
import struct
import sys
import time
import wave

from unicorn import UC_HOOK_MEM_WRITE

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'cfw', 'vdev'), os.path.join(ROOT, 'cfw', 'tests')]

PPF = '/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf'
SRC_SNAP = '/tmp/a2js0b-vplay/stock.boot.snap'
SRC_SD = '/tmp/a2js0b-vplay/sd.img'
WORK = '/tmp/a2js0c-vplay'
OUT = '/tmp/a2js0c-run'
CURSOR, REMAIN = 0x20004D14, 0x20004D18
ALLOC, RESET = 0x600AB610, 0x600AB63C
BASE, END = 0x80000000, 0x82000000
BIG = 0x804D900C
BIG_N = 0x1B25E74
ENTRY = 0x38


def wav_bytes(frames, fill):
    body = bytearray()
    for i in range(frames):
        body += struct.pack('<h', fill(i) & 0xFFFF)
    import io
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(44100)
        w.writeframes(body)
    return buf.getvalue(), hashlib.sha256(body).hexdigest()


def meta(vp):
    cur, rem = vp.r32(CURSOR), vp.r32(REMAIN)
    return dict(cursor=hex(cur), remaining=hex(rem), consistent=(cur + rem == END))


def pool(vp):
    proj = vp.r32(vp.profile['app'] + 0x4430)
    p = vp.r32(proj + 0x418)
    name = bytes(vp.mu.mem_read(proj + 0x2C, 32)).split(b'\0')[0].decode('latin1', 'replace')
    words = [hex(vp.r32(p + 4 * i)) for i in range(12)]
    ents = vp.r32(p + 4)
    rows = []
    for i in range(16):
        e = ents + i * ENTRY
        begin, end, frames = vp.r32(e), vp.r32(e + 4), vp.r32(e + 0xC)
        nm = bytes(vp.mu.mem_read(e + 0x14, 24)).split(b'\0')[0].decode('latin1', 'replace')
        n = (end - begin) // 4
        chans = []
        if 0 < n <= 8 and 0x20000000 <= begin < END:
            chans = [hex(vp.r32(begin + 4 * k)) for k in range(n)]
        if frames or nm or begin != end:
            rows.append(dict(slot=i, name=nm, frames=frames, chans=chans, entry=hex(e)))
    return dict(project=name, pool=hex(p), words=words, rows=rows)


def span_hash(vp, row):
    if not row['chans'] or not row['frames']:
        return None
    ptr = int(row['chans'][0], 16)
    n = row['frames'] * 2 * max(1, len(row['chans']))
    if not (BIG <= ptr < BIG + BIG_N) or ptr + n > BIG + BIG_N or n > 2_000_000:
        return dict(ptr=hex(ptr), refused=True, nbytes=n)
    h = hashlib.sha256(bytes(vp.mu.mem_read(ptr, n))).hexdigest()
    return dict(ptr=hex(ptr), nbytes=n, sha256=h)


class Log:
    def __init__(self, vp):
        self.vp = vp
        self.phase = 'setup'
        self.cpu = collections.Counter()
        self.host = collections.Counter()
        self.cpu_range = {}
        self.host_range = [None, None]
        self.calls = []
        orig = vp.mu.mem_write

        def host_write(addr, data):
            data = bytes(data)
            if addr < BIG + BIG_N and addr + len(data) > BIG:
                self.host[(addr, len(data), self.phase)] += 1
                lo = max(addr, BIG)
                hi = min(addr + len(data), BIG + BIG_N)
                if self.host_range[0] is None or lo < self.host_range[0]:
                    self.host_range[0] = lo
                if self.host_range[1] is None or hi > self.host_range[1]:
                    self.host_range[1] = hi
            return orig(addr, data)

        vp.mu.mem_write = host_write
        vp.mu.hook_add(UC_HOOK_MEM_WRITE, self.on_cpu, begin=BIG, end=BIG + BIG_N - 1)
        vp.hook_addr(ALLOC, lambda v: self.calls.append(
            dict(kind='alloc', phase=self.phase, ms=v.ms, size=v.mu.reg_read(1) & 0xFFFFFFFF,
                 lr=hex(v.mu.reg_read(14) & 0xFFFFFFFE))))
        vp.hook_addr(RESET, lambda v: self.calls.append(
            dict(kind='reset', phase=self.phase, ms=v.ms, arena=hex(v.mu.reg_read(0) & 0xFFFFFFFF))))

    def on_cpu(self, mu, access, addr, size, value, _):
        key = (self.vp.pc(), size, self.phase, 'audio' if getattr(self.vp, '_in_audio', False) else self.vp.ipsr)
        self.cpu[key] += 1
        rec = self.cpu_range.setdefault(key, [addr, addr])
        rec[0] = min(rec[0], addr)
        rec[1] = max(rec[1], addr + size)

    def take(self, phase):
        cpu = []
        for (pc, size, ph, ctx), n in self.cpu.items():
            if ph != phase:
                continue
            lo, hi = self.cpu_range[(pc, size, ph, ctx)]
            cpu.append(dict(pc=hex(pc), size=size, n=n, ctx=ctx, lo=hex(lo), hi=hex(hi)))
        host = []
        for (addr, n, ph), c in self.host.items():
            if ph == phase:
                host.append(dict(addr=hex(addr), n=n, count=c))
        calls = [c for c in self.calls if c['phase'] == phase]
        return dict(cpu=cpu, host=host, calls=calls,
                    host_span=None if self.host_range[0] is None else [hex(self.host_range[0]), hex(self.host_range[1])])


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    if not os.path.exists(os.path.join(WORK, 'sd.img')):
        shutil.copy(SRC_SD, os.path.join(WORK, 'sd.img'))
        shutil.copy(SRC_SNAP, os.path.join(WORK, 'stock.boot.snap'))
    sys.path.insert(0, os.path.join(ROOT, 'cfw', 'vdev'))
    import pyfat
    payloads = {}
    specs = [
        ('aa_short.wav', 800, lambda i: 0x1111),
        ('bb_long.wav', 1500, lambda i: (i * 3) & 0x7FFF),
        ('cc_new.wav', 400, lambda i: 0x2222),
    ]
    fs = pyfat.Fat32(os.path.join(WORK, 'sd.img'))
    for name, frames, fill in specs:
        data, digest = wav_bytes(frames, fill)
        payloads[name] = dict(frames=frames, sha256=digest, nbytes=frames * 2)
        path = '/Samples/' + name
        if fs._lookup(path) is None:
            fs.write_file(path, data)
    listing = [n for n, a, s in fs.listdir('/Samples')]
    fs.close()
    os.environ['VPLAY_DIR'] = WORK
    import flows
    import hle
    from vdev_slice import Device
    d = Device(PPF, os.path.join(WORK, 'stock.boot.snap'))
    s, vp = d.s, d.vp
    vp.eve.max_log = 2_000_000
    log = Log(vp)
    report = dict(listing=listing, payloads=payloads, scenarios=[])

    def run(name, fn):
        log.phase = name
        log.host_range = [None, None]
        print('--', name, flush=True)
        m0 = meta(vp)
        p0 = pool(vp)
        err = None
        try:
            extra = fn() or {}
        except Exception as e:
            err = repr(e)
            extra = {}
            print('EXC', name, err, flush=True)
        row = dict(id=name, error=err, meta0=m0, meta1=meta(vp), pool=pool(vp),
                   hashes=[], writes=log.take(name), extra=extra)
        for r in row['pool']['rows']:
            # Hash only spans the pool still names.
            row['hashes'].append(dict(slot=r['slot'], name=r['name'], **(span_hash(vp, r) or {})))
        report['scenarios'].append(row)
        with open(os.path.join(OUT, 'lifecycle.json'), 'w') as f:
            json.dump(report, f, indent=1)
        print(' ', m0['cursor'], '->', row['meta1']['cursor'], 'proj', row['pool']['project'],
              'slots', [(r['slot'], r['name'], r['frames'], r['chans']) for r in row['pool']['rows']],
              'cpu', len(row['writes']['cpu']), 'host', len(row['writes']['host']), flush=True)
        return row

    def import_index(idx):
        flows.open_menu(s)
        flows.enter_item(s, flows.MENU_SAMPLES)
        flows.enter_item(s, flows.SAMPLES_LOAD_FILES, after_ms=800)
        for _ in range(idx + 1):
            s.turn(1, after_ms=120)
        seen = d.texts()[-12:]
        s.tap(flows.BTN_SOFT3, after_ms=800)
        s.tap(flows.BTN_ENTER, after_ms=800)
        s.tap(flows.BTN_SOFT3, after_ms=500)
        s.tap(flows.BTN_ENTER, after_ms=2500)
        flows.close_menu(s)
        return dict(index=idx, browser=seen, after=d.texts()[-8:])

    order = {n: i for i, n in enumerate(listing)}
    run('PL1', lambda: import_index(order['aa_short.wav']))
    run('PL2', lambda: import_index(order['bb_long.wav']))

    def play():
        ptrs = []
        for r in pool(vp)['rows']:
            ptrs.extend(int(c, 16) for c in r['chans'])
        hle.enable_audio(vp)
        orig = vp.periodic[-1]

        def wrapped(v):
            v._in_audio = True
            try:
                orig(v)
            finally:
                v._in_audio = False
        vp.periodic[-1] = wrapped
        s.pad(0, 0, hold_ms=40, after_ms=80)
        s.tap(8, hold_ms=40, after_ms=200)
        s.run_ms(400)
        copies = []
        blob = bytes(vp.mu.mem_read(0x20000000, 0x80000))
        pobj = int(pool(vp)['pool'], 16)
        owned = {pobj + 0x0C, pobj + 0x14}
        for p in ptrs:
            needle = struct.pack('<I', p)
            start = 0
            while len(copies) < 16:
                i = blob.find(needle, start)
                if i < 0:
                    break
                addr = 0x20000000 + i
                if addr not in owned:
                    copies.append(dict(addr=hex(addr), ptr=hex(p)))
                start = i + 4
        s.tap(8, hold_ms=40, after_ms=200)
        return dict(audio_blocks=getattr(vp, 'audio_blocks', 0), voice_copies=copies)
    run('PL11', play)

    def delete():
        before = [(r['slot'], r['name'], r['frames'], r['chans']) for r in pool(vp)['rows']]
        flows.close_menu(s)
        flows.open_menu(s)
        for index, after in ((flows.MENU_SAMPLES, 400), (3, 2500)):
            s.turn(-64, after_ms=80)
            for _ in range(index):
                s.turn(1, after_ms=100)
            s.tap(flows.BTN_ENTER, after_ms=after)
        flows.close_menu(s)
        after = [(r['slot'], r['name'], r['frames'], r['chans']) for r in pool(vp)['rows']]
        return dict(before=before, after=after, texts=d.texts()[-12:])
    run('PL3', delete)
    run('PL4', lambda: import_index(order['cc_new.wav']))
    run('PL5', lambda: dict(note='comparison row; no new UI',
                            words=pool(vp)['words']))

    def open_project():
        flows.close_menu(s)
        vp.eve.cmd_log.clear()
        s.tap(flows.BTN_MENU, after_ms=400)
        flows.enter_item(s, 0, after_ms=400)
        flows.enter_item(s, 1, after_ms=700)
        tiles = d.tiles()
        texts = d.texts()[-20:]
        choice = None
        if 'No' in tiles:
            idx = tiles.index('No')
            choice = 0 if idx == 0 else 3
            s.tap(choice, hold_ms=50, after_ms=700)
        after = dict(tiles=tiles, texts=texts, choice=choice, after_choice=d.texts()[-16:],
                     tiles_after=d.tiles())
        if 'the current project?' in ' '.join(after['after_choice']):
            after['status'] = 'dialog still up'
            return after
        # Browser should list /Beta. Step onto it and enter.
        s.turn(-8, after_ms=60)
        s.turn(1, after_ms=100)
        s.tap(flows.BTN_ENTER, after_ms=12000)
        if pool(vp)['project'] == 'Project':
            s.run_ms(15000)
        after['after_enter'] = d.texts()[-16:]
        after['status'] = 'enter sent'
        after['project_after'] = pool(vp)['project']
        return after
    run('PL6', open_project)
    # PL7 and PL8 are the same execution as PL6 when the dialog and the load
    # happen together. Separate rows record the resulting project identity.
    run('PL7', lambda: dict(project=pool(vp)['project'], last=report['scenarios'][-1]['extra'].get('status')
                            if report['scenarios'] else None))
    run('PL8', lambda: dict(project=pool(vp)['project'], rows=[
        (r['slot'], r['name'], r['frames'], r['chans']) for r in pool(vp)['rows']]))
    run('PL9', lambda: dict(words=pool(vp)['words'], meta=meta(vp)))

    def second():
        # New Project is the first File item. Record whether a second transition runs.
        flows.close_menu(s)
        vp.eve.cmd_log.clear()
        s.tap(flows.BTN_MENU, after_ms=400)
        flows.enter_item(s, 0, after_ms=300)
        flows.enter_item(s, 0, after_ms=1500)
        tiles = d.tiles()
        if 'No' in tiles:
            s.tap(0 if tiles.index('No') == 0 else 3, hold_ms=40, after_ms=4000)
        return dict(tiles=tiles, texts=d.texts()[-12:], project=pool(vp)['project'])
    run('PL10', second)

    report['elapsed_s'] = None
    with open(os.path.join(OUT, 'lifecycle.json'), 'w') as f:
        json.dump(report, f, indent=1)
    print('wrote', OUT, 'slots', report['scenarios'][-1]['pool']['project'])


if __name__ == '__main__':
    t0 = time.time()
    main()
    print('elapsed', round(time.time() - t0, 1))
