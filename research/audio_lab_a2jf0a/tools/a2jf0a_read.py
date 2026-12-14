#!/usr/bin/env python3
"""Controlled stock-firmware file reads on a disposable emulator card.

Opens /Samples/probe.wav through fw_file_open / fw_file_read / fw_file_close.
Between reads the native main loop runs until emulated milliseconds advance.
This is not a UI workflow and it does not link an extension. The emulator
replaces disk_read, so sector fills here are emulator-mediated.
"""
import hashlib
import json
import os
import shutil
import sys

from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm_const import (
    UC_ARM_REG_CPSR, UC_ARM_REG_IPSR, UC_ARM_REG_LR, UC_ARM_REG_PC,
    UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3,
)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'cfw', 'vdev'), os.path.join(ROOT, 'cfw', 'tests')]

PPF = '/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf'
SRC_IMG = '/tmp/a2js0c-vplay/sd.img'
SRC_SNAP = '/tmp/a2js0c-vplay/stock.boot.snap'
WORK = '/tmp/a2jf0a-vplay'
OUT = os.path.join(os.path.dirname(__file__), '..', 'results')

OPEN, READ, CLOSE = 0x600AA8D0, 0x600AA920, 0x600AA894
NEW, FREE = 0x600AAB64, 0x601546D8
DISK = 0x600BBCD0
FA_READ = 1


def ram_ok(a):
    return (0x20000000 <= a < 0x20080000) or (0x20200000 <= a < 0x20300000) or (0x80000000 <= a < 0x82000000)


