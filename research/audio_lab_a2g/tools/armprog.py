#!/usr/bin/env python3
"""A2G: whole-program Thumb-2 recovery over a booted virtual Play+ memory image (read-only).

Recursive descent from the exception vectors, every direct call target and every address-taken code
pointer (code addresses that appear as literal-pool or movw/movt constants, or as aligned words in
flash data). Control flow follows conditional instructions inside IT blocks to their fall-through (a register
written by a conditional instruction holds a ('phi', before, after) value afterwards),
decodes tbb/tbh tables bounded by a preceding cmp, and follows `ldr pc, [pc, #k]` veneers. A small
symbolic tracker records, for every call, store and indirect transfer, where the registers came
from (a0..a3 = incoming arguments, const, [base+off] loads).

Nothing here executes firmware code; memory is only read."""
import collections
import struct

from capstone import CS_ARCH_ARM, CS_MODE_MCLASS, CS_MODE_THUMB, Cs
from capstone.arm import ARM_CC_AL, ARM_OP_IMM, ARM_OP_MEM, ARM_OP_REG

FLASH = (0x60030000, 0x601B0000)  # stock image, code cave and the CFW extension region
ITCM = (0x00000000, 0x00080000)
ARGS = ('r0', 'r1', 'r2', 'r3')
CLOBBER = ('r0', 'r1', 'r2', 'r3', 'r12', 'ip', 'lr')
CONDS = {'eq', 'ne', 'cs', 'hs', 'cc', 'lo', 'mi', 'pl', 'vs', 'vc', 'hi', 'ls', 'ge', 'lt', 'gt', 'le'}


def in_code(a):
    return FLASH[0] <= a < FLASH[1] or ITCM[0] <= a < ITCM[1]


class Mem:
    def __init__(self, read):
        self._read = read
        self._cache = {}

    def bytes(self, a, n):
        try:
            return bytes(self._read(a, n))
        except Exception:
            return b''

    def word(self, a):
        b = self.bytes(a, 4)
        return struct.unpack('<I', b)[0] if len(b) == 4 else None

    def half(self, a):
        b = self.bytes(a, 2)
        return struct.unpack('<H', b)[0] if len(b) == 2 else None


class Insn:
    __slots__ = ('a', 'size', 'm', 'op', 'ops', 'cc', 'regs_w', 'raw')


