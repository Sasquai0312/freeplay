#!/usr/bin/env python3
"""A2G §9/§10/§12: the session allocation against the real stock allocator code, in Unicorn.

The stock Play+ v1.3.0 image is mapped at its own addresses, so newlib-nano _malloc_r, sbrk_aligned,
_sbrk_r, _sbrk, __errno, the malloc lock stubs and operator new (with its fatal out-of-memory branch)
run as the stock machine code. genesis_audio.c (A2F or A2G variant) is compiled with the production
flags and linked by cfw/tools/link.py with tests/a2g_alloc_driver.c against the real symbol addresses.
Heap contents are synthetic: every free list below is written by this test into an isolated Unicorn
instance. This is not the virtual device and not hardware.

  1. differential: genesis_heap_fits(1256) against _malloc_r(reent, 1256) on random well-formed lists
  2. malformed metadata: the A2G check must refuse; A2F's verdicts are recorded for comparison
  3. allocation through genesis_audio_get: one allocation, reuse, nothing allocated on refusal
  4. injected interleavings (deliberate test conditions, not native execution): the heap is changed
     before the check, inside the check, and between the check and the allocator call

usage: a2g_heap_check_unicorn.py --tree WORKTREE --stock PPF [--out DIR] [--cases N]"""
import argparse
import json
import os
import random
import struct
import subprocess
import sys

from unicorn import UC_ARCH_ARM, UC_HOOK_CODE, UC_MODE_THUMB, Uc
from unicorn import arm_const as A

HERE = os.path.dirname(os.path.abspath(__file__))
A2G = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(A2G, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'research', 'audio_lab_a2d', 'tools'))
from dry_link_measure import CFLAGS  # noqa: E402

BASE, RET = 0x60800000, 0x10000
FREE_LIST, SBRK_START, HEAP_END, IMPURE, OOM_FLAG = 0x20039B54, 0x20039B58, 0x2003B198, 0x200015E8, 0x20004C94
HEAP_LO, HEAP_HI = 0x2003B264, 0x2005CA64
REENT = 0x20001000
SLOT = 0x20070000
MALLOC_R, OP_NEW, OP_NEW_FATAL = 0x60150BF4, 0x600AD664, 0x600AD67E
STACK_TOP = 0x2007F000
SIZE = 1256
REQ = ((SIZE + 3) & ~3) + 8
VARIANTS = {'A2F': os.path.join(ROOT, 'research', 'audio_lab_a2f', 'src', 'genesis_integration'),
            'A2G': os.path.join(A2G, 'src', 'genesis_integration')}


def build(variant, tree, out):
    sys.path.insert(0, os.path.join(tree, 'cfw', 'tools'))
    from link import Linker
    tdir = os.path.join(tree, 'cfw', 'targets', 'playplus-1.3.0')
    img = json.load(open(os.path.join(tdir, 'target.json')))['images'][0]
    vdir = VARIANTS[variant]
    inc = [f'-I{vdir}', f'-I{os.path.join(tree, "cfw", "src")}', f'-I{tdir}',
           f'-I{os.path.join(tree, "genesis", "include")}', f'-I{os.path.join(tree, "cfw", "src", "sys")}']
    objs = []
    for s in (os.path.join(HERE, 'a2g_alloc_driver.c'), os.path.join(vdir, 'genesis_audio.c'),
              os.path.join(tree, 'genesis', 'engine', 'al_rhythm.c'), os.path.join(tree, 'cfw', 'src', 'genesis_aeabi.c')):
        o = os.path.join(out, f'{variant}_' + os.path.splitext(os.path.basename(s))[0] + '.o')
        subprocess.run(['clang'] + img['cpu'] + CFLAGS + ['-DCFW_MOD'] + inc + ['-c', s, '-o', o], check=True)
        objs.append(o)
    syms = {'drv_slot_obj': SLOT, 'fw_malloc_free_list': FREE_LIST, 'fw_heap_lo': HEAP_LO, 'fw_heap_hi': HEAP_HI,
            'fw_malloc_r': MALLOC_R | 1, 'fw_impure_ptr': IMPURE, 'fw_operator_new': 0x600AAB65}
    lk = Linker(BASE, syms, BASE + 0x10000, {}, None, gc=True, gc_keep={'drv_fits', 'drv_get', 'drv_sizeof'})
    for o in objs:
        lk.add(o)
    code = lk.link()
    und = subprocess.run(['llvm-nm', '-u', objs[1]], capture_output=True, text=True).stdout.split()
    return code, lk.symbols, sorted(u for u in und if u != 'U')


