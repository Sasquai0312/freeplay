#!/usr/bin/env python3
"""A2G §7: find every instruction that can store to a fixed RAM slot, by linear sweep (independent of
control-flow recovery).

For a slot S: every literal-pool word V with S - 0x400 <= V <= S, every PC-relative `ldr rX, [pc, #k]`
(16- and 32-bit encodings, at every halfword) that loads such a word, and every movw/movt pair that
builds V; then the next 40 instructions are decoded and every store through rX (or a copy of it) whose
effective address can be S is reported, together with any instruction that redefines rX first. Indexed
stores and block stores (stm, strd) through the base are reported too, as are calls that receive the
base (memcpy/memset-style writes through a callee).

usage: slot_writers.py STOCK_OR_CANDIDATE.ppf SLOT [SLOT...] [--g6d TREE]"""
import argparse
import json
import os
import struct
import sys

from capstone import CS_ARCH_ARM, CS_MODE_MCLASS, CS_MODE_THUMB, Cs
from capstone.arm import ARM_OP_IMM, ARM_OP_MEM, ARM_OP_REG

BASE = 0x60030000
WINDOW = 0x400


def load(ppf, g6d):
    sys.path.insert(0, os.path.join(g6d, 'cfw', 'tools'))
    from ppf import PPF
    p = PPF(ppf)
    end = 0x601B0000
    img = bytearray()
    a = BASE
    while a < end:
        try:
            img += p.read(a, 0x1000)
        except Exception:
            break
        a += 0x1000
    return bytes(img)


def sources(img, lo, hi):
    """(insn address, register, value) for every literal load / movw+movt that yields lo <= value <= hi"""
    lits = {}
    for i in range(0, len(img) - 3, 4):
        v = struct.unpack_from('<I', img, i)[0]
        if lo <= v <= hi:
            lits[BASE + i] = v
    out = []
    for i in range(0, len(img) - 3, 2):
        h1 = struct.unpack_from('<H', img, i)[0]
        pc = BASE + i
        if (h1 & 0xF800) == 0x4800:  # ldr rt, [pc, #imm8*4]
            la = ((pc + 4) & ~3) + (h1 & 0xFF) * 4
            if la in lits:
                out.append((pc, (h1 >> 8) & 7, lits[la], 2))
        elif (h1 & 0xFF7F) == 0xF85F:  # ldr.w rt, [pc, #+/-imm12]
            h2 = struct.unpack_from('<H', img, i + 2)[0]
            imm = h2 & 0xFFF
            la = ((pc + 4) & ~3) + (imm if h1 & 0x80 else -imm)
            if la in lits:
                out.append((pc, h2 >> 12, lits[la], 4))
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    md.detail = True
    for i in range(0, len(img) - 7, 2):
        h1 = struct.unpack_from('<H', img, i)[0]
        if (h1 & 0xFBF0) != 0xF240:  # movw
            continue
        ins = list(md.disasm(img[i:i + 16], BASE + i, 3))
        if len(ins) < 2 or ins[0].mnemonic != 'movw':
            continue
        r = ins[0].operands[0].reg
        low = ins[0].operands[1].imm & 0xFFFF
        for j in ins[1:]:
            if j.mnemonic == 'movt' and j.operands[0].reg == r:
                v = low | (j.operands[1].imm & 0xFFFF) << 16
                if lo <= v <= hi:
                    out.append((j.address, ins[0].reg_name(r), v, 'movw/movt'))
    return out


