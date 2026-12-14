#!/usr/bin/env python3
"""Controlled emulator invocation of the A2J-H1 loader.

The emulator replaces disk_read. These rows are not stock USDHC execution
and they are not physical hardware.
"""
import hashlib
import json
import os
import shutil
import struct
import sys

from unicorn.arm_const import (
    UC_ARM_REG_IPSR, UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1,
    UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP,
)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'cfw', 'vdev'), os.path.join(ROOT, 'cfw', 'tests')]

SRC_IMG = '/tmp/a2js0c-vplay/sd.img'
SRC_SNAP = '/tmp/a2js0c-vplay/stock.boot.snap'
WORK = '/tmp/a2jh1-vplay'
OUT = os.path.join(os.path.dirname(__file__), '..', 'evidence')
GAR = '/AudioLab/source.gar'
NEW, FREE = 0x600AAB64, 0x601546D8
DISK = 0x600BBCD0
FCLOSE = 0x600BEF04
GA_DONE = 2
GA_ERR_CHANGED = 4
PATH = '/tmp/a2jh1-clean.gar'


def ram_ok(a):
    return (0x20000000 <= a < 0x20080000) or (0x20200000 <= a < 0x20300000) or (0x80000000 <= a < 0x82000000)


def symbols(map_path):
    want = {
        'genesis_audio_get', 'genesis_audio_load', 'genesis_audio_event_word',
        'genesis_audio_retire', 'genesis_heap_fits', 'genesis_audio_begin',
    }
    found = {}
    for line in open(map_path):
        parts = line.split()
        if len(parts) == 2 and parts[1] in want and parts[0].startswith('0x'):
            found[parts[1]] = int(parts[0], 16) & ~1
    missing = want - set(found)
    if missing:
        raise SystemExit('missing symbols ' + ','.join(sorted(missing)))
    return found


def fnv(data):
    h = 2166136261
    for b in data:
        h ^= b
        h = (h * 16777619) & 0xFFFFFFFF
    return h


def seal(rec):
    rec = bytearray(rec)
    struct.pack_into('<I', rec, 76, fnv(rec[:76]))
    return bytes(rec)


