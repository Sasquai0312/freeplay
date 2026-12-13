#!/usr/bin/env python3
"""A2J-S0B offline validation of the stock SDRAM bump allocator and sample playback.

Research instrumentation only. It does not patch firmware, take the edit lock, or mask
interrupts. PCM bytes are read only for spans this process recorded as returns from
0x600ab610. Audio Lab scenarios are not run: the frozen session image is not on disk
and this phase does not link firmware.

usage: a2js0b_validate.py [--ppf PATH] [--out DIR]
"""
import hashlib
import json
import os
import struct
import sys
import time
import wave

from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_LR

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'cfw', 'vdev'), os.path.join(ROOT, 'cfw', 'tools'),
                os.path.join(ROOT, 'cfw', 'tests')]

ARENA = 0x20004D10
CURSOR = 0x20004D14
REMAIN = 0x20004D18
ALLOC = 0x600AB610
RESET = 0x600AB63C
BASE = 0x80000000
CAP = 0x02000000
END = 0x82000000
LOCK = 0x2001DAF4
APP_PATMGR, PROJ_POOL = 0x4430, 0x418
ENTRY, SLOTS = 0x38, 255
BOOT_MS = 23000
VOICE_LO, VOICE_HI = 0x60112E80, 0x60113200

SCRATCH = 0x2007E000
WATCH = 0x2007F000


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def make_wav(path):
    frames = 2048
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(44100)
        body = bytearray()
        for i in range(frames):
            body += struct.pack('<h', (i * 17) & 0x7fff)
        w.writeframes(body)
    return frames * 2


def copy_tree(image, src, dst):
    import pyfat
    fs = pyfat.Fat32(image)
    out = {}

    def rec(path, dest):
        for name, attr, _size in fs.listdir(path):
            sp = path.rstrip('/') + '/' + name
            dp = dest.rstrip('/') + '/' + name
            if attr & 0x10:
                rec(sp, dp)
            else:
                out[dp] = fs.read_file(sp)
    rec(src, dst)
    fs.close()
    return out


class Watch:
    def __init__(self, vp):
        self.vp = vp
        self.phase = 'setup'
        self.arena = []
        self.pcm_counts = {}
        self.pcm_samples = []
        self.host = []
        self.spans = []
        self.hooks = []
        self.cpu_hits = []
        self.host_hits = []
        orig = vp.mu.mem_write

        def host_write(addr, data):
            data = bytes(data)
            self._note_host(addr, data)
            return orig(addr, data)

        vp.mu.mem_write = host_write
        self._orig = orig

    def _ctx(self):
        vp = self.vp
        if vp.ipsr:
            return f'ipsr-{vp.ipsr}'
        if getattr(vp, '_in_audio', False):
            return 'audio-callback-cpu'
        return 'thread'

    def _note_host(self, addr, data):
        for sp in self.spans:
            if addr < sp['end'] and addr + len(data) > sp['ptr']:
                rec = dict(phase=self.phase, addr=addr, n=len(data), ctx='host-mem_write')
                self.host.append(rec)
                if len(self.host) <= 40:
                    self.host_hits.append(rec)
                break
        if WATCH <= addr < WATCH + 0x100:
            self.host_hits.append(dict(phase=self.phase, addr=addr, n=len(data), ctx='host-mem_write'))

    def on_cpu(self, mu, access, addr, size, value, _):
        pc = self.vp.pc()
        ctx = self._ctx()
        if addr in (CURSOR, REMAIN) or (CURSOR <= addr < REMAIN + 4):
            self.arena.append(dict(
                kind='meta-write', phase=self.phase, addr=addr, size=size, value=value & 0xFFFFFFFF,
                pc=pc, ctx=ctx, ms=getattr(self.vp, 'ms', 0)))
        for i, sp in enumerate(self.spans):
            if sp['ptr'] <= addr < sp['end']:
                key = (i, pc, ctx, self.phase)
                c = self.pcm_counts.get(key, 0) + 1
                self.pcm_counts[key] = c
                if c <= 3 and len(self.pcm_samples) < 80:
                    self.pcm_samples.append(dict(
                        span=i, addr=addr, size=size, pc=pc, ctx=ctx, phase=self.phase,
                        ms=getattr(self.vp, 'ms', 0)))
                break
        if WATCH <= addr < WATCH + 0x100:
            self.cpu_hits.append(dict(addr=addr, size=size, value=value & 0xFFFFFFFF, pc=pc, ctx=ctx))

    def arm_meta(self):
        h = self.vp.mu.hook_add(UC_HOOK_MEM_WRITE, self.on_cpu, begin=CURSOR, end=REMAIN + 3)
        self.hooks.append(h)

    def arm_scratch(self):
        h = self.vp.mu.hook_add(UC_HOOK_MEM_WRITE, self.on_cpu, begin=WATCH, end=WATCH + 0xFF)
        self.hooks.append(h)

    def arm_span(self, ptr, size, origin):
        if size < 1024 or not (BASE <= ptr < END) or ptr + size > END:
            return None
        sp = dict(ptr=ptr, size=size, end=ptr + size, origin=origin, phase=self.phase)
        self.spans.append(sp)
        self.vp.mu.hook_add(UC_HOOK_MEM_WRITE, self.on_cpu, begin=ptr, end=ptr + size - 1)
        return len(self.spans) - 1

    def meta(self):
        vp = self.vp
        cur, rem = vp.r32(CURSOR), vp.r32(REMAIN)
        return dict(cursor=cur, remaining=rem, consistent=(cur + rem == END),
                    aligned=(cur & 3) == 0, in_arena=BASE <= cur <= END, rem_ok=rem <= CAP,
                    lock=vp.r32(LOCK))

    def checksum(self, span):
        vp = self.vp
        h = hashlib.sha256()
        ptr, left = span['ptr'], span['size']
        while left:
            n = min(left, 4096)
            h.update(bytes(vp.mu.mem_read(ptr, n)))
            ptr += n
            left -= n
        return h.hexdigest()