def main():
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    img = os.path.join(WORK, 'sd.img')
    if not os.path.exists(img):
        shutil.copy(SRC_IMG, img)
    os.environ['VPLAY_DIR'] = WORK
    sys.path.insert(0, os.path.join(ROOT, 'cfw', 'vdev'))
    from pyfat import Fat32
    blob = Fat32(img).read_file('/Samples/probe.wav')
    if not blob or blob[:4] != b'RIFF':
        raise SystemExit('fixture missing')
    file_sha = hashlib.sha256(blob).hexdigest()

    from session import Session
    s = Session(SRC_SNAP, ppf=PPF)
    vp = s.vp
    rows = []
    allocs = []
    frees = []
    disks = []
    late = []
    watch = {'on': False, 'lo': 0, 'hi': 0}

    def note(kind, **kw):
        rows.append(dict(kind=kind, ms=vp.ms, icount=vp.icount, **kw))

    def on_new(v):
        allocs.append(dict(ms=v.ms, size=v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF,
                           lr=v.mu.reg_read(UC_ARM_REG_LR) & ~1))

    def on_free(v):
        frees.append(dict(ms=v.ms, ptr=v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF,
                          size=v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF))

    inject = {'left': 0, 'ran': 0}

    def on_disk(v, pdrv, buff, sector, count):
        # Replaces the emulator disk_read hook. Do not add a second hook at this
        # address: hook_addr keeps one Python function per address, so a second
        # registration would drop the emulator fill and run the stock USDHC wait.
        disks.append(dict(ms=v.ms, pdrv=pdrv, buff=buff, sector=sector, count=count,
                          ipsr=v.mu.reg_read(UC_ARM_REG_IPSR) & 0x1FF))
        if inject['left'] > 0:
            inject['left'] -= 1
            inject['ran'] += 1
            return 4
        if pdrv != 2:
            return 4
        v.mu.mem_write(buff, v.card.read(sector, count))
        return 0

    def disk_hit(v):
        mu = v.mu
        args = [mu.reg_read(r) & 0xFFFFFFFF for r in
                (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)]
        ret = on_disk(v, *args)
        mu.reg_write(UC_ARM_REG_R0, (ret or 0) & 0xFFFFFFFF)
        mu.reg_write(UC_ARM_REG_PC, mu.reg_read(UC_ARM_REG_LR))

    vp.hook_addr(NEW, on_new)
    vp.hook_addr(FREE, on_free)
    # One hook already occupies disk_read. Replace its Python target in place.
    vp.addr_hooks[DISK] = disk_hit
    orig_write = vp.mu.mem_write

    def host_write(addr, data):
        data = bytes(data)
        if watch['on'] and addr < watch['hi'] and addr + len(data) > watch['lo']:
            late.append(dict(ms=vp.ms, addr=addr, n=len(data), pc=vp.pc()))
        return orig_write(addr, data)

    vp.mu.mem_write = host_write
    cpu_hits = []

    def on_cpu(_mu, _access, addr, size, _value, _user):
        if watch['on']:
            cpu_hits.append(dict(ms=vp.ms, addr=addr, size=size, pc=vp.pc()))

    ctx = {}

    def on_read_enter(v):
        ctx['ipsr'] = v.mu.reg_read(UC_ARM_REG_IPSR) & 0x1FF
        ctx['cpsr'] = v.mu.reg_read(UC_ARM_REG_CPSR)

    vp.hook_addr(READ, on_read_enter)
    vp.hook_addr(OPEN, on_read_enter)

    def call_live(addr, *args, budget_ms=400):
        """Run a firmware call while SysTick and the main loop keep going.

        call_fn freezes the scheduler, and the file wrapper's waits never finish
        there. This starts the call from the current context and stops when it
        returns, or when budget_ms of emulated time has passed.
        """
        box = {}
        vp.async_call(addr, *args, done=lambda r: box.__setitem__('ret', r & 0xFFFFFFFF))
        ms0, ic0 = vp.ms, vp.icount
        limit = ms0 + budget_ms

        def chunk(v):
            if 'ret' in box or v.ms >= limit:
                v.stopped = '_ok'

        vp.run(10 ** 11, on_chunk=chunk)
        if vp.stopped == '_ok':
            vp.stopped = None
        return box.get('ret'), vp.ms - ms0, vp.icount - ic0

    def alloc(n):
        before = len(allocs)
        p = vp.call_fn(NEW, n) & 0xFFFFFFFF
        note('scratch_alloc', size=n, ptr=hex(p), stopped=vp.stopped)
        if not ram_ok(p):
            raise RuntimeError(f'operator new({n:#x}) returned {p:#x}')
        vp.mu.mem_write(p, b'\x00' * n)
        hdr = bytes(vp.mu.mem_read(p - 8, 8))
        allocs[before]['ptr'] = p
        allocs[before]['hdr'] = hdr.hex()
        return p

    def fil_of(wrapper):
        p = vp.r32(wrapper + 0x68)
        return p if ram_ok(p) else 0

    def fptr(fil):
        if not fil:
            return None
        return vp.r32(fil + 0x10), vp.r32(fil + 0x14), vp.r32(fil + 0x38), vp.r32(fil + 0x3C)

    def arm(buf, n):
        watch['on'] = False
        vp.mu.mem_write(buf, b'\x5a' * n)
        vp.mu.mem_write(buf - 16, b'\xa5' * 16)
        vp.mu.mem_write(buf + n, b'\xa5' * 16)
        late.clear()
        cpu_hits.clear()

    def guards(buf, n):
        pre = bytes(vp.mu.mem_read(buf - 16, 16))
        post = bytes(vp.mu.mem_read(buf + n, 16))
        return pre == b'\xa5' * 16 and post == b'\xa5' * 16

    def do_read(wrapper, buf, cap, n, label):
        arm(buf, cap)
        d0 = len(disks)
        a0 = len(allocs)
        f0 = len(frees)
        ms0, ic0 = vp.ms, vp.icount
        ret, live_ms, live_ic = call_live(READ, wrapper, buf, n)
        if ret is None:
            note(label, requested=n, returned=None, stopped=vp.stopped, pc=hex(vp.pc()),
                 live_ms=live_ms)
            return -1, b''
        signed = ret - (1 << 32) if ret >= 0x80000000 else ret
        raw = bytes(vp.mu.mem_read(buf, n if signed > 0 else 0))
        # Instrumentation control: a host write after return must be visible.
        watch['lo'], watch['hi'] = buf, buf + cap
        watch['on'] = True
        host_write(buf, b'\x11\x22\x33\x44')
        saw = len(late)
        host_write(buf, raw[:4] if len(raw) >= 4 else b'\x5a' * 4)
        # Native time with the watch still armed.
        s.run_ms(30)
        watch['on'] = False
        note(label, requested=n, returned=signed, stopped=vp.stopped,
             fil=hex(fil_of(wrapper)), fptr=fptr(fil_of(wrapper)),
             ipsr=ctx.get('ipsr'), cpsr=hex(ctx.get('cpsr', 0)),
             ms_before=ms0, icount_before=ic0, read_live_ms=live_ms, read_live_insns=live_ic,
             ms_after_gap=vp.ms, gap_insns=vp.icount - ic0,
             sha256=hashlib.sha256(raw).hexdigest() if raw else None,
             guards_ok=guards(buf, cap),
             disk_reads=disks[d0:],
             alloc_during=len(allocs) - a0, free_during=len(frees) - f0,
             late_writes=list(late), cpu_writes_after=list(cpu_hits),
             control_saw_host_write=saw == 1)
        return signed, raw

    path = alloc(64)
    wrapper = alloc(0x80)
    dest = alloc(16 + 1200 + 16)
    buf = dest + 16
    vp.mu.mem_write(path, b'/Samples/probe.wav\x00')
    vp.mu.hook_add(UC_HOOK_MEM_WRITE, on_cpu, begin=buf, end=buf + 1200)

    def open_path(pbytes):
        vp.mu.mem_write(path, pbytes)
        vp.mu.mem_write(wrapper, b'\x00' * 0x80)
        a0, f0, d0 = len(allocs), len(frees), len(disks)
        ms0 = vp.ms
        ret, live_ms, live_ic = call_live(OPEN, wrapper, path, FA_READ)
        ret = None if ret is None else ret
        fil = fil_of(wrapper)
        hdr = bytes(vp.mu.mem_read(fil - 8, 8)).hex() if fil else None
        note('open', path=pbytes.split(b'\x00')[0].decode(), ret=ret, fil=hex(fil),
             wrapper=hex(wrapper), hdr_before_fil=hdr, fptr=fptr(fil),
             ipsr=ctx.get('ipsr'), ms_before=ms0, live_ms=live_ms, live_insns=live_ic,
             new_allocs=allocs[a0:], new_frees=frees[f0:], disks=len(disks) - d0,
             stopped=vp.stopped, pc=hex(vp.pc()))
        return ret, fil

    def close():
        a0, f0 = len(allocs), len(frees)
        fil = fil_of(wrapper)
        ret, _, _ = call_live(CLOSE, wrapper)
        ret = 0 if ret is None else ret
        note('close', ret=ret, fil_before=hex(fil), fil_after=hex(fil_of(wrapper)),
             frees=frees[f0:], allocs=allocs[a0:], stopped=vp.stopped)
        return ret

    # Settle one native tick so the snapshot is executing, then open once.
    s.run_ms(20)
    note('tick', native_ms=20)
    ret, fil = open_path(b'/Samples/probe.wav\x00')
    if ret != 1 or not fil:
        dump(rows, allocs, frees, file_sha, blob)
        raise SystemExit(f'open failed ret={ret} fil={fil:#x} stopped={vp.stopped}')

    got = b''
    plan = [
        ('FR2_header12', 12),
        ('FR4_after_tick_32', 32),
        ('FR3_512', 512),
        ('FR5_512', 512),
        ('FR5_1024', 1024),
        ('FR7_512_crossing', 512),
        ('FR3_512b', 512),
        ('FR3_512c', 512),
        ('FR3_512d', 480),
        ('FR8_past_end', 512),
        ('FR9_eof', 64),
    ]
    # 12+32=44 header, then 512*4 + 1024 + 480 = 4096 payload, then EOF.
    for label, n in plan:
        # A second file, opened and closed on the same main thread, between reads.
        if label == 'FR5_1024':
            w2 = alloc(0x80)
            p2 = alloc(64)
            vp.mu.mem_write(p2, b'/Samples/aa_short.wav\x00')
            vp.mu.mem_write(w2, b'\x00' * 0x80)
            r2, _, _ = call_live(OPEN, w2, p2, FA_READ)
            b2 = alloc(16 + 32 + 16) + 16
            n2, _, _ = call_live(READ, w2, b2, 16)
            c2, _, _ = call_live(CLOSE, w2)
            note('other_file', open=r2, read=n2, close=c2,
                 sample=bytes(vp.mu.mem_read(b2, 16)).hex(),
                 probe_fil_still=hex(fil_of(wrapper)))
        signed, raw = do_read(wrapper, buf, 1200, n, label)
        if signed < 0:
            note('read_error_stop', label=label)
            break
        got += raw[:signed]
        s.run_ms(5)

    match = got == blob
    note('concat', nbytes=len(got), file_nbytes=len(blob), match=match,
         sha256=hashlib.sha256(got).hexdigest())
    c_partial_not = close()

    # Complete acquisition on a fresh open, 1000-byte reads, short final.
    ret, fil = open_path(b'/Samples/probe.wav\x00')
    got2 = b''
    while True:
        signed, raw = do_read(wrapper, buf, 1200, 1000, 'FR12_1000')
        if signed < 0:
            break
        if signed == 0:
            note('FR12_eof', returned=0)
            break
        got2 += raw[:signed]
        if len(got2) > len(blob) + 10:
            break
    note('FR12_concat', match=got2 == blob, nbytes=len(got2))
    close()

    # Missing file.
    ret, fil = open_path(b'/Samples/no-such.wav\x00')
    note('FR10_missing', ret=ret, fil_after=hex(fil_of(wrapper)))

    # Repeated cycles.
    cyc = []
    for i in range(3):
        a0, f0 = len(allocs), len(frees)
        r, _ = open_path(b'/Samples/probe.wav\x00')
        signed, raw = do_read(wrapper, buf, 1200, 512, f'FR13_{i}')
        c = close()
        cyc.append(dict(open=r, n=signed, close=c, head=raw[:4].hex() if signed > 0 else None,
                        alloc_delta=len(allocs) - a0, free_delta=len(frees) - f0))
    note('FR13', cycles=cyc)

    # Read-error injection. A hook registered after the emulator disk hook sets the
    # return only when armed. If the emulator hook wins, this stays unverified.
    ret, fil = open_path(b'/Samples/cc_new.wav\x00')
    inject['left'] = 1
    signed, raw = do_read(wrapper, buf, 1200, 800, 'FR14_injected')
    c = close()
    note('FR14', open=ret, returned=signed, inject_ran=inject['ran'], close=c,
         fil_after=hex(fil_of(wrapper)))

    # Cleared wrapper close: f_close(NULL) returns 9 without a dereference.
    c2, _, _ = call_live(CLOSE, wrapper)
    c2 = None if c2 is None else c2
    note('close_cleared_wrapper', ret=c2, frees_extra=len(frees))

    dump(rows, allocs, frees, file_sha, blob)
    print('file', file_sha, 'concat', match, 'stopped', vp.stopped)


def dump(rows, allocs, frees, file_sha, blob):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, 'read_trace.json')
    with open(path, 'w') as f:
        json.dump(dict(file_sha256=file_sha, file_len=len(blob), rows=rows,
                       allocs=allocs, frees=frees), f, indent=2)
    print('wrote', path, 'rows', len(rows))


if __name__ == '__main__':
    main()
