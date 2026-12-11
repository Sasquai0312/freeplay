#!/usr/bin/env python3
"""A2G Genesis Audio session tests (A2F suite, A2G session source), Thumb-2 hard-float code in Unicorn.

Derived from research/audio_lab_a2f/tests/ga_session_unicorn.py; the only changes are the driver
(fw_malloc_r and fw_impure_ptr instead of fw_operator_new), the allocator-entry wording and one added
check on the reent pointer. The session (genesis_audio.c from the A2G candidate worktree) and the S1 engine are compiled with the
production flags and linked by cfw/tools/link.py with tests/ga_session_driver.c. The reference is
the S1 engine run directly over the same window (tests/s1_arm_driver.c image), with the step
quantisation recomputed in IEEE single precision (numpy.float32).

Checks: per-step results equal the reference for every fixture / tempo / length / sensitivity and
for every slice size; cancel; invalidation (pool entry replaced mid-run); read failures and input
bounds; source PCM untouched; allocation pre-check on synthetic free lists; one allocation then
reuse; instruction counts and stack per slice for several chunk sizes (emulator counts only).

usage: ga_session_unicorn.py --a2f TREE --g6d TREE --fixtures DIR [--out DIR]"""
import argparse
import hashlib
import json
import os
import struct
import subprocess
import sys

import numpy as np
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
from unicorn import arm_const as A

HERE = os.path.dirname(os.path.abspath(__file__))
A2G = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(A2G, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'research', 'audio_lab_a2f', 'tests'))
sys.path.insert(0, os.path.join(ROOT, 'research', 'audio_lab_a2d', 'tools'))
sys.path.insert(0, HERE)
from dry_link_measure import CFLAGS  # noqa: E402
import s1_arm_unicorn as s1  # noqa: E402

BASE = 0x60800000
RET = 0x10000
ENV, FLV, BLOCK = 0x20F00000, 0x20F01000, 0x20A00000
IMPURE, REENT = 0x20F02000, 0x20F03000  # stand-ins for newlib's _impure_ptr and its reent block
HEAP_LO, HEAP_HI = 0x20800000, 0x20900000
PCM0 = 0x21000000
STACK_TOP = 0x2000F000
OFF_POS, OFF_LIMIT, OFF_SF, OFF_PHASE, OFF_STEPS, OFF_VEL = 20, 24, 28, 33, 34, 36
PHASES = ['IDLE', 'RUN', 'DONE', 'ERR_READ', 'ERR_CHANGED', 'ERR_ENGINE', 'CANCELLED']


def f32(x):
    return struct.unpack('<I', struct.pack('<f', x))[0]


def build(a2f, g6d, out, chunk=None):
    sys.path.insert(0, os.path.join(g6d, 'cfw', 'tools'))
    from link import Linker
    tdir = os.path.join(a2f, 'cfw', 'targets', 'playplus-1.3.0')
    img = json.load(open(os.path.join(tdir, 'target.json')))['images'][0]
    inc = [f'-I{os.path.join(a2f, "cfw", "src")}', f'-I{tdir}', f'-I{os.path.join(a2f, "genesis", "include")}',
           f'-I{os.path.join(a2f, "cfw", "src", "sys")}']
    defs = ['-DCFW_MOD'] + ([f'-DGA_CHUNK={chunk}u'] if chunk else [])
    tag = f'c{chunk or 256}'
    objs = []
    for s in (os.path.join(HERE, 'ga_session_driver.c'), os.path.join(a2f, 'cfw', 'src', 'genesis_audio.c'),
              os.path.join(a2f, 'genesis', 'engine', 'al_rhythm.c'), os.path.join(a2f, 'cfw', 'src', 'genesis_aeabi.c')):
        o = os.path.join(out, f'{tag}_' + os.path.splitext(os.path.basename(s))[0] + '.o')
        subprocess.run(['clang'] + img['cpu'] + CFLAGS + defs + inc + ['-c', s, '-o', o], check=True)
        objs.append(o)
    syms = {'drv_env_obj': ENV, 'fw_malloc_free_list': FLV, 'fw_heap_lo': HEAP_LO, 'fw_heap_hi': HEAP_HI,
            'fw_impure_ptr': IMPURE}
    keep = {'drv_sizeof', 'drv_get', 'drv_fits', 'drv_begin', 'drv_step', 'drv_cancel'}
    lk = Linker(BASE, syms, BASE + 0x10000, {}, None, gc=True, gc_keep=keep)
    for o in objs:
        lk.add(o)
    code = lk.link()
    und = sorted({u for u in subprocess.run(['llvm-nm', '-u', objs[1], objs[2]], capture_output=True,
                                            text=True).stdout.split() if u != 'U' and not u.endswith(':')})
    return code, lk.symbols, und