def static_scan(ppf):
    from imgtool import Image
    im = Image.from_ppf(ppf, 0x60030000)
    targets = {ALLOC: 'alloc', RESET: 'reset'}
    hits = {k: [] for k in targets}
    blob = im.b
    base = im.base
    for off in range(0, len(blob) - 3, 2):
        hw1 = blob[off] | (blob[off + 1] << 8)
        hw2 = blob[off + 2] | (blob[off + 3] << 8)
        if (hw1 & 0xF800) != 0xF000 or (hw2 & 0x8000) != 0x8000:
            continue
        s = (hw1 >> 10) & 1
        imm10 = hw1 & 0x3FF
        j1 = (hw2 >> 13) & 1
        j2 = (hw2 >> 11) & 1
        i1 = (~(j1 ^ s)) & 1
        i2 = (~(j2 ^ s)) & 1
        prefix = hw2 & 0xD000
        if prefix == 0xD000:
            kind = 'BL'
            imm11 = hw2 & 0x7FF
        elif prefix == 0x9000:
            kind = 'B.W'
            imm11 = hw2 & 0x7FF
        elif prefix == 0xC000:
            kind = 'BLX'
            imm11 = (hw2 >> 1) & 0x3FF
            imm32 = (s << 24) | (i1 << 23) | (i2 << 22) | (imm10 << 12) | ((hw2 & 0x7FE) << 1)
            if s:
                imm32 -= 1 << 25
            dest = (base + off + 4 + imm32) & 0xFFFFFFFF
            if dest in targets:
                hits[dest].append(dict(at=base + off, kind=kind))
            continue
        else:
            continue
        imm32 = (s << 24) | (i1 << 23) | (i2 << 22) | (imm10 << 12) | (imm11 << 1)
        if s:
            imm32 -= 1 << 25
        dest = (base + off + 4 + imm32) & 0xFFFFFFFF
        if dest in targets:
            hits[dest].append(dict(at=base + off, kind=kind))
    lits = []
    want = {0x20004D10, 0x20004D14, 0x20004D18, 0x60076BE8, 0x600AB611, 0x600AB63C, 0x600AB63D}
    for off in range(0, len(blob) - 3, 4):
        v = int.from_bytes(blob[off:off + 4], 'little')
        if v in want:
            lits.append(dict(at=base + off, value=v))
    return dict(edges={hex(k): v for k, v in hits.items()}, literals=lits)


