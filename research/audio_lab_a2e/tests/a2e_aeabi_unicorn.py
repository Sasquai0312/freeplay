#!/usr/bin/env python3
"""Run-time ABI check of the compact engine's compiler helpers, executed as Thumb code in
Unicorn (no firmware needed): the corrected A2E helpers (harness link) and, for contrast, the
A2D helpers (a2d_aeabi.c, linked alone at the same address).

usage: a2e_aeabi_unicorn.py HARNESS_DIR A2D_OBJ_DIR_OR_- [--g6d-tree TREE]"""
import json
import os
import random
import struct
import subprocess
import sys

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
from unicorn import arm_const as A

RET = 0x10000


def machine(code, base):
    mu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    mu.ctl_set_cpu_model(A.UC_CPU_ARM_MAX)
    mu.mem_map(0, 0x100000)                 # low memory: catches stray writes to small addresses
    mu.mem_map(0x20000000, 0x10000)
    mu.mem_map(base & ~0xFFFF, 0x20000)
    mu.mem_write(base, code)
    mu.mem_write(RET, b'\x00\xbf' * 8)
    mu.reg_write(A.UC_ARM_REG_C1_C0_2, 0xF << 20)
    mu.reg_write(A.UC_ARM_REG_FPEXC, 0x40000000)
    return mu


def call(mu, addr, regs):
    for r, v in zip((A.UC_ARM_REG_R0, A.UC_ARM_REG_R1, A.UC_ARM_REG_R2, A.UC_ARM_REG_R3), regs):
        mu.reg_write(r, v & 0xFFFFFFFF)
    mu.reg_write(A.UC_ARM_REG_SP, 0x2000F000)
    mu.reg_write(A.UC_ARM_REG_LR, RET | 1)
    mu.mem_write(0, b'\0' * 64)
    mu.emu_start(addr | 1, RET, count=200000)
    out = [mu.reg_read(r) for r in (A.UC_ARM_REG_R0, A.UC_ARM_REG_R1, A.UC_ARM_REG_R2, A.UC_ARM_REG_R3)]
    low_dirty = bytes(mu.mem_read(0, 64)) != b'\0' * 64
    return out, low_dirty


def f32(x):
    return struct.unpack('<f', struct.pack('<f', float(x)))[0]


def check_set(name, mu, syms):
    rnd = random.Random(1)
    cases = [(0, 1), (1, 1), (14450000, 441), (2 ** 32 + 5, 3), (2 ** 64 - 1, 7), (123456789012345, 2 ** 33 + 1),
             (5, 9), (0xFFFFFFFF, 0xFFFFFFFF)] + [(rnd.getrandbits(rnd.choice((16, 32, 48, 64))),
                                                  rnd.getrandbits(rnd.choice((8, 16, 32, 40))) | 1) for _ in range(200)]
    ok_div, bad, dirty, faults = 0, [], 0, 0
    for n, d in cases:
        try:
            (q0, q1, r0, r1), low = call(mu, syms['__aeabi_uldivmod'], (n, n >> 32, d, d >> 32))
        except Exception as ex:
            faults += 1
            if len(bad) < 3:
                bad.append((n, d, f'fault {ex}'))
            continue
        dirty += low
        q, r = q0 | q1 << 32, r0 | r1 << 32
        if (q, r) == divmod(n, d) and not low:
            ok_div += 1
        elif len(bad) < 3:
            bad.append((n, d, (q, r), divmod(n, d), 'wrote low memory' if low else ''))
    fc = [0, 1, 441, 14450000, 2 ** 24 + 1, 2 ** 32 - 1, 2 ** 32, 2 ** 40 + 12345] + \
         [rnd.getrandbits(32) for _ in range(100)]
    ok_f, badf = 0, []
    for x in fc:
        (r0, _, _, _), _ = call(mu, syms['__aeabi_ul2f'], (x, x >> 32))
        got = struct.unpack('<f', struct.pack('<I', r0))[0]
        if got == f32(x):
            ok_f += 1
        elif len(badf) < 3:
            badf.append((x, got, f32(x)))
    print(f'{name}: __aeabi_uldivmod {ok_div}/{len(cases)} correct (wrote low memory: {dirty}, faulted: {faults}); '
          f'__aeabi_ul2f {ok_f}/{len(fc)} correct (result read from r0 per RTABI)')
    for b in bad + badf:
        print(f'  e.g. {b}')
    return ok_div == len(cases) and ok_f == len(fc)


def main():
    hdir = sys.argv[1]
    hj = json.load(open(os.path.join(hdir, 'harness.json')))
    mu = machine(open(os.path.join(hdir, 'harness.bin'), 'rb').read(), hj['base'])
    fixed = check_set('A2E corrected helpers (src/a2e_aeabi.c)', mu, hj['symbols'])
    a2d_ok = None
    if len(sys.argv) > 2 and sys.argv[2] != '-':
        tree = sys.argv[sys.argv.index('--g6d-tree') + 1] if '--g6d-tree' in sys.argv else '/tmp/freeplay-g6d'
        sys.path.insert(0, os.path.join(tree, 'cfw', 'tools'))
        from link import Linker
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
        o = os.path.join(sys.argv[2], 'a2d_aeabi_only.o')
        subprocess.run(['clang', '--target=thumbv7em-none-eabihf', '-mcpu=cortex-m7', '-mfloat-abi=hard', '-mthumb',
                        '-Oz', '-ffreestanding', '-fno-builtin', '-ffunction-sections', '-c',
                        os.path.join(root, 'research', 'audio_lab_a2d', 'src', 'a2d_aeabi.c'), '-o', o], check=True)
        lk = Linker(0x60800000, {}, 0x60810000, {}, None, gc=True, gc_keep={'__aeabi_uldivmod', '__aeabi_ul2f'})
        lk.add(o)
        code = lk.link()
        a2d_ok = check_set('A2D helpers (research/audio_lab_a2d/src/a2d_aeabi.c)', machine(code, 0x60800000),
                           lk.symbols)
    print(f'RESULT corrected={"PASS" if fixed else "FAIL"} a2d={"n/a" if a2d_ok is None else ("PASS" if a2d_ok else "FAIL")}')
    return 0 if fixed else 1


if __name__ == '__main__':
    sys.exit(main())
