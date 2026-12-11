#!/usr/bin/env python3
"""Static evidence for fw_operator_new on the stock Play+ 1.3.0 image: disassembly of the
operator new / newlib-nano malloc / _sbrk chain and the literals that define the heap arena.

usage: stock_allocator_static.py [PlayPlus_v1.3.0.ppf]"""
import os
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'cfw', 'tools'))
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS  # noqa: E402
from ppf import PPF  # noqa: E402

BASE = 0x60030000
RANGES = [
    ('fw_operator_new thunk (symbols.ld 0x600aab65)', 0x600AAB64, 0x08),
    ('operator new body: malloc(reent=0); on NULL, if *0x20004c94 then 160 x LED set, flush, b .', 0x600AD664, 0x40),
    ('newlib-nano malloc (_malloc_r): size=((n+3)&~3)+8, min 12; free list, then sbrk', 0x60150BF4, 0xE4),
    ('sbrk_aligned', 0x60150BB4, 0x3C),
    ('_sbrk_r', 0x60151738, 0x1C),
    ('_sbrk: heap_end static, initial = end of .bss', 0x601713E0, 0x34),
    ('_sbrk limit check: new end must be < limit', 0x60171490, 0x12),
]
LITERALS = [
    ('operator new OOM flag byte address', 0x600AD6A4),
    ('operator new LED context', 0x600AD6A8),
    ('operator new LED colour table', 0x600AD6AC),
    ('__malloc_free_list', 0x60150CD8),
    ('__malloc_sbrk_start', 0x60150BF0),
    ('errno', 0x60151754),
    ('_sbrk heap_end variable', 0x60171414),
    ('_sbrk initial heap end (end of .bss)', 0x60171418),
    ('_sbrk limit', 0x601714A4),
]


def main():
    ppf = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'PlayPlus_v1.3.0.ppf')
    img = PPF(ppf).image(BASE)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    sp, pc = struct.unpack_from('<II', img, 0)
    print(f'image {ppf}: reset SP {sp:#x}, reset PC {pc:#x}')
    for title, a, n in RANGES:
        print(f'\n## {title}')
        for i in md.disasm(img[a - BASE:a - BASE + n], a):
            print(f'{i.address:08x}: {i.mnemonic:8} {i.op_str}')
    print('\n## literals')
    lit = {}
    for title, a in LITERALS:
        lit[title] = v = struct.unpack_from('<I', img, a - BASE)[0]
        print(f'{a:08x}: {v:#010x}  {title}')
    lo, hi = lit['_sbrk initial heap end (end of .bss)'], lit['_sbrk limit']
    print(f'\nheap arena [{lo:#x}, {hi:#x}) = {hi - lo} bytes; stack [{hi:#x}, {sp:#x}) = {sp - hi} bytes')


if __name__ == '__main__':
    main()