def coverage(vp, watch):
    """Positive and negative tests against scratch DTCM. The real arena is not the target."""
    mu = vp.mu
    # str r1, [r0]; bx lr
    mu.mem_write(SCRATCH, bytes.fromhex('01607047'))
    # bx lr
    mu.mem_write(SCRATCH + 8, bytes.fromhex('7047'))
    watch.arm_scratch()
    before = len(watch.cpu_hits)
    mu.mem_write(WATCH, b'\x11\x22\x33\x44')
    host_seen = any(h.get('addr') == WATCH for h in watch.host_hits)
    cpu_after_host = len(watch.cpu_hits) - before
    vp.call_fn(SCRATCH | 1, WATCH + 0x10, 0xA5A5A5A5)
    cpu_store = [h for h in watch.cpu_hits if h['addr'] == WATCH + 0x10]
    before_neg = len(watch.cpu_hits)
    vp.call_fn(SCRATCH + 8 | 1)
    neg = len(watch.cpu_hits) - before_neg

    fake = WATCH + 0x40
    mu.mem_write(fake, struct.pack('<III', 0x60076BE8, WATCH + 0x80, 0x40))
    watch.phase = 'coverage-alloc'
    vp.hook_addr(ALLOC, lambda v: watch.arena.append(dict(
        kind='alloc-enter', phase=watch.phase, arena=v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF,
        size=v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF,
        lr=v.mu.reg_read(UC_ARM_REG_LR) & 0xFFFFFFFF, ctx=watch._ctx())))
    vp.hook_addr(RESET, lambda v: watch.arena.append(dict(
        kind='reset-enter', phase=watch.phase, arena=v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF,
        ctx=watch._ctx())))
    ret = vp.call_fn(ALLOC | 1, fake, 8)
    cur, rem = struct.unpack('<II', bytes(mu.mem_read(fake + 4, 8)))
    watch.phase = 'coverage-reset'
    vp.call_fn(RESET | 1, fake)
    cur2, rem2 = struct.unpack('<II', bytes(mu.mem_read(fake + 4, 8)))
    return dict(
        host_write_seen_by_host_log=host_seen,
        host_write_seen_by_cpu_hook=cpu_after_host,
        cpu_store_detected=bool(cpu_store) and cpu_store[-1]['value'] == 0xA5A5A5A5,
        cpu_store_pc=cpu_store[-1]['pc'] if cpu_store else None,
        negative_call_added_cpu_hits=neg,
        fake_alloc_return=ret,
        fake_cursor_after_alloc=cur,
        fake_remaining_after_alloc=rem,
        alloc_enter_seen=any(e.get('kind') == 'alloc-enter' and e.get('arena') == fake for e in watch.arena),
        reset_enter_seen=any(e.get('kind') == 'reset-enter' and e.get('arena') == fake for e in watch.arena),
        fake_cursor_after_reset=cur2,
        fake_remaining_after_reset=rem2,
    )


def pool_entries(vp):
    app = vp.profile['app']
    proj = vp.r32(app + APP_PATMGR)
    pool = vp.r32(proj + PROJ_POOL)
    ents = vp.r32(pool + 4)
    rows = []
    if not ents:
        return dict(proj=proj, pool=pool, entries=ents, rows=rows)
    for i in range(SLOTS):
        e = ents + i * ENTRY
        begin, end = vp.r32(e), vp.r32(e + 4)
        n = (end - begin) // 4
        chans = []
        if 0 < n <= 8 and BASE <= begin < END:
            chans = [vp.r32(begin + 4 * k) for k in range(n)]
        frames = vp.r32(e + 0xC)
        if not frames and not chans:
            continue
        name = bytes(vp.mu.mem_read(e + 0x14, 36)).split(b'\0')[0].decode('latin1', 'replace')
        rows.append(dict(slot=i, entry=e, frames=frames, chans=chans, name=name))
    return dict(proj=proj, pool=pool, entries=ents, rows=rows)


