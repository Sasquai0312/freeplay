#!/usr/bin/env python3
"""P1A-R: resolve the 12 indirect calls in stock toast redraw (0x600d9908).

Extends the A2H toastscan idea: identify object/vtable provenance for each blx,
map display-manager slots to stock methods, close those methods (and toast widget
type 0 / type 6 methods) over direct edges for allocator reachability, and report
the FLUSH residual (other dirty widget types, notably type 7 → snprintf → _malloc_r).

usage:
  toast_redraw_resolve.py [PPF] [G6D_TREE]
  defaults: /tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf  /tmp/freeplay-g6d
"""
from __future__ import annotations

import os
import struct
import sys

sys.path[:0] = [
    os.path.join(os.path.dirname(__file__), '..', '..', 'audio_lab_a2g', 'tools'),
]
from slot_writers import BASE, load  # noqa: E402

from capstone import CS_ARCH_ARM, CS_MODE_MCLASS, CS_MODE_THUMB, Cs  # noqa: E402
from capstone.arm import ARM_OP_IMM, ARM_OP_MEM  # noqa: E402

DISP_VT = 0x60076B88
TOAST_REDRAW = 0x600D9908
TOAST_SHOW = 0x600D99C0
TOAST_CTOR = 0x600D9758
TYPE0_VT = 0x600776F4
TYPE6_VT = 0x60077170
TYPE7_VT = 0x600776B4

ALLOC = {
    0x600AAB64: 'operator new thunk',
    0x600AAB68: 'operator new alias',
    0x600AD664: 'operator new',
    0x60150BF4: '_malloc_r',
}

# Display-manager slots used by toast redraw (target.h + disassembly).
DISP_SLOTS = {
    0x08: 'REFRESH',
    0x0C: 'MARK_COMPOSE',
    0x14: 'FLUSH',
    0x18: 'SET_POS',
    0x1C: 'SET_SIZE',
    0x24: 'SHOW',
    0x28: 'HIDE',
    0x34: 'SET_TEXT',
}

# (site, reg, vt_off or None for clock, how rN is loaded)
SITES = [
    (0x600D991C, 'r5', 0x18, 'disp', 'SET_POS(bg slot toast+0xc, x=0x2e, y=0x64)'),
    (0x600D992A, 'r5', 0x1C, 'disp', 'SET_SIZE(bg slot, w=0xe4, h=0x28)'),
    (0x600D9938, 'r3', 0x34, 'disp', 'SET_TEXT(text slot toast+0x10, msg=toast+0x19)'),
    (0x600D9948, 'r5', 0x18, 'disp', 'SET_POS(text slot, x=-1 keep, y=0x6c)'),
    (0x600D9952, 'r3', 0x24, 'disp', 'SHOW(text slot)'),
    (0x600D995C, 'r3', 0x24, 'disp', 'SHOW(bg slot)'),
    (0x600D9966, 'r3', 0x28, 'disp', 'HIDE(aux slot toast+0x14)'),
    (0x600D9970, 'r3', 0x08, 'disp', 'REFRESH(text slot)'),
    (0x600D997A, 'r3', 0x08, 'disp', 'REFRESH(bg slot)'),
    (0x600D9982, 'r3', 0x0C, 'disp', 'MARK_COMPOSE(disp)'),
    (0x600D998A, 'r3', 0x14, 'disp', 'FLUSH(disp)'),
    (0x600D9992, 'r3', 0x00, 'clock', 'clock->vt[0]() → store millis at toast+0x3c'),
]


