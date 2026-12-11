#!/usr/bin/env python3
"""A2F S5 static allocator evidence from the verified stock image (read-only; nothing is executed).

1. Disassembles the malloc lock / unlock pair used by _malloc_r (0x60153118 / 0x60153124).
2. Finds every literal-pool word equal to the fatal-OOM flag address (0x20004c94) and every
   PC-relative load that references it, then classifies the store instructions that follow
   (who writes the flag, and with what).
3. Finds every direct BL/B.W call to operator new (0x600ad664), its thunk (0x600aab64/68) and
   _malloc_r (0x60150bf4), and reports which containing regions the vector table names as
   exception handlers (allocation from interrupt context).

usage: alloc_safety_static.py [PlayPlus_v1.3.0.ppf]"""
import os
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'cfw', 'tools'))
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS  # noqa: E402
from ppf import PPF  # noqa: E402

BASE = 0x60030000
FLAG = 0x20004C94
TARGETS = {0x600AD664: 'operator new', 0x600AAB64: 'fw_operator_new thunk', 0x600AAB68: 'thunk 2',
           0x60150BF4: '_malloc_r'}


def dis(md, img, a, n):
    return list(md.disasm(img[a - BASE:a - BASE + n], a))


def bl_target(hw1, hw2, pc):
    """Decode a Thumb-2 BL/B.W (T4) pair; returns (kind, target) or None."""
    if (hw1 & 0xF800) != 0xF000:
        return None
    op = hw2 & 0xD000
    if op not in (0xD000, 0x9000):
        return None
    s = (hw1 >> 10) & 1
    imm10 = hw1 & 0x3FF
    j1, j2 = (hw2 >> 13) & 1, (hw2 >> 11) & 1
    imm11 = hw2 & 0x7FF
    i1, i2 = 1 - (j1 ^ s), 1 - (j2 ^ s)
    off = (s << 24) | (i1 << 23) | (i2 << 22) | (imm10 << 12) | (imm11 << 1)
    if s:
        off -= 1 << 25
    return ('bl' if op == 0xD000 else 'b.w'), pc + 4 + off


def main():
    ppf = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'PlayPlus_v1.3.0.ppf')
    img = PPF(ppf).image(BASE)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    end = BASE + len(img)
    print(f'image {ppf}: {len(img)} bytes from {BASE:#x}')

    print('\n## malloc lock / unlock (called by _malloc_r at 0x60150c1e and 0x60150c9a / 0x60150ccc)')
    for a in (0x60153118, 0x60153124, 0x601509E4, 0x601509E8):
        for i in dis(md, img, a, 8)[:3]:
            print(f'{i.address:08x}: {i.mnemonic:8} {i.op_str}')
        print()

    print(f'## literal words equal to the OOM flag address {FLAG:#x}')
    lits = [BASE + o for o in range(0, len(img) - 3, 4) if struct.unpack_from('<I', img, o)[0] == FLAG]
    for la in lits:
        print(f'literal at {la:#x}')
    print('\n## PC-relative loads of those literals and the next 6 instructions')
    writers = []
    for o in range(0, len(img) - 4, 2):
        hw = struct.unpack_from('<H', img, o)[0]
        a = BASE + o
        tgt = None
        if (hw & 0xF800) == 0x4800:  # ldr rN, [pc, #imm8*4]
            tgt = ((a + 4) & ~3) + (hw & 0xFF) * 4
        elif hw == 0xF8DF:  # ldr.w rN, [pc, #imm12]
            hw2 = struct.unpack_from('<H', img, o + 2)[0]
            tgt = ((a + 4) & ~3) + (hw2 & 0xFFF)
        if tgt not in lits:
            continue
        ins = dis(md, img, a, 28)[:7]
        if not ins or ins[0].address != a:
            continue
        line = '; '.join(f'{i.mnemonic} {i.op_str}' for i in ins)
        print(f'{a:#x}: {line}')
        if any(i.mnemonic.startswith('str') for i in ins[1:]):
            writers.append(a)
    print(f'\nloads followed by a store within 6 instructions: {[hex(w) for w in writers]}')
    for w in writers:
        print(f'context before the writer at {w:#x}:')
        for i in dis(md, img, w - 8, 12):
            print(f'  {i.address:08x}: {i.mnemonic:8} {i.op_str}')

    print('\n## direct calls into the allocator')
    vt = [struct.unpack_from('<I', img, 4 * k)[0] & ~1 for k in range(16 + 160)]
    handlers = {v: k for k, v in enumerate(vt) if k >= 2 and BASE <= v < end}
    calls = {}
    for o in range(0, len(img) - 4, 2):
        hw1, hw2 = struct.unpack_from('<HH', img, o)
        r = bl_target(hw1, hw2, BASE + o)
        if r and r[1] in TARGETS:
            calls.setdefault(TARGETS[r[1]], []).append(BASE + o)
    for k, v in calls.items():
        print(f'{k}: {len(v)} direct call sites')
    hdirect = [(hex(a), k) for a, k in handlers.items() if a in TARGETS]
    print(f'exception vectors pointing straight at an allocator entry: {hdirect or "none"}')
    print(f'exception handlers in the vector table (first 176 entries): {len(handlers)} distinct addresses')
    return 0


if __name__ == '__main__':
    sys.exit(main())