def voice_hits(vp, pointers):
    """Find stored copies of a channel pointer. Does not load the samples."""
    hits = []
    want = set(pointers)
    if not want:
        return hits
    for base, size in ((0x20000000, 512 * 1024), (0x20200000, 1024 * 1024)):
        blob = bytes(vp.mu.mem_read(base, size))
        for p in want:
            needle = struct.pack('<I', p)
            start = 0
            while True:
                i = blob.find(needle, start)
                if i < 0 or len(hits) > 32:
                    break
                addr = base + i
                active = None
                if i >= 4:
                    active = blob[i - 4]
                hits.append(dict(addr=addr, pointer=p, byte_before=active))
                start = i + 4
    return hits


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--ppf', default='/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf')
    ap.add_argument('--out', default='/tmp/a2js0b-run')
    ap.add_argument('--card-src', default='/tmp/a2ja-vplay/sd.img')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    work = os.environ.setdefault('VPLAY_DIR', '/tmp/a2js0b-vplay')
    os.makedirs(work, exist_ok=True)
    t0 = time.time()
    logf = open(os.path.join(a.out, 'run.log'), 'w')

    def log(msg):
        print(msg, flush=True)
        logf.write(msg + '\n')
        logf.flush()

    report = dict(ppf=a.ppf, ppf_sha256=sha256_file(a.ppf), started=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
    log('static scan')
    report['static'] = static_scan(a.ppf)
    log(f"reset edges {report['static']['edges'].get(hex(RESET))} alloc edges {len(report['static']['edges'].get(hex(ALLOC), []))}")

    import boot
    wav_path = os.path.join(a.out, 'probe.wav')
    nbytes = make_wav(wav_path)
    files = {'/Samples/probe.wav': open(wav_path, 'rb').read()}
    log(f'probe.wav {nbytes} bytes')
    if os.path.exists(a.card_src):
        copied = copy_tree(a.card_src, '/workspace', '/Projects/Beta')
        files.update(copied)
        log(f'copied {len(copied)} workspace files to /Projects/Beta ({sum(len(v) for v in copied.values())} bytes)')
    report['card_files'] = sorted(files)

    log('coverage machine')
    vp = boot.make(a.ppf, fresh=False)
    watch = Watch(vp)
    cov = coverage(vp, watch)
    report['coverage'] = {k: (hex(v) if isinstance(v, int) and v > 255 else v) for k, v in cov.items()}
    log('coverage ' + json.dumps(report['coverage']))
    if not (cov['cpu_store_detected'] and cov['host_write_seen_by_host_log']
            and cov['host_write_seen_by_cpu_hook'] == 0 and cov['alloc_enter_seen']
            and cov['reset_enter_seen'] and cov['fake_cursor_after_reset'] == BASE):
        log('coverage failed; not booting')
        with open(os.path.join(a.out, 'report.json'), 'w') as f:
            json.dump(report, f, indent=1)
        return
    # Drop the coverage machine. Boot a clean one so the fake calls are not in the scenario trace.
    del vp, watch

    snap = os.path.join(work, 'stock.boot.snap')
    boot_box = {}

    def boot_setup(vp):
        w = Watch(vp)
        w.phase = 'boot'
        w.arm_meta()

        def on_alloc(v):
            arena = v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF
            size = v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF
            meta = w.meta()
            w.arena.append(dict(kind='alloc-enter', phase='boot', arena=arena, size=size,
                                 lr=v.mu.reg_read(UC_ARM_REG_LR) & 0xFFFFFFFF, ctx=w._ctx(),
                                 ms=getattr(v, 'ms', 0), cursor=meta['cursor'], remaining=meta['remaining']))

        def on_reset(v):
            meta = w.meta()
            w.arena.append(dict(kind='reset-enter', phase='boot',
                                 arena=v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF,
                                 ctx=w._ctx(), ms=getattr(v, 'ms', 0),
                                 cursor=meta['cursor'], remaining=meta['remaining']))

        vp.hook_addr(ALLOC, on_alloc)
        vp.hook_addr(RESET, on_reset)
        boot_box['watch'] = w

    if not os.path.exists(snap):
        import stage
        if not os.path.exists(os.path.join(ROOT, 'rebuild', 'export', 'functions.tsv')):
            boot.fnnames = lambda: hex
        log('booting stock image with allocator watches')
        stage.stage(a.ppf, None, snap, insns=BOOT_MS * 100_000, seconds=3600, quiet=True,
                    sd_files=files, setup=boot_setup)
    bw = boot_box.get('watch')
    if bw:
        resets = [e for e in bw.arena if e['kind'] == 'reset-enter']
        allocs = [e for e in bw.arena if e['kind'] == 'alloc-enter']
        report['boot'] = dict(
            resets=len(resets), allocs=len(allocs),
            reset_arenas=sorted({e['arena'] for e in resets}),
            first_cursor=resets[0]['cursor'] if resets else None,
            last_cursor=allocs[-1]['cursor'] if allocs else (resets[-1]['cursor'] if resets else None),
            rewind=any(e['kind'] == 'meta-write' and e['addr'] == CURSOR and e['value'] < BASE for e in bw.arena),
            pcm_write_groups=len(bw.pcm_counts),
            final=bw.meta())
        log(f"boot resets {report['boot']['resets']} allocs {report['boot']['allocs']} final {bw.meta()}")
    log(f'boot snap ready {time.time() - t0:.0f}s')

    import flows
    import hle
    from vdev_slice import Device
    d = Device(a.ppf, snap)
    s, vp = d.s, d.vp
    vp.eve.max_log = 2_000_000
    watch = Watch(vp)
    watch.arm_meta()
    watch.arm_scratch()

    def on_alloc(v):
        arena = v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF
        size = v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF
        lr = v.mu.reg_read(UC_ARM_REG_LR) & 0xFFFFFFFF
        meta = watch.meta()
        rec = dict(kind='alloc-enter', phase=watch.phase, arena=arena, size=size, lr=lr,
                   ctx=watch._ctx(), ms=v.ms, **{f'at_{k}': meta[k] for k in ('cursor', 'remaining')})
        watch.arena.append(rec)
        if arena == ARENA and BASE <= meta['cursor'] < END:
            aligned = size if (size & 3) == 0 else (size + 4) & ~3
            watch.arm_span(meta['cursor'], aligned, 'alloc')

    def on_reset(v):
        arena = v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF
        meta = watch.meta()
        watch.arena.append(dict(kind='reset-enter', phase=watch.phase, arena=arena, ctx=watch._ctx(),
                                 ms=v.ms, cursor=meta['cursor'], remaining=meta['remaining']))

    vp.hook_addr(ALLOC, on_alloc)
    vp.hook_addr(RESET, on_reset)

    def scenario(name, fn):
        watch.phase = name
        log(f'-- {name}')
        meta0 = watch.meta()
        n_arena, n_pcm, n_host = len(watch.arena), sum(watch.pcm_counts.values()), len(watch.host)
        err = None
        try:
            extra = fn() or {}
        except Exception as e:
            err = repr(e)
            extra = {}
            log(f'EXCEPTION {name}: {err}')
        meta1 = watch.meta()
        pcm_now = {}
        for (span, pc, ctx, phase), n in watch.pcm_counts.items():
            if phase == name:
                pcm_now.setdefault(span, []).append(dict(pc=pc, ctx=ctx, n=n))
        row = dict(id=name, error=err, meta0=meta0, meta1=meta1,
                   allocs=[e for e in watch.arena[n_arena:] if e.get('kind') == 'alloc-enter'],
                   resets=[e for e in watch.arena[n_arena:] if e.get('kind') == 'reset-enter'],
                   meta_writes=len(watch.arena) - n_arena,
                   pcm_writes=sum(watch.pcm_counts.values()) - n_pcm,
                   host_writes=len(watch.host) - n_host,
                   pcm_by_span=pcm_now, extra=extra, stopped=vp.stopped)
        report.setdefault('scenarios', []).append(row)
        log(f"  cursor {meta0['cursor']:#x}->{meta1['cursor']:#x} rem {meta0['remaining']:#x}->{meta1['remaining']:#x} "
            f"alloc {len(row['allocs'])} reset {len(row['resets'])} pcm {row['pcm_writes']} host {row['host_writes']} "
            f"consistent {meta1['consistent']}")
        return row

    def live_spans():
        return [sp for sp in watch.spans if sp['origin'] == 'alloc' and sp['phase'] != 'coverage-alloc']

    s.run_ms(200)
    scenario('AV1', lambda: dict(pool=pool_entries(vp)))

    def av2():
        flows.load_samples(s, [0], settle_ms=2500)
        flows.close_menu(s)
        pool = pool_entries(vp)
        sums = []
        for sp in watch.spans:
            if sp['size'] >= 1024:
                sums.append(dict(ptr=sp['ptr'], size=sp['size'], sha256=watch.checksum(sp)))
        return dict(pool=pool, checksums=sums, texts=d.texts()[-12:])
    scenario('AV2', av2)

    def readers(pointers):
        return voice_hits(vp, pointers)

    def pointers_of(pool):
        out = []
        for row in pool['rows']:
            out.extend(p for p in row['chans'] if BASE <= p < END)
        return out

    play = dict(ptrs=[])

    def av5():
        pool = pool_entries(vp)
        play['ptrs'] = pointers_of(pool)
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
        s.run_ms(500)
        return dict(voices=readers(play['ptrs']), audio_blocks=getattr(vp, 'audio_blocks', 0),
                    note='transport started, 500 ms with the audio callback enabled')
    scenario('AV5', av5)

    def av6():
        s.run_ms(2500)
        return dict(voices=readers(play['ptrs']), audio_blocks=getattr(vp, 'audio_blocks', 0),
                    note='continued the same transport so a short sample can reach its end')
    scenario('AV6', av6)

    def av7():
        s.tap(8, hold_ms=40, after_ms=400)
        return dict(voices=readers(play['ptrs']), audio_blocks=getattr(vp, 'audio_blocks', 0),
                    note='Play pressed again, which stops the transport')
    scenario('AV7', av7)

    scenario('AV8', lambda: dict(
        status='unsupported',
        reason='No Audition string in the stock image. No verified sample-preview gesture in the harness.'))

    def av9():
        pool = pool_entries(vp)
        ptrs = pointers_of(pool)
        s.pad(0, 0, hold_ms=30, after_ms=40)
        s.pad(0, 1, hold_ms=30, after_ms=40)
        s.tap(8, hold_ms=40, after_ms=150)
        s.run_ms(500)
        voices = readers(ptrs)
        s.tap(8, hold_ms=40, after_ms=300)
        return dict(voices_during=voices, voices_after=readers(ptrs),
                    note='two step pads on row 0; not a second sample track')
    scenario('AV9', av9)

    scenario('AV10', lambda: dict(
        status='unsupported',
        reason='Stock image has no Normalize, Trim, or Edit Sample string. Reverse at 0x6007a000 sits beside Forward in a pattern-preset list.'))

    def av3():
        before = pool_entries(vp)
        sums = [dict(ptr=sp['ptr'], size=sp['size'], sha256=watch.checksum(sp))
                for sp in watch.spans if sp['size'] >= 1024]
        flows.close_menu(s)
        flows.open_menu(s)
        for index, after in ((flows.MENU_SAMPLES, 400), (3, 3000)):
            s.turn(-64, after_ms=80)
            for _ in range(index):
                s.turn(1, after_ms=100)
            s.tap(flows.BTN_ENTER, after_ms=after)
        flows.close_menu(s)
        after = pool_entries(vp)
        sums2 = []
        for sp in watch.spans:
            if sp['size'] >= 1024:
                try:
                    sums2.append(dict(ptr=sp['ptr'], size=sp['size'], sha256=watch.checksum(sp)))
                except Exception as e:
                    sums2.append(dict(ptr=sp['ptr'], error=repr(e)))
        return dict(before=[dict(slot=r['slot'], name=r['name'], frames=r['frames'], chans=r['chans']) for r in before['rows']],
                    after=[dict(slot=r['slot'], name=r['name'], frames=r['frames'], chans=r['chans']) for r in after['rows']],
                    checksums_before=sums, checksums_after=sums2, texts=d.texts()[-15:])
    scenario('AV3', av3)

    def av4():
        flows.load_samples(s, [0], settle_ms=2500)
        flows.close_menu(s)
        return dict(pool=pool_entries(vp))
    scenario('AV4', av4)

    def av11():
        flows.close_menu(s)
        vp.eve.cmd_log.clear()
        s.tap(flows.BTN_MENU, after_ms=500)
        flows.enter_item(s, 0, after_ms=600)
        texts = d.texts()
        opened = 'Open Project' in texts
        detail = dict(file_menu_texts=texts[-30:], opened_label=opened)
        if not opened:
            detail['status'] = 'menu label not on screen'
            return detail
        # Highlight Open Project by walking from the top until the label is the newest text cluster.
        flows.close_menu(s)
        s.tap(flows.BTN_MENU, after_ms=400)
        flows.enter_item(s, 0, after_ms=400)
        idx = None
        blob = ' | '.join(texts)
        # The File submenu order is not hard-coded. Enter items until the list shows Beta or we pass 8.
        for i in range(8):
            vp.eve.cmd_log.clear()
            s.turn(-64, after_ms=60)
            for _ in range(i):
                s.turn(1, after_ms=80)
            s.tap(flows.BTN_ENTER, after_ms=800)
            got = d.texts()
            detail.setdefault('tries', []).append(got[-12:])
            if 'Beta' in got or 'Open Project' in got and 'Beta' in got:
                idx = i
                break
            if vp.stopped:
                break
            flows.close_menu(s)
            s.tap(flows.BTN_MENU, after_ms=300)
            flows.enter_item(s, 0, after_ms=300)
        if idx is None:
            detail['status'] = 'Open Project list did not show Beta'
            return detail
        vp.eve.cmd_log.clear()
        s.turn(-64, after_ms=60)
        s.tap(flows.BTN_ENTER, after_ms=4000)
        detail['after_texts'] = d.texts()[-20:]
        detail['pool'] = pool_entries(vp)
        detail['status'] = 'entered highlighted row'
        return detail
    scenario('AV11', av11)

    for name, reason in (
        ('AV12', 'Frozen session image 74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c is not on disk. Linking is not authorized.'),
        ('AV13', 'Same missing image. Playback coexistence was observed on stock firmware in AV5, not during GA_RUN.'),
        ('AV14', 'Same missing image. Cancellation during GA_RUN was not re-executed.'),
        ('AV15', 'Same missing image. Exit and reentry were not re-executed.'),
    ):
        scenario(name, lambda reason=reason: dict(status='unsupported', reason=reason))

    # Compact machine-readable traces.
    def hexify(o):
        if isinstance(o, dict):
            return {k: hexify(v) for k, v in o.items()}
        if isinstance(o, list):
            return [hexify(v) for v in o]
        if isinstance(o, int) and not isinstance(o, bool) and (o > 255 or o < 0):
            return hex(o & 0xFFFFFFFF)
        return o

    report['elapsed_s'] = round(time.time() - t0, 1)
    report['span_count'] = len(watch.spans)
    report['pcm_samples'] = watch.pcm_samples
    report['host_pcm'] = watch.host[:40]
    with open(os.path.join(a.out, 'report.json'), 'w') as f:
        json.dump(hexify(report), f, indent=1)
    log(f'wrote report {report["elapsed_s"]}s spans {len(watch.spans)} arena events {len(watch.arena)}')
    logf.close()


if __name__ == '__main__':
    main()