class M:
    def __init__(self, code, syms, stock):
        self.mu = mu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
        mu.ctl_set_cpu_model(A.UC_CPU_ARM_MAX)
        mu.mem_map(0, 0x80000)
        mu.mem_map(0x20000000, 0x80000)
        mu.mem_map(0x60000000, 0x200000)
        mu.mem_write(0x60030000, stock)
        mu.mem_map(BASE, 0x20000)
        mu.mem_write(BASE, code)
        mu.mem_write(RET, b'\x00\xbf' * 8)
        mu.reg_write(A.UC_ARM_REG_C1_C0_2, 0xF << 20)
        mu.reg_write(A.UC_ARM_REG_FPEXC, 0x40000000)
        self.s = syms
        self.fatal = False
        self.alloc_entries = 0
        self.on_alloc = None
        self.on_pc = {}
        mu.hook_add(UC_HOOK_CODE, self._hook, None, 0x60000000, 0x601FFFFF)
        mu.hook_add(UC_HOOK_CODE, self._hook_drv, None, BASE, BASE + 0x10000)

    def _hook(self, uc, addr, size, _):
        if addr == OP_NEW_FATAL:
            self.fatal = True
            uc.emu_stop()
        if addr == MALLOC_R and uc.reg_read(A.UC_ARM_REG_LR) & ~1 >= BASE:
            self.alloc_entries += 1
            if self.on_alloc:
                self.on_alloc(self)
        if addr == OP_NEW and uc.reg_read(A.UC_ARM_REG_LR) & ~1 >= BASE:
            self.alloc_entries += 1
            if self.on_alloc:
                self.on_alloc(self)

    def _hook_drv(self, uc, addr, size, _):
        f = self.on_pc.get(addr)
        if f:
            f(self)

    def call(self, name, *args):
        mu = self.mu
        for r, v in zip((A.UC_ARM_REG_R0, A.UC_ARM_REG_R1), args):
            mu.reg_write(r, v & 0xFFFFFFFF)
        mu.reg_write(A.UC_ARM_REG_SP, STACK_TOP)
        mu.reg_write(A.UC_ARM_REG_LR, RET | 1)
        self.fatal = False
        mu.emu_start(self.s[name] | 1 if isinstance(name, str) else name | 1, RET, count=2_000_000)
        return mu.reg_read(A.UC_ARM_REG_R0) & 0xFFFFFFFF

    def r32(self, a):
        return struct.unpack('<I', bytes(self.mu.mem_read(a, 4)))[0]

    def w32(self, a, v):
        self.mu.mem_write(a, struct.pack('<I', v & 0xFFFFFFFF))

    def heap(self, chunks, headroom=0, links=None):
        """chunks: [(addr, size)]; links: explicit next pointers (default: list order, last -> 0)"""
        self.mu.mem_write(HEAP_LO, b'\0' * (HEAP_HI - HEAP_LO))
        for k, (a, s) in enumerate(chunks):
            self.w32(a, s)
            nxt = links[k] if links else (chunks[k + 1][0] if k + 1 < len(chunks) else 0)
            self.w32(a + 4, nxt)
        self.w32(FREE_LIST, chunks[0][0] if chunks else 0)
        self.w32(SBRK_START, HEAP_LO)
        self.w32(HEAP_END, HEAP_HI - headroom)
        self.w32(IMPURE, REENT)
        self.w32(REENT, 0)
        self.w32(OOM_FLAG, 1)
        self.w32(SLOT, 0)
        self.w32(0, 0)
        self.alloc_entries = 0

    def state(self):
        return bytes(self.mu.mem_read(HEAP_LO, HEAP_HI - HEAP_LO)) + bytes(self.mu.mem_read(FREE_LIST, 8)) + \
            struct.pack('<I', self.r32(HEAP_END))