def main():
    ppf = sys.argv[1] if len(sys.argv) > 1 else '/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf'
    g6d = sys.argv[2] if len(sys.argv) > 2 else '/tmp/freeplay-g6d'
    img = load(ppf, g6d)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    md.detail = True

    def insn(a):
        if not (BASE <= a < BASE + len(img)):
            return None
        return next(md.disasm(img[a - BASE:a - BASE + 4], a, 1), None)

    def func(entry, limit=0x10000):
        entry &= ~1
        seen, work, calls, ind = set(), [entry], set(), []
        while work:
            a = work.pop()
            while a not in seen and len(seen) < limit:
                i = insn(a)
                if i is None:
                    break
                seen.add(a)
                m, nx = i.mnemonic, a + i.size
                if m in ('bl', 'blx') and i.operands[0].type == ARM_OP_IMM:
                    calls.add(i.operands[0].imm & ~1)
                    a = nx
                    continue
                if m.startswith('blx') or (m == 'bx' and i.op_str != 'lr'):
                    ind.append((a, m + ' ' + i.op_str))
                    a = nx
                    continue
                cond = m.startswith('b') and i.operands and i.operands[0].type == ARM_OP_IMM and len(m) >= 3 and m[1:3] in (
                    'eq', 'ne', 'cs', 'cc', 'hs', 'lo', 'mi', 'pl', 'vs', 'vc', 'hi', 'ls', 'ge', 'lt', 'gt', 'le')
                if m in ('b', 'b.w') or cond or m in ('cbz', 'cbnz'):
                    t = i.operands[-1].imm
                    if m in ('b', 'b.w'):
                        if t < entry - 0x80 or t > entry + 0x10000:
                            calls.add(t & ~1)
                            break
                        a = t
                        continue
                    work.append(t)
                    a = nx
                    continue
                if m.startswith('tb'):
                    ind.append((a, 'table'))
                    break
                if m.startswith('pop') and 'pc' in i.op_str:
                    break
                if m.startswith('ldr') and i.op_str.startswith('pc'):
                    break
                a = nx
        return calls, ind

    def closure(root, maxf=600):
        todo, done, hit, allind = [root & ~1], {}, [], []
        while todo and len(done) < maxf:
            f = todo.pop()
            if f in done:
                continue
            if f in ALLOC:
                hit.append((hex(f), ALLOC[f]))
                done[f] = None
                continue
            c, ind = func(f)
            done[f] = (c, ind)
            allind += [(hex(f), hex(a), s) for a, s in ind]
            for t in c:
                t &= ~1
                if t not in done:
                    todo.append(t)
        return done, hit, allind

    print('=== P1A-R toast redraw resolve ===')
    print(f'PPF {ppf}')
    print(f'redraw {hex(TOAST_REDRAW)}  show {hex(TOAST_SHOW)}  ctor {hex(TOAST_CTOR)}')
    print(f'display manager vtable {hex(DISP_VT)}')
    print()
    print('Provenance (S): toast+0 = display manager; toast+8 = platform clock (UI+0x2f8 from controller vt+0x1c);')
    print('toast+0xc/0x10/0x14 = widget slots (ctor CREATE types 0, 6, 0); toast+0x19 = msg[33].')
    print()

    print('--- 12 sites ---')
    for site, reg, off, obj, note in SITES:
        if obj == 'disp':
            tgt = struct.unpack_from('<I', img, DISP_VT - BASE + off)[0] & ~1
            name = DISP_SLOTS.get(off, f'+{off:#x}')
            print(f'{hex(site)} blx {reg}: {obj} vt+{off:#x} ({name}) → {hex(tgt)}  // {note}')
        else:
            print(f'{hex(site)} blx {reg}: {obj} vt+0 (get millis)  // {note}')

    print()
    print('--- display methods: direct-edge allocator closure ---')
    for off, name in sorted(DISP_SLOTS.items()):
        entry = struct.unpack_from('<I', img, DISP_VT - BASE + off)[0] & ~1
        done, hit, ind = closure(entry)
        print(f'vt+{off:02x} {name:12s} {hex(entry)}  funcs={len(done)}  alloc={hit or []}  indirect={len(ind)}')

    print()
    print('--- SET_TEXT second hop: widget vt+0x10 (toast text slot is type 0) ---')
    t0_set = struct.unpack_from('<I', img, TYPE0_VT - BASE + 0x10)[0] & ~1
    done, hit, ind = closure(t0_set)
    print(f'type0 vt+0x10 {hex(t0_set)} funcs={len(done)} alloc={hit or []}  (stock: str r1,[r0,#0x10]; bx lr)')

    print()
    print('--- FLUSH → compose widget begin(+0)/render(+8): toast types 0 and 6 ---')
    for label, vt in (('type0', TYPE0_VT), ('type6', TYPE6_VT)):
        for off, nm in ((0, 'begin'), (8, 'render')):
            e = struct.unpack_from('<I', img, vt - BASE + off)[0] & ~1
            done, hit, ind = closure(e)
            print(f'{label} {nm:6s} {hex(e)} funcs={len(done)} alloc={hit or []} indirect={len(ind)}')

    print()
    print('--- FLUSH residual: type 7 begin reaches allocator over direct edges ---')
    t7 = struct.unpack_from('<I', img, TYPE7_VT - BASE)[0] & ~1
    done, hit, ind = closure(t7)
    print(f'type7 begin {hex(t7)} funcs={len(done)} alloc={hit} indirect={len(ind)}')
    print('witness path (S): type7 begin → 0x601517e0 (sniprintf) → 0x60153bf4 → _malloc_r')
    print('Scope: FLUSH drains the global dirty queue; a dirty type-7 widget can run during toast show.')

    print()
    print('--- clock get-time ---')
    done, hit, ind = closure(0x600B1394)
    print(f'fw_millis reader {hex(0x600B1394)} funcs={len(done)} alloc={hit or []}')
    print('Exact clock vtable word not recovered as a flash symbol; get-time is a counter read (S).')

    print()
    print('VERDICT_HINT: PARTIAL — toast-owned type0/6 + display leaf methods have no direct alloc edge;')
    print('FLUSH global compose can reach _malloc_r via dirty type-7 begin. Emulator observation (E): not run')
    print('(toast/EVE path stubbed in cfw/tools/emu.py; no full EVE model offline).')


if __name__ == '__main__':
    main()