def main():
    if len(sys.argv) != 3:
        print('usage: a2jh1_emu.py OUTDIR LINKMAP', file=sys.stderr)
        return 2
    outdir, linkmap = sys.argv[1], sys.argv[2]
    ppf = os.path.join(outdir, 'PlayPlus_FreePlay_01.ppf')
    sym = symbols(linkmap)
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    img = os.path.join(WORK, 'sd.img')
    if os.path.exists(img):
        os.remove(img)
    shutil.copy(SRC_IMG, img)
    os.environ['VPLAY_DIR'] = WORK
    from pyfat import Fat32
    base = open(PATH, 'rb').read()
    if len(base) != 80:
        raise SystemExit('fixture length')
    card = Fat32(img)
    card.write_file(GAR, base)
    card.close()

    from session import Session
    s = Session(SRC_SNAP, ppf=ppf)
    vp = s.vp
    rows = []
    allocs = []
    frees = []
    inject = {'left': 0}
    close_arm = {'on': False, 'n': 0, 'fired': 0}

    def on_new(v):
        allocs.append(dict(ms=v.ms, size=v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF))

    def on_free(v):
        frees.append(dict(ms=v.ms, size=v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF,
                          ptr=v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF))

    def disk_hit(v):
        mu = v.mu
        pdrv = mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF
        buff = mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF
        sector = mu.reg_read(UC_ARM_REG_R2) & 0xFFFFFFFF
        count = mu.reg_read(UC_ARM_REG_R3) & 0xFFFFFFFF
        ret = 4
        if inject['left'] > 0:
            inject['left'] -= 1
        elif pdrv == 2:
            mu.mem_write(buff, v.card.read(sector, count))
            ret = 0
        mu.reg_write(UC_ARM_REG_R0, ret)
        mu.reg_write(UC_ARM_REG_PC, mu.reg_read(UC_ARM_REG_LR))

    def fclose_hit(v):
        if not close_arm['on']:
            return
        close_arm['n'] += 1
        if close_arm['n'] == 2:
            close_arm['fired'] += 1
            v.mu.reg_write(UC_ARM_REG_R0, 9)
            v.mu.reg_write(UC_ARM_REG_PC, v.mu.reg_read(UC_ARM_REG_LR))

    vp.hook_addr(NEW, on_new)
    vp.hook_addr(FREE, on_free)
    vp.addr_hooks[DISK] = disk_hit
    vp.hook_addr(FCLOSE, fclose_hit)

    def call_live(addr, *args, budget_ms=800):
        box = {}
        sp = vp.mu.reg_read(UC_ARM_REG_SP) & 0xFFFFFFFF
        vp.async_call(addr, *args, done=lambda r: box.__setitem__('ret', r & 0xFFFFFFFF))
        ms0, ic0 = vp.ms, vp.icount

        def chunk(v):
            if 'ret' in box or v.ms >= ms0 + budget_ms:
                v.stopped = '_ok'

        vp.run(10 ** 11, on_chunk=chunk)
        stopped = vp.stopped
        if stopped == '_ok':
            vp.stopped = None
        return box.get('ret'), vp.ms - ms0, vp.icount - ic0, sp, stopped

    def put(data):
        c = Fat32(img)
        got = c._lookup(GAR)
        if got is None:
            c.write_file(GAR, data)
            c.close()
            return
        parent, clus, _size = got
        chain = c._chain(clus)
        need = max(1, (len(data) + c.csize - 1) // c.csize)
        if need > len(chain):
            c.close()
            raise RuntimeError('record does not fit the existing cluster')
        for i, cl in enumerate(chain):
            if i < need:
                blk = data[i * c.csize:(i + 1) * c.csize]
                c._write(c._clus_lba(cl), blk + bytes(c.csize - len(blk)))
            else:
                c._write(c._clus_lba(cl), bytes(c.csize))
        raw = bytearray(c._read_chain(parent))
        for off in range(0, len(raw), 32):
            e = raw[off:off + 32]
            if not e or e[0] in (0, 0xE5) or e[11] == 0x0F:
                continue
            cl = (struct.unpack_from('<H', e, 20)[0] << 16) | struct.unpack_from('<H', e, 26)[0]
            if cl == clus:
                struct.pack_into('<I', raw, off + 28, len(data))
                break
        pchain = c._chain(parent)
        for i, cl in enumerate(pchain):
            c._write(c._clus_lba(cl), bytes(raw[i * c.csize:(i + 1) * c.csize]))
        c.close()

    def wipe():
        c = Fat32(img)
        got = c._lookup(GAR)
        if isinstance(got, tuple):
            parent, clus, _size = got
            raw = bytearray(c._read_chain(parent))
            for off in range(0, len(raw), 32):
                e = raw[off:off + 32]
                if not e or e[0] in (0, 0xE5) or e[11] == 0x0F:
                    continue
                cl = (struct.unpack_from('<H', e, 20)[0] << 16) | struct.unpack_from('<H', e, 26)[0]
                if cl == clus:
                    raw[off] = 0xE5
            pchain = c._chain(parent)
            for i, cl in enumerate(pchain):
                c._write(c._clus_lba(cl), bytes(raw[i * c.csize:(i + 1) * c.csize]))
        c.close()

    def session_view(obj):
        raw = bytes(vp.mu.mem_read(obj, 84))
        phase = raw[15]
        steps = raw[16]
        pad = raw[17]
        bpm = struct.unpack_from('<H', raw, 12)[0]
        vel = list(raw[18:82])
        return dict(phase=phase, steps=steps, pad=pad, bpm=bpm, vel=vel, raw=raw.hex())

    slot = vp.call_fn(NEW, 4) & 0xFFFFFFFF
    if not ram_ok(slot):
        raise SystemExit(f'slot alloc {slot:#x} stopped {vp.stopped}')
    vp.mu.mem_write(slot, b'\x00\x00\x00\x00')
    got = vp.call_fn(sym['genesis_audio_get'], slot) & 0xFFFFFFFF
    obj = vp.r32(slot)
    rows.append(dict(id='setup', ret=got, obj=obj, stopped=vp.stopped,
                     heap_huge=vp.call_fn(sym['genesis_heap_fits'], 0x10000000) & 0xFFFFFFFF))
    if not ram_ok(obj):
        raise SystemExit(f'no session {obj:#x}')

    def load(steps, bpm, sens, tag):
        before_a, before_f = len(allocs), len(frees)
        before_fire = close_arm['fired']
        ret, dt, ins, sp, stopped = call_live(sym['genesis_audio_load'], obj, steps, bpm, sens)
        view = session_view(obj)
        new_sizes = [a['size'] for a in allocs[before_a:]]
        free_sizes = [a['size'] for a in frees[before_f:]]
        row = dict(id=tag, ret=ret, ms=dt, ins=ins, sp=sp, stopped=stopped,
                   phase=view['phase'], steps=view['steps'], pad=view['pad'], bpm=view['bpm'],
                   vel=[(i, v) for i, v in enumerate(view['vel']) if v],
                   allocs=new_sizes, frees=free_sizes, fclose_n=close_arm['n'],
                   fclose_fired=close_arm['fired'] - before_fire)
        rows.append(row)
        close_arm['on'] = False
        close_arm['n'] = 0
        return row

    def event(index, root, vmin, vmax, gate):
        packed = root | (vmin << 8) | (vmax << 16)
        ret, dt, ins, sp, stopped = call_live(sym['genesis_audio_event_word'], obj, index, packed, gate, budget_ms=20)
        return dict(index=index, ret=ret, note=(ret or 0) & 0xFF, vel=((ret or 0) >> 8) & 0xFF,
                    step=((ret or 0) >> 16) & 0xFF, valid=bool((ret or 0) & 0x80000000),
                    ms=dt, stopped=stopped)

    load(64, 1200, 55, 'HJ1')
    load(64, 1200, 55, 'HJ15')
    bad = bytearray(base)
    bad[0] ^= 0xFF
    put(bytes(bad))
    load(64, 1200, 55, 'HJ16')
    wipe()
    load(64, 1200, 55, 'HJ2')
    put(base[:40])
    load(64, 1200, 55, 'HJ3')
    put(base + b'\x00')
    load(64, 1200, 55, 'HJ4')
    bad = bytearray(base)
    bad[0] ^= 0xFF
    put(bytes(bad))
    load(64, 1200, 55, 'HJ5')
    bad = bytearray(base)
    bad[4] = 2
    put(seal(bad))
    load(64, 1200, 55, 'HJ6')
    bad = bytearray(base)
    bad[6] = 0
    bad[7] = 0
    put(seal(bad))
    load(64, 1200, 55, 'HJ7')
    bad = bytearray(base)
    bad[12] = 200
    put(seal(bad))
    load(64, 1200, 55, 'HJ8')
    bad = bytearray(base)
    bad[76] ^= 0xFF
    put(bytes(bad))
    load(64, 1200, 55, 'HJ9')
    bad = bytearray(base)
    bad[6] = 0
    bad[7] = 0
    put(seal(bad))
    load(64, 1200, 55, 'HJ10')
    put(base)
    inject['left'] = 8
    load(64, 1200, 55, 'HJ11')
    inject['left'] = 0
    put(base)
    close_arm['on'] = True
    close_arm['n'] = 0
    load(64, 1200, 55, 'HJ12')
    put(base)
    load(16, 1200, 55, 'HJ19_steps')
    load(64, 900, 55, 'HJ19_tempo')
    load(64, 1200, 15, 'HJ19_sens')
    good = load(64, 1200, 55, 'HJ17_reload')
    events = [event(i, 60, 1, 127, 360) for i in range(8)]
    clamp = [event(i, 67, 100, 100, 240) for i in range(8)]
    ret, dt, ins, sp, stopped = call_live(sym['genesis_audio_retire'], obj, budget_ms=20)
    retired = session_view(obj)
    rows.append(dict(id='HJ20', ret=ret, phase=retired['phase'], vel=sum(retired['vel']),
                     ms=dt, stopped=stopped))
    rows.append(dict(id='HJ18_events', root60=events, root67=clamp))
    rows.append(dict(id='HJ17_grid', vel=good['vel']))
    rows.append(dict(id='symbols', **{k: hex(v) for k, v in sym.items()}))
    path = os.path.join(OUT, 'emu_rows.json')
    with open(path, 'w') as f:
        json.dump(rows, f, indent=2)
    print('wrote', path, 'rows', len(rows))
    for row in rows:
        if row.get('id', '').startswith('HJ'):
            print(row['id'], 'ret', row.get('ret'), 'phase', row.get('phase'), 'stopped', row.get('stopped'),
                  'allocs', row.get('allocs'), 'vel', row.get('vel'))


if __name__ == '__main__':
    raise SystemExit(main())
