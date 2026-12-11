#!/usr/bin/env python3
"""A2F S5: can an exception handler reach the allocator? Read-only static walk over emulator memory.

Boots nothing new: loads a booted virtual Play+ snapshot (stock 1.3.0 + CFW candidate), reads the live
vector table through VTOR (0xE000ED08, the firmware relocates it), and walks the direct-call /
branch graph of every installed handler (exceptions 2..15 and all external IRQs) through the code
as it sits in emulator memory (ITCM copies included). Inside each straight-line run a small constant
tracker resolves literal veneers (ldr pc, [pc]) statically and callback pointers loaded through a
literal address (ldr rX, =A; ldr rY, [rX, #k]; blx rY) from the booted RAM state; those targets are
walked too and reported as "live" (true for this booted state, not for every future registration).
Reports whether any allocator entry is reachable, and every indirect transfer the walk could not
resolve. Unresolved transfers make the result a lower bound only.

usage: isr_alloc_reach.py PPF SNAPSHOT [--out FILE]"""
import argparse
import collections
import json
import os
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'cfw', 'vdev'), os.path.join(ROOT, 'cfw', 'tests'),
                os.path.join(ROOT, 'cfw', 'tools'), os.path.join(ROOT, 'research', 'g5c_2', 'diagnostics')]
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS  # noqa: E402
from capstone.arm import ARM_OP_IMM  # noqa: E402

ALLOC = {0x600AD664: 'operator new', 0x600AAB64: 'fw_operator_new thunk', 0x600AAB68: 'thunk 2',
         0x60150BF4: '_malloc_r'}
VTOR = 0xE000ED08
N_VECTORS = 16 + 160
MAX_INSNS = 2_000_000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ppf')
    ap.add_argument('snap')
    ap.add_argument('--out')
    a = ap.parse_args()
    from g5c2_interact import Device
    d = Device(a.ppf, a.snap)
    vp = d.vp
    mu = vp.mu
    vtor = vp.mmio_w.get(VTOR, 0)
    vt = [struct.unpack('<I', bytes(mu.mem_read(vtor + 4 * k, 4)))[0] for k in range(N_VECTORS)]
    default = collections.Counter(vt[2:]).most_common(1)[0][0]
    handlers = {}
    for k in range(2, N_VECTORS):
        if vt[k] & 1 and vt[k] != default:
            handlers.setdefault(vt[k] & ~1, []).append(k)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    md.detail = True

    def code(addr, n=64):
        try:
            return bytes(mu.mem_read(addr, n))
        except Exception:
            return b''

    seen, work = set(), []
    unresolved, reached_alloc, insns, live = [], {}, 0, []
    for h in handlers:
        work.append((h, h))

    def word(addr):
        b = code(addr, 4)
        return struct.unpack('<I', b)[0] if len(b) == 4 else None

    while work and insns < MAX_INSNS:
        addr, root = work.pop()
        regs = {}
        while addr not in seen and insns < MAX_INSNS:
            seen.add(addr)
            if addr in ALLOC:
                reached_alloc.setdefault(ALLOC[addr], set()).add(root)
                break
            got = list(md.disasm(code(addr, 4), addr, 1))
            if not got:
                unresolved.append((addr, 'undecodable', root))
                break
            i = got[0]
            insns += 1
            m, ops = i.mnemonic, i.operands
            nxt = addr + i.size
            dst = i.op_str.split(',')[0].strip()
            if m in ('ldr', 'ldr.w') and '[pc' in i.op_str:
                lit = ((addr + 4) & ~3) + ops[1].mem.disp
                if dst == 'pc':
                    t = word(lit)
                    if t:
                        live.append((addr, 'literal veneer', hex(t), root))
                        addr = t & ~1
                        continue
                    unresolved.append((addr, f'{m} {i.op_str}', root))
                    break
                regs[dst] = word(lit)
                addr = nxt
                continue
            if m in ('ldr', 'ldr.w') and len(ops) == 2 and ops[1].type == 3:  # ARM_OP_MEM
                base_reg = i.reg_name(ops[1].mem.base)
                if dst == 'pc':
                    if base_reg == 'sp':
                        break  # ldr pc, [sp], #k: return
                    unresolved.append((addr, f'{m} {i.op_str}', root))
                    break
                if base_reg in regs and regs[base_reg] is not None and ops[1].mem.index == 0:
                    regs[dst] = word(regs[base_reg] + ops[1].mem.disp)
                else:
                    regs.pop(dst, None)
                addr = nxt
                continue
            if m in ('bl', 'blx') and ops and ops[0].type == ARM_OP_IMM:
                work.append((ops[0].imm & ~1, root))
                for r in ('r0', 'r1', 'r2', 'r3', 'r12', 'ip', 'lr'):
                    regs.pop(r, None)
                addr = nxt
                continue
            if m == 'blx':
                t = regs.get(i.op_str.strip())
                if t:
                    live.append((addr, f'blx {i.op_str} (booted RAM state)', hex(t), root))
                    work.append((t & ~1, root))
                else:
                    unresolved.append((addr, f'blx {i.op_str}', root))
                for r in ('r0', 'r1', 'r2', 'r3', 'r12', 'ip', 'lr'):
                    regs.pop(r, None)
                addr = nxt
                continue
            if m in ('b', 'b.w') and ops and ops[0].type == ARM_OP_IMM:
                addr = ops[0].imm
                continue
            if (m.startswith('b') and m[1:3] in ('eq', 'ne', 'cs', 'hs', 'cc', 'lo', 'mi', 'pl', 'vs', 'vc', 'hi',
                                                  'ls', 'ge', 'lt', 'gt', 'le') and ops and ops[0].type == ARM_OP_IMM):
                work.append((ops[0].imm, root))
                addr = nxt
                continue
            if m in ('cbz', 'cbnz'):
                work.append((ops[1].imm, root))
                addr = nxt
                continue
            if m in ('tbb', 'tbh'):
                unresolved.append((addr, f'{m} {i.op_str}', root))
                break
            if m == 'bx':
                if i.op_str == 'lr':
                    break
                t = regs.get(i.op_str.strip())
                if t:
                    live.append((addr, f'bx {i.op_str} (booted RAM state)', hex(t), root))
                    addr = t & ~1
                    continue
                unresolved.append((addr, f'bx {i.op_str}', root))
                break
            if m.startswith('pop') and 'pc' in i.op_str:
                break
            if m.startswith('ldm') and 'pc' in i.op_str:
                break
            if m in ('udf', 'bkpt', 'svc'):
                break
            if dst in regs:
                regs.pop(dst)
            addr = nxt
    kinds = collections.Counter(u[1].split()[0] for u in unresolved)
    out = dict(vtor=hex(vtor), vectors=N_VECTORS, handlers=len(handlers), default_handler=hex(default),
               handler_vectors={hex(h): v for h, v in sorted(handlers.items())},
               instructions_walked=insns, walk_complete=insns < MAX_INSNS,
               allocator_reached_directly={k: sorted(hex(r) for r in v) for k, v in reached_alloc.items()},
               resolved_indirect=len(live), resolved_sites=[(hex(x[0]), x[1], x[2], hex(x[3])) for x in live],
               unresolved_indirect=len(unresolved), unresolved_by_kind=dict(kinds),
               unresolved_handlers=sorted({hex(u[2]) for u in unresolved}),
               unresolved_sites=[(hex(u[0]), u[1], hex(u[2])) for u in unresolved[:200]])
    text = json.dumps(out, indent=1)
    print(text)
    if a.out:
        open(a.out, 'w').write(text + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