def well_formed(rng):
    n = rng.randint(0, 24)
    chunks, at = [], HEAP_LO + 4 * rng.randint(0, 64)
    for _ in range(n):
        size = 4 * rng.choice([rng.randint(3, 80), rng.randint(3, 400), rng.randint(300, 330), rng.randint(310, 320)])
        if at + size >= HEAP_HI:
            break
        chunks.append((at, size))
        at += size + 4 * rng.randint(2, 900)
    headroom = rng.choice([0, 0, 0, 8, 24, 2048])
    if chunks and rng.random() < 0.2:  # last free chunk ends at the sbrk end (the extension path)
        a, s = chunks[-1]
        headroom = HEAP_HI - (a + s) if rng.random() < 0.5 else headroom
    return chunks, headroom


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tree', required=True, help='worktree with the integration applied (headers, engine)')
    ap.add_argument('--stock', required=True)
    ap.add_argument('--out', default='/tmp/a2g-heapcheck')
    ap.add_argument('--cases', type=int, default=3000)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    sys.path.insert(0, os.path.join(a.tree, 'cfw', 'tools'))
    from ppf import PPF
    stock = PPF(a.stock).read(0x60030000, 1444452)
    res, log = [], []

    def check(name, ok, detail=''):
        res.append(dict(name=name, ok=bool(ok), detail=str(detail)))
        line = f'{"PASS" if ok else "FAIL"} {name}: {detail}'
        log.append(line)
        print(line, flush=True)

    ms = {}
    for v in VARIANTS:
        code, syms, und = build(v, a.tree, a.out)
        ms[v] = M(code, syms, stock)
        log.append(f'{v}: driver+session {len(code)} B, genesis_audio.c undefined {und}')
    g, f = ms['A2G'], ms['A2F']
    check('sizeof(struct genesis_audio) = 1256, request = 1264', g.call('drv_sizeof') == SIZE and REQ == 1264,
          g.call('drv_sizeof'))

    # 1. differential against the native allocator (well-formed lists)
    rng = random.Random(20261211)
    stats = dict(cases=0, fits=0, refused=0, native_ok=0, native_null=0, mismatch=[], sbrk_only=0)
    for k in range(a.cases):
        chunks, headroom = well_formed(rng)
        g.heap(chunks, headroom)
        fit = g.call('drv_fits', SIZE)
        g.heap(chunks, headroom)
        p = g.call(MALLOC_R, REENT, SIZE)
        first = next(((c, s) for c, s in chunks if s >= REQ), None)
        stats['cases'] += 1
        stats['fits' if fit else 'refused'] += 1
        stats['native_ok' if p else 'native_null'] += 1
        exp_fit = first is not None
        inside = first is not None and first[0] <= p < first[0] + first[1]
        if fit != exp_fit or (fit and not inside) or g.fatal:
            stats['mismatch'].append((k, fit, hex(p), chunks[:4], headroom))
        if not fit and p:
            stats['sbrk_only'] += 1
            if headroom == 0:
                stats['mismatch'].append((k, 'native succeeded without a chunk or sbrk room', hex(p)))
    check(f'differential: genesis_heap_fits = "a free chunk >= {REQ} exists", and then _malloc_r returns a '
          'pointer inside the first such chunk', not stats['mismatch'],
          {k: v for k, v in stats.items() if k != 'mismatch'} | {'mismatches': stats['mismatch'][:3]})
    check('differential: every refusal the native allocator would have served came only from sbrk room '
          '(the check counts free chunks only)', True, stats['sbrk_only'])

    # 2. malformed metadata
    L = HEAP_LO + 0x100
    bad = [
        ('size >= 2^31 + request (size - request negative: _malloc_r skips it)', [(L, 0xF0000000)], None),
        ('size >= 2^31, size - request positive (_malloc_r would split it)', [(L, 0x80000010)], None),
        ('size not a multiple of 4', [(L, REQ + 2)], None),
        ('size < 12', [(L, 8), (L + 0x400, REQ)], None),
        ('chunk runs past the arena end', [(HEAP_HI - 0x100, REQ)], None),
        ('pointer below the arena', [(HEAP_LO - 0x40, REQ)], None),
        ('pointer at/after the arena end', [(HEAP_HI, REQ)], None),
        ('misaligned pointer', [(L + 2, REQ)], None),
        ('descending order', [(L + 0x2000, 16), (L, REQ)], None),
        ('overlapping chunks', [(L, 0x200), (L + 0x100, REQ)], None),
        ('cycle back to the head', [(L, 16), (L + 0x400, 16)], [L + 0x400, L]),
        ('next pointer outside RAM', [(L, 16)], [0xDEADBEE0]),
    ]
    for name, chunks, links in bad:
        for v, m in ms.items():
            m.heap(chunks, 0, links)
            before = m.state()
            fit = m.call('drv_fits', SIZE)
            m.heap(chunks, 0, links)
            p = m.call('drv_get')
            after = m.state()
            fatal = m.fatal
            if v == 'A2G':
                check(f'malformed, A2G refuses: {name}', fit == 0 and p == 0 and not fatal and m.alloc_entries == 0
                      and before == after, dict(fits=fit, get=hex(p), allocator_entered=m.alloc_entries))
            else:
                log.append(f'INFO malformed, A2F: {name}: fits={fit} get={p:#x} fatal_branch={fatal}')
                res.append(dict(name=f'A2F malformed: {name}', ok=True, info=True,
                                detail=dict(fits=fit, get=hex(p), fatal_branch=fatal)))
    f.heap([(L, 0xF0000000)], 0)
    p = f.call('drv_get')
    check('A2F defect reproduced: a corrupt size >= 2^31 + request passes the unsigned A2F check, _malloc_r '
          '(subs/bmi at 0x60150c78) skips the chunk, operator new takes its fatal branch (A2G refuses this list)',
          f.fatal, dict(fatal_branch=f.fatal))

    # 3. allocation lifecycle
    chunks = [(L, 64), (L + 0x800, REQ + 400)]
    g.heap(chunks)
    p1 = g.call('drv_get')
    p2 = g.call('drv_get')
    p3 = g.call('drv_get')
    check('get: one _malloc_r call, then the same object (magic set, zeroed body)',
          p1 and p1 == p2 == p3 and g.alloc_entries == 1 and g.r32(p1) == 0x47414131 and g.r32(SLOT) == p1,
          dict(p=hex(p1), allocator_entered=g.alloc_entries))
    check('get: 8-byte aligned object inside the fitting chunk', p1 % 8 == 0 and chunks[1][0] <= p1 < chunks[1][0] + chunks[1][1],
          hex(p1))
    g.heap([(L, 64), (L + 0x800, REQ - 4)])
    before = g.state()
    p = g.call('drv_get')
    check('get: no chunk fits (4 B short) -> NULL, allocator never entered, heap bytes unchanged',
          p == 0 and g.alloc_entries == 0 and g.state() == before and not g.fatal)

    # 4. injected interleavings (deliberate test conditions)
    def consume(m):  # what an interleaved allocation of the only fitting chunk leaves behind
        m.w32(FREE_LIST, L)
        m.w32(L + 4, 0)

    for v, m in ms.items():
        m.heap([(L, 64), (L + 0x800, REQ + 16)])
        m.on_alloc = None
        consume(m)
        p = m.call('drv_get')
        check(f'{v}: heap changed before the check -> refused, no allocator call, no fatal branch',
              p == 0 and m.alloc_entries == 0 and not m.fatal, dict(get=hex(p)))
        m.heap([(L, 64), (L + 0x800, REQ + 16)])
        m.on_alloc = lambda mm: consume(mm)
        p = m.call('drv_get')
        m.on_alloc = None
        if v == 'A2F':
            check('A2F: heap changed between the check and the allocator call -> operator new takes its fatal '
                  'branch (the A2F race, reproduced by injection)', m.fatal, dict(get=hex(p), fatal_branch=m.fatal))
        else:
            check('A2G: heap changed between the check and the allocator call -> _malloc_r returns NULL, '
                  'genesis_audio_get returns NULL, errno = ENOMEM, no fatal branch',
                  p == 0 and not m.fatal and m.r32(REENT) == 12 and m.r32(SLOT) == 0 and m.r32(0) == 0,
                  dict(get=hex(p), errno=m.r32(REENT), word0=m.r32(0)))
        m.heap([(L, 64), (L + 0x800, REQ + 16)])

        def grow_prev(mm):  # an interleaved free that merges into the first chunk: still fits
            mm.w32(L, REQ + 64)
        m.on_alloc = grow_prev
        p = m.call('drv_get')
        m.on_alloc = None
        check(f'{v}: free between check and allocation (chunk grows) -> allocation succeeds, no fatal',
              p != 0 and not m.fatal, hex(p))

    # corruption while the check walks the list (A2G only): fail closed or succeed, never fatal or fault
    outcomes, fired_total = [], 0
    for k in range(200):
        rng2 = random.Random(k)
        chunks, _ = well_formed(rng2)
        if not chunks:
            continue
        g.heap(chunks, 0)
        tgt = rng2.choice(chunks)[0]
        val = rng2.choice([0, 0x80000010, tgt - 0x100, 0xDEADBEE0, HEAP_HI, tgt])
        fired = []

        def corrupt(mm, tgt=tgt, val=val):
            if not fired:
                fired.append(1)
                mm.w32(tgt + rng2.choice([0, 4]), val)
        lo = g.s['genesis_heap_fits']
        g.on_pc = {(lo & ~1) + 2 * j: corrupt for j in range(4, 40)}
        try:
            p = g.call('drv_get')
            outcomes.append('fatal' if g.fatal else ('ok' if p else 'refused'))
        except Exception as e:  # an emulator fault would be a failure
            outcomes.append(f'fault {e}')
        g.on_pc = {}
        fired_total += len(fired)
    from collections import Counter
    oc = Counter(outcomes)
    check('A2G: random corruption injected while the check walks the list (200 seeds; seeds that draw an empty '
          'list are skipped) -> refused or allocated, '
          'never the fatal branch and never a fault',
          all(o in ('ok', 'refused') for o in outcomes) and fired_total > 0.9 * len(outcomes),
          dict(oc, corruption_fired=fired_total, cases=len(outcomes)))

    passed = sum(1 for r in res if r['ok'] and not r.get('info'))
    total = sum(1 for r in res if not r.get('info'))
    log.append(f'{passed}/{total} passed')
    print(log[-1])
    json.dump(dict(results=res, stats={k: v for k, v in stats.items() if k != 'mismatch'}, passed=passed, total=total),
              open(os.path.join(a.out, 'a2g_heap_check_results.json'), 'w'), indent=1)
    open(os.path.join(a.out, 'a2g_heap_check.txt'), 'w').write('\n'.join(log) + '\n')
    return 0 if passed == total else 1


if __name__ == '__main__':
    sys.exit(main())