def follow(img, md, at, reg, val, slot, n=40):
    """decode forward from the instruction after `at` and report possible writes to slot"""
    names = {reg if isinstance(reg, str) else f'r{reg}'}
    vals = {next(iter(names)): val}
    hits = []
    a = at
    first = list(md.disasm(img[a - BASE:a - BASE + 4], a, 1))
    a += first[0].size if first else 2
    for _ in range(n):
        got = list(md.disasm(img[a - BASE:a - BASE + 4], a, 1))
        if not got:
            break
        i = got[0]
        m = i.mnemonic.split('.')[0]
        ops = i.operands
        if m in ('str', 'strb', 'strh', 'strd', 'stm', 'stmia', 'stmea', 'stmdb'):
            mem = [o for o in ops if o.type == ARM_OP_MEM]
            if mem:
                b = i.reg_name(mem[0].mem.base)
                if b in vals:
                    ea = vals[b] + mem[0].mem.disp
                    width = 8 if m == 'strd' else {'str': 4, 'strh': 2, 'strb': 1}.get(m, 4)
                    if mem[0].mem.index:
                        hits.append((i.address, f'{i.mnemonic} {i.op_str}', 'indexed store through the base'))
                    elif ea <= slot < ea + width:
                        hits.append((i.address, f'{i.mnemonic} {i.op_str}', f'writes {ea:#x}'))
            elif ops and ops[0].type == ARM_OP_REG and i.reg_name(ops[0].reg) in vals:
                b = i.reg_name(ops[0].reg)
                span = 4 * (len(ops) - 1)
                if vals[b] <= slot < vals[b] + span:
                    hits.append((i.address, f'{i.mnemonic} {i.op_str}', 'block store over the slot'))
        if m in ('bl', 'blx') and ops and ops[0].type == ARM_OP_IMM:
            for r in ('r0', 'r1', 'r2', 'r3'):
                if r in vals and vals[r] <= slot < vals[r] + 0x1000:
                    hits.append((i.address, f'{i.mnemonic} {i.op_str}', f'passes {r} = {vals[r]:#x} to a callee'))
            for r in ('r0', 'r1', 'r2', 'r3', 'r12'):
                vals.pop(r, None)
        if m in ('add', 'adds') and len(ops) == 3 and ops[2].type == ARM_OP_IMM and ops[1].type == ARM_OP_REG \
                and i.reg_name(ops[1].reg) in vals:
            vals[i.reg_name(ops[0].reg)] = vals[i.reg_name(ops[1].reg)] + ops[2].imm
        elif m in ('mov', 'movs') and len(ops) == 2 and ops[1].type == ARM_OP_REG and i.reg_name(ops[1].reg) in vals:
            vals[i.reg_name(ops[0].reg)] = vals[i.reg_name(ops[1].reg)]
        else:
            try:
                _, w = i.regs_access()
                for r in w:
                    if i.reg_name(r) in vals and not m.startswith('str'):
                        vals.pop(i.reg_name(r))
            except Exception:
                pass
        if not vals:
            break
        if m in ('b', 'bx') or (m.startswith('pop') and 'pc' in i.op_str):
            break
        a += i.size
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ppf')
    ap.add_argument('slots', nargs='+')
    ap.add_argument('--g6d', default='/tmp/freeplay-g6d')
    ap.add_argument('--json')
    a = ap.parse_args()
    img = load(a.ppf, a.g6d)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    md.detail = True
    res = {}
    for s in a.slots:
        slot = int(s, 16)
        src = sources(img, slot - WINDOW, slot)
        hits = []
        for at, reg, val, kind in src:
            for h in follow(img, md, at, reg if isinstance(reg, str) else f'r{reg}', val, slot):
                hits.append(dict(base_from=hex(at), base=hex(val), insn=hex(h[0]), text=h[1], why=h[2]))
        res[hex(slot)] = dict(base_materializations=len(src), writes=hits)
        print(f'{slot:#x}: {len(src)} base materializations in [{slot - WINDOW:#x}, {slot:#x}], '
              f'{len(hits)} possible writes')
        for h in hits:
            print(f'   {h["insn"]}: {h["text"]}  ({h["why"]}; base {h["base"]} from {h["base_from"]})')
    if a.json:
        json.dump(res, open(a.json, 'w'), indent=1)


if __name__ == '__main__':
    main()