class M:
    def __init__(self, code, syms):
        self.mu = mu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
        mu.ctl_set_cpu_model(A.UC_CPU_ARM_MAX)
        mu.mem_map(0, 0x100000)
        mu.mem_map(0x20000000, 0x02000000)
        mu.mem_map(BASE, 0x20000)
        mu.mem_write(BASE, code)
        mu.mem_write(RET, b'\x00\xbf' * 8)
        mu.reg_write(A.UC_ARM_REG_C1_C0_2, 0xF << 20)
        mu.reg_write(A.UC_ARM_REG_FPEXC, 0x40000000)
        self.s = syms
        self.count = False
        self.insns = 0
        self.min_sp = STACK_TOP

    def call(self, name, *args, floats=()):
        mu = self.mu
        for r, v in zip((A.UC_ARM_REG_R0, A.UC_ARM_REG_R1, A.UC_ARM_REG_R2, A.UC_ARM_REG_R3), args):
            mu.reg_write(r, v & 0xFFFFFFFF)
        for r, v in zip((A.UC_ARM_REG_S0, A.UC_ARM_REG_S1), floats):
            mu.reg_write(r, f32(v))
        mu.reg_write(A.UC_ARM_REG_SP, STACK_TOP)
        mu.reg_write(A.UC_ARM_REG_LR, RET | 1)
        h = None
        if self.count:
            self.insns = 0

            def hook(uc, addr, size, _):
                self.insns += 1
                sp = uc.reg_read(A.UC_ARM_REG_SP)
                if sp < self.min_sp:
                    self.min_sp = sp
            h = mu.hook_add(UC_HOOK_CODE, hook, None, BASE, BASE + 0x10000)
        mu.emu_start(self.s[name] | 1, RET, count=0)
        if h is not None:
            mu.hook_del(h)
        return mu.reg_read(A.UC_ARM_REG_R0) & 0xFFFFFFFF

    def r32(self, a):
        return struct.unpack('<I', bytes(self.mu.mem_read(a, 4)))[0]

    def w32(self, a, v):
        self.mu.mem_write(a, struct.pack('<I', v & 0xFFFFFFFF))


def set_entry(m, idx, chans, frames, rate, ok=True):
    e = ENV + idx * 24
    m.mu.mem_write(e, struct.pack('<IIIIfI', chans[0], chans[1] if len(chans) > 1 else chans[0], len(chans),
                                  frames, rate, 0))
    m.w32(ENV + 192 + 4 * idx, 1 if ok else 0)


def load_pcm(m, fixtures, names, man):
    """planar channels into emulator RAM; returns {name: (chans, frames, interleaved bytes)}"""
    out, at = {}, PCM0
    for n in names:
        ch, fr = man[n]
        raw = open(os.path.join(fixtures, n + '.raw'), 'rb').read()
        x = np.frombuffer(raw, '<i2').reshape(-1, ch)
        ptrs = []
        for c in range(ch):
            m.mu.mem_write(at, x[:, c].tobytes())
            ptrs.append(at)
            at += (2 * fr + 15) & ~15
        out[n] = (ptrs, fr, raw)
    return out