class Program:
    def __init__(self, mem):
        self.mem = mem
        self.md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
        self.md.detail = True
        self.ins = {}
        self.func_of = {}
        self.funcs = set()
        self.calls = []        # (site, target, func, argexprs)
        self.stores = []       # (site, func, base_expr, off, value_expr, width)
        self.indirect = []     # (site, func, kind, reg, expr, conditional)
        self.veneers = []      # (site, func, target)
        self.tables = []       # (site, func, targets)
        self.unbounded = []    # (site, func, text)
        self.heap_touch = {}   # site -> literal
        self.consts = collections.defaultdict(set)  # code-pointer constant -> {site}
        self.bad = []
        self.succ = collections.defaultdict(set)

    def dec(self, a):
        if a in self.ins:
            return self.ins[a]
        b = self.mem.bytes(a, 4)
        got = list(self.md.disasm(b, a, 1)) if b else []
        if not got:
            self.ins[a] = None
            return None
        i = got[0]
        x = Insn()
        x.a, x.size, x.m, x.op, x.ops, x.cc = i.address, i.size, i.mnemonic, i.op_str, i.operands, i.cc
        x.raw = i
        self.ins[a] = x
        return x

    def reg(self, x, op):
        return x.raw.reg_name(op.reg)

    # ---- recursive descent ------------------------------------------------------------------
    def explore(self, roots, heap_lits=()):
        heap_lits = set(heap_lits)
        work = collections.deque((r & ~1, r & ~1, None) for r in roots)
        visited_state = set()
        while work:
            a, func, st = work.popleft()
            if func not in self.funcs:
                self.funcs.add(func)
            if st is None:
                st = {r: ('arg', k) for k, r in enumerate(ARGS)}
            prev = None
            it_left = 0
            before = None
            while True:
                if before is not None:
                    # a conditional instruction may or may not have executed: keep both values
                    for r in set(before) | set(st):
                        if before.get(r) != st.get(r):
                            st[r] = ('phi', before.get(r, ('?', r)), st.get(r, ('?', r)))
                    before = None
                if prev is not None:
                    self.succ[prev].add(a)
                prev = None
                if a in visited_state:
                    break
                visited_state.add(a)
                self.func_of.setdefault(a, func)
                x = self.dec(a)
                if x is None or not in_code(a):
                    self.bad.append((a, func))
                    break
                m, ops = x.m, x.ops
                cond = it_left > 0
                if it_left:
                    it_left -= 1
                    before = dict(st)
                prev = a
                if m.startswith('it') and len(m) <= 5 and all(c in 'te' for c in m[2:]):
                    it_left = len(m) - 1
                    a += x.size
                    continue
                nxt = a + x.size
                base_m = m.split('.')[0]
                dst = self.reg(x, ops[0]) if ops and ops[0].type == ARM_OP_REG else None
                # literal loads
                if base_m == 'ldr' and len(ops) == 2 and ops[1].type == ARM_OP_MEM and \
                        x.raw.reg_name(ops[1].mem.base) == 'pc':
                    lit = ((a + 4) & ~3) + ops[1].mem.disp
                    v = self.mem.word(lit)
                    if v is not None and v in heap_lits:
                        self.heap_touch[a] = v
                    if v is not None and v & 1 and in_code(v & ~1):
                        self.consts[v].add(a)
                    if dst == 'pc':
                        if v is not None and in_code(v & ~1):
                            self.veneers.append((a, func, v))
                            work.append((v & ~1, v & ~1, None)); self.succ[a].add(v & ~1)
                        else:
                            self.unbounded.append((a, func, f'{m} {x.op}'))
                        if not cond:
                            break
                        a = nxt
                        continue
                    st[dst] = ('const', v)
                    a = nxt
                    continue
                if base_m in ('movw', 'mov') and dst and len(ops) == 2 and ops[1].type == ARM_OP_IMM:
                    st[dst] = ('const', ops[1].imm & 0xFFFFFFFF)
                    a = nxt
                    continue
                if base_m == 'movt' and dst and st.get(dst, (None,))[0] == 'const' and st[dst][1] is not None:
                    v = (st[dst][1] & 0xFFFF) | ((ops[1].imm & 0xFFFF) << 16)
                    st[dst] = ('const', v)
                    if v in heap_lits:
                        self.heap_touch[a] = v
                    if v & 1 and in_code(v & ~1):
                        self.consts[v].add(a)
                    a = nxt
                    continue
                if base_m == 'adr' and dst:
                    st[dst] = ('const', ((a + 4) & ~3) + ops[1].imm)
                    a = nxt
                    continue
                if base_m in ('mov', 'movs') and dst and len(ops) == 2 and ops[1].type == ARM_OP_REG:
                    src = self.reg(x, ops[1])
                    if dst == 'pc':
                        self.indirect.append((a, func, 'mov pc', src, st.get(src), cond))
                        if not cond:
                            break
                    st[dst] = st.get(src, ('?', src))
                    a = nxt
                    continue
                if base_m in ('ldr', 'ldrb', 'ldrh', 'ldrsb', 'ldrsh') and len(ops) == 2 and ops[1].type == ARM_OP_MEM:
                    b = x.raw.reg_name(ops[1].mem.base)
                    idx = ops[1].mem.index
                    e = ('load', st.get(b, ('?', b)), ops[1].mem.disp,
                         x.raw.reg_name(idx) if idx else None, base_m)
                    if dst == 'pc':
                        if b == 'sp':
                            if not cond:
                                break
                            a = nxt
                            continue
                        self.indirect.append((a, func, 'ldr pc', b, e, cond))
                        if not cond:
                            break
                        a = nxt
                        continue
                    st[dst] = e
                    a = nxt
                    continue
                if base_m == 'ldrd' and len(ops) == 3 and ops[2].type == ARM_OP_MEM:
                    b = x.raw.reg_name(ops[2].mem.base)
                    bb = st.get(b, ('?', b))
                    st[self.reg(x, ops[0])] = ('load', bb, ops[2].mem.disp, None, 'ldr')
                    st[self.reg(x, ops[1])] = ('load', bb, ops[2].mem.disp + 4, None, 'ldr')
                    a = nxt
                    continue
                if base_m in ('str', 'strb', 'strh') and len(ops) == 2 and ops[1].type == ARM_OP_MEM:
                    b = x.raw.reg_name(ops[1].mem.base)
                    v = self.reg(x, ops[0])
                    self.stores.append((a, func, st.get(b, ('?', b)), ops[1].mem.disp, st.get(v, ('?', v)),
                                        base_m, x.raw.reg_name(ops[1].mem.index) if ops[1].mem.index else None))
                    a = nxt
                    continue
                if base_m == 'strd' and len(ops) == 3 and ops[2].type == ARM_OP_MEM:
                    b = x.raw.reg_name(ops[2].mem.base)
                    for k in (0, 1):
                        v = self.reg(x, ops[k])
                        self.stores.append((a, func, st.get(b, ('?', b)), ops[2].mem.disp + 4 * k,
                                            st.get(v, ('?', v)), 'str', None))
                    a = nxt
                    continue
                if base_m in ('stm', 'stmia', 'stmea') and ops and ops[0].type == ARM_OP_REG:
                    b = self.reg(x, ops[0])
                    for k, o in enumerate(ops[1:]):
                        v = self.reg(x, o)
                        self.stores.append((a, func, st.get(b, ('?', b)), 4 * k, st.get(v, ('?', v)), 'stm', None))
                    st.pop(b, None)
                    a = nxt
                    continue
                if base_m in ('add', 'adds', 'sub', 'subs') and dst and len(ops) == 3 and ops[2].type == ARM_OP_IMM \
                        and ops[1].type == ARM_OP_REG:
                    src = st.get(self.reg(x, ops[1]), ('?', self.reg(x, ops[1])))
                    k = ops[2].imm if base_m.startswith('add') else -ops[2].imm
                    if src[0] == 'const' and src[1] is not None:
                        st[dst] = ('const', (src[1] + k) & 0xFFFFFFFF)
                    else:
                        st[dst] = ('add', src, k)
                    a = nxt
                    continue
                if base_m in ('add', 'adds') and dst and len(ops) == 2 and ops[1].type == ARM_OP_IMM:
                    src = st.get(dst, ('?', dst))
                    st[dst] = ('const', (src[1] + ops[1].imm) & 0xFFFFFFFF) if src[0] == 'const' and src[1] is not None \
                        else ('add', src, ops[1].imm)
                    a = nxt
                    continue
                if base_m in ('bl', 'blx') and ops and ops[0].type == ARM_OP_IMM:
                    t = ops[0].imm
                    self.calls.append((a, t, func, {r: st.get(r) for r in ARGS}))
                    work.append((t, t, None)); self.succ[a].add(t)
                    for r in CLOBBER:
                        st.pop(r, None)
                    st['r0'] = ('ret', t)
                    a = nxt
                    continue
                if base_m == 'blx':
                    r = self.reg(x, ops[0])
                    self.indirect.append((a, func, 'blx', r, st.get(r, ('?', r)), cond,
                                          {q: st.get(q) for q in ARGS}))
                    for q in CLOBBER:
                        st.pop(q, None)
                    st['r0'] = ('ret', 'indirect')
                    a = nxt
                    continue
                if base_m == 'bx':
                    r = self.reg(x, ops[0])
                    if r == 'lr':
                        if not cond:
                            break
                        a = nxt
                        continue
                    self.indirect.append((a, func, 'bx', r, st.get(r, ('?', r)), cond, {q: st.get(q) for q in ARGS}))
                    if not cond:
                        break
                    a = nxt
                    continue
                if base_m in ('b',) or (base_m[:1] == 'b' and base_m[1:3] in CONDS and len(base_m) == 3):
                    if ops and ops[0].type == ARM_OP_IMM:
                        t = ops[0].imm
                        work.append((t, func, dict(st))); self.succ[a].add(t)
                        if base_m == 'b' and not cond and x.cc in (ARM_CC_AL, 0):
                            break
                        a = nxt
                        continue
                if base_m in ('cbz', 'cbnz'):
                    work.append((ops[1].imm, func, dict(st))); self.succ[a].add(ops[1].imm)
                    a = nxt
                    continue
                if base_m in ('tbb', 'tbh'):
                    tg = self.table(a, x, base_m)
                    if tg is None:
                        self.unbounded.append((a, func, f'{m} {x.op}'))
                    else:
                        self.tables.append((a, func, tg))
                        for t in tg:
                            work.append((t, func, dict(st))); self.succ[a].add(t)
                    break
                if (base_m.startswith('pop') or base_m.startswith('ldm')) and 'pc' in x.op:
                    if not cond:
                        break
                    a = nxt
                    continue
                if base_m in ('udf', 'bkpt'):
                    break
                # anything else: invalidate written registers
                try:
                    _, w = x.raw.regs_access()
                    for r in w:
                        st.pop(x.raw.reg_name(r), None)
                except Exception:
                    if dst:
                        st.pop(dst, None)
                a = nxt

    def table(self, a, x, kind):
        """tbb/tbh [pc, rX(, lsl #1)]: number of entries from the closest preceding `cmp rX, #N`
        guarded by bhi/bcs (searched over the 6 preceding halfword-aligned instructions)."""
        idx = x.raw.reg_name(x.ops[0].mem.index) if x.ops and x.ops[0].type == ARM_OP_MEM else None
        if x.raw.reg_name(x.ops[0].mem.base) != 'pc' or not idx:
            return None
        n = None
        for back in range(2, 24, 2):
            p = self.dec(a - back)
            if p and p.a + p.size <= a and p.m.split('.')[0] == 'cmp' and len(p.ops) == 2 \
                    and p.ops[1].type == ARM_OP_IMM and p.raw.reg_name(p.ops[0].reg) == idx:
                between = [self.dec(q) for q in range(p.a + p.size, a, 2)]
                if any(b and b.m.split('.')[0] in ('bhi', 'bcs', 'bhs') for b in between):
                    n = p.ops[1].imm + 1
                    break
        if n is None:
            return None
        base = a + 4
        out = []
        for k in range(n):
            off = (self.mem.bytes(base + k, 1) or b'\0')[0] if kind == 'tbb' else (self.mem.half(base + 2 * k) or 0)
            out.append(base + 2 * off)
        return sorted(set(out))


def expr(e):
    """Readable form of a symbolic value."""
    if e is None:
        return '?'
    k = e[0]
    if k == 'const':
        return f'{e[1]:#x}' if e[1] is not None else 'const?'
    if k == 'load':
        inner = expr(e[1])
        idx = f'+{e[3]}*' if e[3] else ''
        return f'[{inner}{idx}+{e[2]:#x}]'
    if k == 'add':
        return f'({expr(e[1])}+{e[2]:#x})'
    if k == 'arg':
        return f'a{e[1]}'
    if k == 'phi':
        return f'({expr(e[1])} | {expr(e[2])})'
    if k == 'ret':
        return f'ret({e[1]:#x})' if isinstance(e[1], int) else 'ret(indirect)'
    return str(e[1]) if len(e) > 1 else k