def reference(ref_m, raw, ch, frames, rate, steps, bpm, sens):
    sf = np.float32(rate) * np.float32(15.0) / np.float32(bpm)
    lim = sf * np.float32(steps)
    limit = int(lim) if lim < np.float32(frames) else frames
    r, _ = ref_m.run(raw[:limit * ch * 2], limit, ch, int(rate), ch, 0, 256, 512, -1, sens)
    init_st, st, total, _, ev, _ = r
    vel = [0] * 64
    for k in range(total):
        onset, _, v, _, _ = struct.unpack_from('<IBBHf', ev, 12 * k)
        q = int(np.float32(onset) / sf + np.float32(0.5))
        if q < steps and not vel[q]:
            vel[q] = v or 1
    return vel, limit, (init_st, st)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--a2f', default='/tmp/a2f-genesis')
    ap.add_argument('--g6d', default='/tmp/freeplay-g6d')
    ap.add_argument('--fixtures', default='/tmp/a2f-repro/fixtures')
    ap.add_argument('--out', default='/tmp/a2f-ga-session')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    results = []

    def check(name, ok, detail=''):
        results.append(dict(name=name, ok=bool(ok), detail=detail))
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f': {detail}' if detail else ''), flush=True)

    man = {}
    for line in open(os.path.join(a.fixtures, 'manifest.txt')):
        if not line.startswith('#'):
            n, ch, fr, _, _ = line.split()
            man[n] = (int(ch), int(fr))
    code, syms, und = build(a.a2f, a.g6d, a.out)
    m = M(code, syms)
    size = m.call('drv_sizeof')
    print(f'session image {len(code)} B; sizeof(struct genesis_audio) = {size}; '
          f'session+engine undefined: {und}')
    check('session and engine objects need no 64-bit compiler helper',
          not any(u.startswith('__aeabi_ul') or u.startswith('__aeabi_l') for u in und), str(und))
    rcode, rsyms, _ = s1.build(a.g6d, a.out, 's1')
    ref_m = s1.Machine(rcode, rsyms)

    # ---- allocation pre-check on synthetic free lists ------------------------------------------
    req = ((size + 3) & ~3) + 8

    def free_list(chunks, fl=FLV):
        prev = fl
        for i, (addr, sz) in enumerate(chunks):
            m.w32(prev if prev == fl else prev + 4, addr)
            m.w32(addr, sz)
            m.w32(addr + 4, 0)
            prev = addr
        if not chunks:
            m.w32(fl, 0)
    cases = [
        ('empty list', [], 0), ('one chunk exactly the request', [(HEAP_LO + 0x100, req)], 1),
        ('one chunk 4 B short', [(HEAP_LO + 0x100, req - 4)], 0),
        ('first too small, second fits', [(HEAP_LO + 0x100, 16), (HEAP_LO + 0x2000, req + 64)], 1),
        ('chunk outside the arena', [(HEAP_HI + 0x100, req * 4)], 0),
        ('misaligned chunk pointer', [(HEAP_LO + 0x102, req * 4)], 0),
    ]
    for name, chunks, want in cases:
        free_list(chunks)
        got = m.call('drv_fits', size)
        check(f'pre-check: {name} -> {want}', got == want, f'got {got}')
    m.w32(FLV, HEAP_LO + 0x100)
    m.w32(HEAP_LO + 0x100, 16)
    m.w32(HEAP_LO + 0x104, HEAP_LO + 0x100)  # cycle
    got = m.call('drv_fits', size)
    check('pre-check: cyclic list terminates (1024-node bound) and refuses', got == 0, f'got {got}')

    m.w32(ENV + 232, BLOCK)
    m.w32(ENV + 236, 0)
    m.w32(IMPURE, REENT)
    free_list([(HEAP_LO + 0x100, req - 4)])
    p0 = m.call('drv_get')
    check('get: no fitting chunk -> NULL and fw_malloc_r never called', p0 == 0 and m.r32(ENV + 224) == 0,
          f'ptr {p0:#x} calls {m.r32(ENV + 224)}')
    free_list([(HEAP_LO + 0x100, req)])
    p1 = m.call('drv_get')
    p2 = m.call('drv_get')
    check('get: fitting chunk -> exactly one fw_malloc_r(_impure_ptr, sizeof) and the object is reused',
          p1 == BLOCK and p2 == BLOCK and m.r32(ENV + 224) == 1 and m.r32(ENV + 228) == size
          and m.r32(ENV + 240) == REENT,
          f'ptrs {p1:#x} {p2:#x} calls {m.r32(ENV + 224)} size {m.r32(ENV + 228)} reent {m.r32(ENV + 240):#x}')
    ga = BLOCK

    # ---- analyses vs the direct engine reference -----------------------------------------------
    names = sorted(man)
    pcm = load_pcm(m, a.fixtures, names, man)
    pcm_hash = hashlib.sha256(bytes(m.mu.mem_read(PCM0, 0x01000000))).hexdigest()
    for i, n in enumerate(names):
        ptrs, fr, _ = pcm[n]
        set_entry(m, i, ptrs, fr, 44100.0)
    grid = []
    for i, n in enumerate(names):
        for bpm, steps, sens in ((120.0, 16, 0.70), (97.5, 64, 0.55), (240.0, 32, 0.35), (60.0, 8, 0.9)):
            grid.append((i, n, bpm, steps, sens))
    same, total_onsets, phases = 0, 0, {}
    for i, n, bpm, steps, sens in grid:
        ch, fr = man[n]
        ref, limit, rst = reference(ref_m, pcm[n][2], ch, fr, 44100.0, steps, bpm, sens)
        per = {}
        for slice_chunks in (1, 4, 1000000):
            st = m.call('drv_begin', ga, i, steps, floats=(bpm, sens))
            guard = 0
            while st == 1 and guard < 100000:
                st = m.call('drv_step', ga, slice_chunks)
                guard += 1
            vel = list(bytes(m.mu.mem_read(ga + OFF_VEL, 64)))
            per[slice_chunks] = (PHASES[st], vel, m.r32(ga + OFF_LIMIT), m.r32(ga + OFF_POS))
        phases[per[4][0]] = phases.get(per[4][0], 0) + 1
        ok = all(v[0] == 'DONE' and v[1] == ref and v[2] == limit and v[3] == limit for v in per.values())
        same += ok
        total_onsets += sum(1 for x in ref if x)
        if not ok:
            print('  MISMATCH', n, bpm, steps, sens, per[4][0], per[4][2], limit, per[4][1][:16], ref[:16], rst)
    check(f'session per-step onsets equal the direct S1 engine reference for {len(grid)} analyses x 3 slice sizes',
          same == len(grid), f'{same}/{len(grid)} identical; {total_onsets} occupied steps; phases {phases}')
    check('source PCM byte-identical after all analyses (read-only)',
          hashlib.sha256(bytes(m.mu.mem_read(PCM0, 0x01000000))).hexdigest() == pcm_hash)

    # ---- cancel / invalidation / read failure / bounds ------------------------------------------
    ci = names.index('a2e_rhy_st') if 'a2e_rhy_st' in names else 0
    st = m.call('drv_begin', ga, ci, 64, floats=(97.5, 0.55))
    m.call('drv_step', ga, 3)
    m.call('drv_cancel', ga)
    pos = m.r32(ga + OFF_POS)
    st2 = m.call('drv_step', ga, 10)
    check('cancel: phase CANCELLED, no further PCM consumed by later slices',
          PHASES[st2] == 'CANCELLED' and m.r32(ga + OFF_POS) == pos, f'pos {pos} -> {m.r32(ga + OFF_POS)}')
    st = m.call('drv_begin', ga, ci, 64, floats=(97.5, 0.55))
    check('restart after cancel reuses the same object and runs', PHASES[st] == 'RUN' and m.r32(ENV + 224) == 1)
    m.call('drv_step', ga, 2)
    ptrs, fr, _ = pcm[names[ci]]
    other = pcm[names[(ci + 1) % len(names)]][0]
    set_entry(m, ci, other, fr, 44100.0)  # pool entry now names other buffers (sample replaced)
    st = m.call('drv_step', ga, 2)
    check('invalidation: pool entry replaced mid-run -> ERR_CHANGED', PHASES[st] == 'ERR_CHANGED', PHASES[st])
    set_entry(m, ci, ptrs, fr - 1, 44100.0)
    st = m.call('drv_begin', ga, ci, 64, floats=(97.5, 0.55))
    set_entry(m, ci, ptrs, fr, 44100.0)
    st = m.call('drv_step', ga, 1)
    check('invalidation: frame count changed mid-run -> ERR_CHANGED', PHASES[st] == 'ERR_CHANGED', PHASES[st])
    set_entry(m, ci, ptrs, fr, 44100.0, ok=False)
    st = m.call('drv_begin', ga, ci, 16, floats=(120.0, 0.7))
    check('read failure: empty pool slot -> ERR_READ at begin', PHASES[st] == 'ERR_READ', PHASES[st])
    m.call('drv_begin', ga, 0, 16, floats=(120.0, 0.7))
    m.call('drv_step', ga, 1)
    set_entry(m, 0, pcm[names[0]][0], pcm[names[0]][1], 44100.0, ok=False)
    st = m.call('drv_step', ga, 1)
    check('read failure: sample removed mid-run -> ERR_CHANGED', PHASES[st] == 'ERR_CHANGED', PHASES[st])
    set_entry(m, 0, pcm[names[0]][0], pcm[names[0]][1], 44100.0)
    set_entry(m, ci, ptrs, fr, 44100.0)
    bounds = [('rate 7999', dict(rate=7999.0)), ('rate 192001', dict(rate=192001.0)), ('bpm 19.9', dict(bpm=19.9)),
              ('bpm 400.5', dict(bpm=400.5)), ('steps 0', dict(steps=0)), ('steps 65', dict(steps=65)),
              ('bpm NaN', dict(bpm=float('nan')))]
    for label, kw in bounds:
        set_entry(m, 7, ptrs, fr, kw.get('rate', 44100.0))
        st = m.call('drv_begin', ga, 7, kw.get('steps', 16), floats=(kw.get('bpm', 120.0), 0.7))
        check(f'input bound: {label} -> ERR_READ (refused before any engine work)', PHASES[st] == 'ERR_READ',
              PHASES[st])
    for label, rate in (('rate 8000', 8000.0), ('rate 192000', 192000.0)):
        set_entry(m, 7, ptrs, fr, rate)
        st = m.call('drv_begin', ga, 7, 64, floats=(20.0, 0.7))
        check(f'input bound: {label}, bpm 20, 64 steps accepted', PHASES[st] == 'RUN', PHASES[st])
    sf = np.float32(192000.0) * np.float32(15.0) / np.float32(20.0)
    check('largest window (192 kHz, 20 BPM, 64 steps) is clamped to the sample length',
          m.r32(ga + OFF_LIMIT) == min(fr, int(sf * np.float32(64))), f'limit {m.r32(ga + OFF_LIMIT)} frames {fr}')
    check('fw_malloc_r called once over the whole run', m.r32(ENV + 224) == 1, m.r32(ENV + 224))

    # ---- instruction counts per slice and chunk-size sweep (emulator counts, not device time) --
    prof = {}
    sn = 'a2e_rhy_st' if 'a2e_rhy_st' in names else names[0]
    for chunk in (64, 128, 256, 512, 1024):
        c2, s2, _ = build(a.a2f, a.g6d, a.out, chunk)
        mm = M(c2, s2)
        sz = mm.call('drv_sizeof')
        mm.w32(ENV + 232, BLOCK)
        mm.mu.mem_write(ENV, bytes(m.mu.mem_read(ENV, 240)))
        mm.mu.mem_write(PCM0, bytes(m.mu.mem_read(PCM0, 0x00400000)))
        idx = names.index(sn)
        mm.call('drv_begin', BLOCK, idx, 16, floats=(120.0, 0.7))
        mm.count = True
        frames_per_slice = 1024
        k = max(1, frames_per_slice // chunk)
        mm.call('drv_step', BLOCK, k)
        prof[chunk] = dict(struct_bytes=sz, heap_chunk=((sz + 3) & ~3) + 8, chunks_per_slice=k,
                           insns_per_1024_frames=mm.insns, stack_bytes=STACK_TOP - mm.min_sp)
    print('slice profile (1024 stereo frames per slice):')
    for c, v in prof.items():
        print(f'  chunk {c:5d}: {v}')
    json.dump(dict(results=results, profile=prof, sizeof=size, undefined=und),
              open(os.path.join(a.out, 'ga_session_results.json'), 'w'), indent=1)
    npass = sum(r['ok'] for r in results)
    print(f'{npass}/{len(results)} passed')
    return 0 if npass == len(results) else 1


if __name__ == '__main__':
    sys.exit(main())
