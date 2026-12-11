#!/usr/bin/env python3
"""A2G §7/§8: which exception handlers can reach the native allocator or deallocator?

Read-only. Loads a booted virtual Play+ snapshot, recovers the whole program (armprog.py), takes every
installed exception handler from the live vector table (VTOR), and computes what each handler can
reach. Every indirect transfer on the way gets a pointer origin and a candidate target set:

  const         the register holds a constant from a literal pool or movw/movt (structural)
  global slot   loaded from a fixed RAM address: candidates are the values stored there by any
                recovered store to that address, followed through registration functions whose
                callers pass a constant code pointer, plus the value observed in the booted state
  table         loaded from a fixed table base with an index: as above over the table
  field         loaded from offset k of an object or handle: candidates are all code pointers any
                recovered store writes at offset k (any base), through registration functions

Candidates are walked in turn until nothing new appears. A site is classified
RESOLVED_NO_ALLOCATOR_REACHABILITY / RESOLVED_ALLOCATOR_REACHABLE / PARTIALLY_RESOLVED / UNRESOLVED;
a site is never called safe because the emulator did not observe an allocation.

usage: irq_inventory.py PPF SNAPSHOT --out DIR [--g6d TREE]"""
import argparse
import collections
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import armprog  # noqa: E402
from armprog import expr, in_code  # noqa: E402

VTOR = 0xE000ED08
N_VECTORS = 16 + 160
HEAP_VARS = {0x20039B54: '__malloc_free_list', 0x20039B58: '__malloc_sbrk_start', 0x2003B198: '_sbrk heap end'}
FLASH_DATA = (0x60030000, 0x601B0000)
ALLOC = {0x600AD664: 'operator new', 0x600AAB64: 'operator new thunk', 0x600AAB68: 'operator new thunk 2',
         0x60150BF4: '_malloc_r', 0x60150BB4: 'sbrk_aligned', 0x60151738: '_sbrk_r', 0x601713E0: '_sbrk'}
FREE = {0x601509EC: 'free', 0x60150AB4: '_free_r', 0x600AAB6C: 'operator delete thunk',
        0x600AAB70: 'operator delete thunk 2'}
NORETURN_OK = {0x6016041E}  # std::__throw_bad_function_call: data after it is not code


def load_device(ppf, snap, g6d):
    for p in ('cfw/vdev', 'cfw/tests', 'cfw/tools', 'research/g5c_2/diagnostics'):
        sys.path.insert(0, os.path.join(g6d, p))
    from g5c2_interact import Device
    return Device(ppf, snap)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ppf')
    ap.add_argument('snap')
    ap.add_argument('--out', required=True)
    ap.add_argument('--g6d', default='/tmp/freeplay-g6d')
    ap.add_argument('--pins', help='manual_resolutions.json: exact candidate sets with evidence')
    a = ap.parse_args()
    pins = {}
    if a.pins:
        for g in json.load(open(a.pins))['groups']:
            for site in g['sites']:
                pins[int(site, 16)] = g
    os.makedirs(a.out, exist_ok=True)
    d = load_device(a.ppf, a.snap, a.g6d)
    mu = d.vp.mu
    mem = armprog.Mem(mu.mem_read)
    vtor = d.vp.mmio_w.get(VTOR, 0)
    vt = [mem.word(vtor + 4 * k) for k in range(N_VECTORS)]
    zero = sum(1 for v in vt[2:] if not v)
    handlers = collections.defaultdict(list)
    for k in range(2, N_VECTORS):
        if vt[k] and vt[k] & 1:
            handlers[vt[k] & ~1].append(k)

    P = armprog.Program(mem)
    roots = {vt[1]} | {h | 1 for h in handlers}
    P.explore(roots, HEAP_VARS)
    def prologue(t):
        b = mem.bytes(t, 4)
        x = next(P.md.disasm(b, t, 1), None) if b else None
        return bool(x) and (x.mnemonic.startswith('push') or x.mnemonic.startswith('stmdb') or
                            (x.mnemonic.startswith('sub') and x.op_str.startswith('sp')))

    def plausible(v):
        """small ITCM integers (0x1, 0x137, 0xffff, ...) are data unless they start with a prologue"""
        return bool(v & 1) and in_code(v & ~1) and (v >= FLASH_DATA[0] or prologue(v & ~1))

    # code reached only through data (vtables, callback tables) is invisible to descent from the
    # vectors: seed every linear-sweep bl target and every flash word that points at a prologue
    img = mem.bytes(FLASH_DATA[0], FLASH_DATA[1] - FLASH_DATA[0])
    seeds = set()
    for i in range(0, len(img) - 4, 2):
        h1, h2 = struct.unpack_from('<HH', img, i)
        if (h1 & 0xF800) == 0xF000 and (h2 & 0xD000) == 0xD000:
            s_, j1, j2 = (h1 >> 10) & 1, (h2 >> 13) & 1, (h2 >> 11) & 1
            off = (s_ << 24) | ((1 ^ j1 ^ s_) << 23) | ((1 ^ j2 ^ s_) << 22) | ((h1 & 0x3FF) << 12) | ((h2 & 0x7FF) << 1)
            t = FLASH_DATA[0] + i + 4 + (off - (1 << 25) if s_ else off)
            if FLASH_DATA[0] <= t < FLASH_DATA[1] and prologue(t):
                seeds.add(t | 1)
        if i % 4 == 0:
            w = struct.unpack_from('<I', img, i)[0]
            if w & 1 and in_code(w & ~1) and prologue(w & ~1):
                seeds.add(w)
    P.explore(seeds - {s for s in seeds if (s & ~1) in P.funcs}, HEAP_VARS)
    seeded = len(seeds)

    # address-taken code pointers: explore until nothing new
    while True:
        new = {v for v in P.consts if (v & ~1) not in P.funcs and plausible(v) and P.dec(v & ~1)}
        if not new:
            break
        P.explore(new, HEAP_VARS)
    entries = {t for _, t, _, _ in P.calls} | set(handlers) | {v & ~1 for _, _, v in P.veneers}

    def is_func(v):
        """a plausible function entry: a direct-call target, a handler, a veneer target, or a prologue"""
        if not v or not v & 1 or not in_code(v & ~1):
            return False
        t = v & ~1
        return t in entries or prologue(t) or (v >= FLASH_DATA[0] and t in P.funcs)

    calls_to = collections.defaultdict(list)
    for site, t, f, args in P.calls:
        calls_to[t].append((site, f, args))

    def const_of(e):
        return e[1] if e and e[0] == 'const' and e[1] is not None else None

    def registered(func, argk, depth=0, seen=None):
        """code pointers passed as argument argk to func by its callers (through argument forwarding)"""
        seen = seen or set()
        if (func, argk) in seen or depth > 4:
            return set(), [f'depth limit at {func:#x} a{argk}']
        seen.add((func, argk))
        vals, unk = set(), []
        for site, caller, args in calls_to.get(func, []):
            e = args.get(armprog.ARGS[argk]) if argk < 4 else None
            c = const_of(e)
            if c is not None:
                if is_func(c):
                    vals.add(c)
            elif e and e[0] == 'arg':
                v2, u2 = registered(caller, e[1], depth + 1, seen)
                vals |= v2
                unk += u2
            else:
                unk.append(f'call {site:#x} passes {expr(e)}')
        return vals, unk

    def value_set(e, where):
        if e and e[0] == 'phi':
            v1, u1 = value_set(e[1], where)
            v2, u2 = value_set(e[2], where)
            return v1 | v2, u1 + u2
        c = const_of(e)
        if c is not None:
            return ({c} if is_func(c) else set()), []
        if e and e[0] == 'arg':
            return registered(where, e[1])
        return set(), [f'store value {expr(e)}']

    stores_by_func = collections.defaultdict(list)
    for st in P.stores:
        stores_by_func[st[1]].append(st)

    def param_writes(func, argk, delta, depth=0):
        """values func (and functions it passes the pointer to) stores at [arg argk + delta]"""
        vals, unk, n = set(), [], 0
        if depth > 3:
            return vals, [f'depth limit in {func:#x}'], n
        for st in stores_by_func.get(func, []):
            base, off, idx = st[2], st[3], st[6]
            b_arg = base[0] == 'arg' and base[1] == argk
            b_add = base[0] == 'add' and base[1][0] == 'arg' and base[1][1] == argk
            if not (b_arg or b_add):
                continue
            ea = off + (base[2] if b_add else 0)
            if idx is not None:
                unk.append(f'{st[0]:#x}: indexed store through the parameter')
            elif ea <= delta < ea + 4:
                n += 1
                v, u = value_set(st[4], func)
                vals |= v
                unk += [f'{st[0]:#x}: {x}' for x in u]
        for site, t, f, args in P.calls:
            if f != func:
                continue
            for k, r in enumerate(armprog.ARGS):
                e = args.get(r)
                if e and e[0] == 'arg' and e[1] == argk:
                    v, u, m = param_writes(t, k, delta, depth + 1)
                elif e and e[0] == 'add' and e[1][0] == 'arg' and e[1][1] == argk and 0 <= delta - e[2]:
                    v, u, m = param_writes(t, k, delta - e[2], depth + 1)
                else:
                    continue
                vals |= v
                unk += u
                n += m
        return vals, unk, n

    def callee_writes(slot):
        vals, unk, n = set(), [], 0
        for site, t, f, args in P.calls:
            for k, r in enumerate(armprog.ARGS):
                b = const_of(args.get(r))
                if b is not None and b <= slot < b + 0x1000:
                    v, u, m = param_writes(t, k, slot - b)
                    vals |= v
                    unk += [f'call {site:#x}: {x}' for x in u]
                    n += m
        return vals, unk, n

    vt_stores = [st for st in P.stores if st[3] == 0 and const_of(st[4]) is not None
                 and not const_of(st[4]) & 1 and FLASH_DATA[0] <= const_of(st[4]) < FLASH_DATA[1]]
    vtables = sorted({const_of(st[4]) for st in vt_stores})

    # stores indexed for the writer search
    by_addr = collections.defaultdict(list)
    by_off = collections.defaultdict(list)
    for st in P.stores:
        site, f, base, off, val, w, idx = st
        b = const_of(base)
        if b is not None and idx is None:
            by_addr[(b + off) & 0xFFFFFFFF].append(st)
        elif b is not None and idx is not None:
            by_addr[('table', (b + off) & 0xFFFFFFFF)].append(st)
        if not (base and base[0] == '?' and base[1] == 'sp'):
            by_off[off].append(st)

    site_func = None

    def candidates(e):
        """(kind, slot description, candidate set, unknown writers); a phi origin is the union"""
        alts = None
        if e and e[0] == 'phi':
            alts = (e[1], e[2])
        elif e and e[0] == 'load' and e[1] and e[1][0] == 'phi':
            alts = (('load', e[1][1]) + tuple(e[2:]), ('load', e[1][2]) + tuple(e[2:]))
        if alts:
            parts = [candidates(x) for x in alts]
            kinds = sorted({p[0] for p in parts})
            return (kinds[0] if len(kinds) == 1 else 'phi', ' | '.join(p[1] for p in parts),
                    parts[0][2] | parts[1][2], parts[0][3] + parts[1][3])
        return candidates1(e)

    def candidates1(e):
        c = const_of(e)
        if c is not None:
            return 'const', f'{c:#x}', {c}, []
        if e and e[0] == 'arg':
            v, u = registered(site_func, e[1])
            return 'argument', f'a{e[1]} of {site_func:#x}', v, u
        if not e or e[0] != 'load':
            return 'unknown', expr(e), set(), [f'origin {expr(e)}']
        base, off, idx = e[1], e[2], e[3]
        if base and base[0] == 'load' and base[2] == 0 and base[3] is None and idx is None:
            vals = set()
            for vt in vtables:
                w = mem.word(vt + off)
                if is_func(w):
                    vals.add(w)
            return 'virtual call', f'vtable slot {off:#x} of {expr(base[1])}', vals, \
                [f'class-hierarchy over-approximation: slot {off:#x} of all {len(vtables)} vtables stored by '
                 'recovered constructors']
        b = const_of(base)
        if b is not None and idx is None:
            slot = (b + off) & 0xFFFFFFFF
            vals, unk = set(), []
            for st in by_addr.get(slot, []):
                v, u = value_set(st[4], st[1])
                vals |= v
                unk += [f'{st[0]:#x}: {x}' for x in u]
            v2, u2, n2 = callee_writes(slot)
            vals |= v2
            unk += u2
            boot = mem.word(slot)
            if boot:
                if is_func(boot):
                    vals.add(boot)
                else:
                    unk.append(f'booted value {boot:#x} is not a function entry')
            nw = len(by_addr.get(slot, [])) + n2
            return 'global slot', f'[{slot:#x}] ({nw} recovered writers)', vals, unk
        if b is not None and idx is not None:
            tb = (b + off) & 0xFFFFFFFF
            vals, unk = set(), []
            for key, sts in by_addr.items():
                if (isinstance(key, int) and tb <= key < tb + 0x100) or key == ('table', tb):
                    for st in sts:
                        v, u = value_set(st[4], st[1])
                        vals |= v
                        unk += [f'{st[0]:#x}: {x}' for x in u]
            for k in range(64):
                w = mem.word(tb + 4 * k)
                if is_func(w):
                    vals.add(w)
            return 'table', f'[{tb:#x}+{idx}*4]', vals, unk
        vals, unk = set(), []
        for st in by_off.get(off, []):
            v, u = value_set(st[4], st[1])
            vals |= {x for x in v if is_func(x)}
        return 'field', f'{expr(base)}+{off:#x}', vals, ['field-offset candidates: struct copies '
                                                         '(memcpy, ldm/stm of registers loaded from '
                                                         'memory) are not tracked']

    # ---- fixpoint over ISR reachability --------------------------------------------------------
    indirect_at = {x[0]: x for x in P.indirect}

    def reach(starts, extra):
        seen, work = set(), list(starts)
        while work:
            n = work.pop()
            if n in seen:
                continue
            seen.add(n)
            work.extend(P.succ.get(n, ()))
            work.extend(extra.get(n, ()))
        return seen

    extra = collections.defaultdict(set)
    site_info = {}
    roots_isr = set(handlers)
    for _ in range(20):
        r = reach(roots_isr, extra)
        sites = sorted(s for s in r if s in indirect_at)
        changed = False
        for s in sites:
            if s in site_info:
                continue
            x = indirect_at[s]
            site_func = x[1]
            auto = candidates(x[4])
            if s in pins:
                g = pins[s]
                kind, slot, cands, unk = 'pinned', f'{auto[1]} ({g["name"]})', {int(c, 16) for c in g['candidates']}, []
            else:
                kind, slot, cands, unk = auto
            cands = {c for c in cands if in_code(c & ~1)}
            site_info[s] = dict(kind=kind, slot=slot, cands=cands, unknown=unk, ins=x, auto_kind=auto[0],
                                auto_candidates=len(auto[2]))
            for c in cands:
                extra[s].add(c & ~1)
                if (c & ~1) not in P.funcs:
                    P.explore({c}, HEAP_VARS)
            changed = True
        if not changed:
            break
    r_all = reach(roots_isr, extra)

    # reverse reachability: which nodes can reach each allocator / deallocator entry or heap variable
    rev = collections.defaultdict(set)
    for n, ts in P.succ.items():
        for t in ts:
            rev[t].add(n)
    for n, ts in extra.items():
        for t in ts:
            rev[t].add(n)

    def back(targets):
        seen, work = set(), list(targets)
        while work:
            n = work.pop()
            if n in seen:
                continue
            seen.add(n)
            work.extend(rev.get(n, ()))
        return seen

    can = {name: back({a}) for a, name in list(ALLOC.items()) + list(FREE.items())}
    for v, name in HEAP_VARS.items():
        can[name] = back({n for n, lit in P.heap_touch.items() if lit == v})

    def hits_of(n):
        al = sorted(nm for nm in ALLOC.values() if n in can[nm])
        fr = sorted(nm for nm in FREE.values() if n in can[nm])
        lit = sorted(nm for nm in HEAP_VARS.values() if n in can[nm])
        return al, fr, lit

    def witness(start, goal_names):
        """shortest instruction path start -> any goal, shown as the function / indirect-edge steps"""
        goals = {a for a, nm in list(ALLOC.items()) + list(FREE.items()) if nm in goal_names}
        par, work = {start: None}, collections.deque([start])
        while work:
            n = work.popleft()
            if n in goals:
                path = []
                while n is not None:
                    path.append(n)
                    n = par[n]
                path.reverse()
                steps, last = [], None
                for q in path:
                    f = P.func_of.get(q, q)
                    if q in indirect_at:
                        steps.append(f'{q:#x}(indirect)')
                    if f != last:
                        steps.append(f'{f:#x}')
                        last = f
                return steps
            for t in list(P.succ.get(n, ())) + list(extra.get(n, ())):
                if t not in par:
                    par[t] = n
                    work.append(t)
        return None

    al_all = sorted(nm for nm in ALLOC.values() if any(h in can[nm] for h in handlers))
    fr_all = sorted(nm for nm in FREE.values() if any(h in can[nm] for h in handlers))
    lit_all = sorted(nm for nm in HEAP_VARS.values() if any(h in can[nm] for h in handlers))

    # per-handler and per-site results
    h_reach = {h: reach({h}, extra) for h in handlers}
    structural = {h: reach({h}, {}) for h in handlers}
    per_handler = {}
    for h in sorted(handlers):
        al, fr, lit = hits_of(h)
        sal = sorted(nm for a, nm in ALLOC.items() if a in structural[h])
        sfr = sorted(nm for a, nm in FREE.items() if a in structural[h])
        per_handler[hex(h)] = dict(
            vectors=handlers[h], instructions=len(h_reach[h]),
            indirect_sites=len([q for q in h_reach[h] if q in indirect_at]),
            first_level_sites=sorted(hex(q) for q in structural[h] if q in indirect_at),
            structural_instructions=len(structural[h]),
            structural_alloc=sal, structural_free=sfr,
            with_candidates_alloc=al, with_candidates_free=fr, heap_vars=lit,
            alloc_witness=witness(h, set(ALLOC.values())) if al else None,
            free_witness=witness(h, set(FREE.values())) if fr else None)
    def is_complete(si):
        return si['kind'] in ('const', 'pinned') or (si['kind'] in ('global slot', 'table', 'argument')
                                                     and not si['unknown'] and si['cands'])

    exact_extra = {q: extra[q] for q, si in site_info.items() if is_complete(si)}
    exact_memo = {}

    def exact_alloc(n):
        """allocator reachable over direct edges and exactly resolved indirect edges only"""
        if n not in exact_memo:
            r = reach({n}, exact_extra)
            exact_memo[n] = sorted(nm for a, nm in ALLOC.items() if a in r)
        return exact_memo[n]

    inv = []
    for s in sorted(site_info):
        si = site_info[s]
        x = si['ins']
        owners = sorted(h for h in handlers if s in h_reach[h])
        first_owners = sorted(h for h in handlers if s in structural[h])
        first = bool(first_owners)
        per_target = {}
        for c in sorted(si['cands']):
            al, fr, lit = hits_of(c & ~1)
            per_target[hex(c)] = dict(alloc=al, free=fr, heap_vars=lit,
                                      structural_alloc=sorted(nm for a, nm in ALLOC.items()
                                                              if a in reach({c & ~1}, {})) if first else None,
                                      alloc_witness=witness(c & ~1, set(ALLOC.values())) if al and first else None)
        any_alloc = any(v['alloc'] for v in per_target.values())
        any_free = any(v['free'] for v in per_target.values())
        complete = bool(is_complete(si))
        exact = sorted({nm for c in si['cands'] for nm in exact_alloc(c & ~1)}) if complete and any_alloc else []
        if complete and any_alloc and not exact:
            cls = 'PARTIALLY_RESOLVED'
            conf = ('exact target set; allocator reachable only through downstream over-approximate '
                    'indirect sites')
        elif complete:
            cls = 'RESOLVED_ALLOCATOR_REACHABLE' if any_alloc else 'RESOLVED_NO_ALLOCATOR_REACHABILITY'
            conf = {'const': 'high', 'pinned': 'manual static resolution (see manual_resolutions.json)'}.get(
                si['kind'], 'structural (all recovered writers)')
            if any_alloc:
                conf += f'; allocator reachable over exact edges: {", ".join(exact)}'
        elif not si['cands']:
            cls, conf = 'UNRESOLVED', 'none'
        else:
            cls = 'PARTIALLY_RESOLVED'
            conf = ('over-approximate candidate set; some candidates reach the allocator' if any_alloc
                    else 'over-approximate candidate set; no candidate reaches the allocator')
        if not (first or s in pins):
            inv.append(dict(site=hex(s), function=hex(x[1]), origin_kind=si['kind'], first_level=False,
                            pin_group=None, n_candidates=len(per_target),
                            n_candidates_reaching_alloc=sum(1 for v in per_target.values() if v['alloc']),
                            n_handlers=len(owners), exact_target_set=complete, classification=cls))
            continue
        inv.append(dict(site=hex(s), function=hex(x[1]), mechanism=f'{x[2]} {x[3]}', conditional=bool(x[5]),
                        origin=expr(x[4]), origin_kind=si['kind'], slot=si['slot'],
                        automatic_origin_kind=si['auto_kind'], automatic_candidates=si['auto_candidates'],
                        pin_group=pins[s]['name'] if s in pins else None,
                        handlers=[hex(h) for h in owners], first_level=first,
                        first_level_handlers=[hex(h) for h in first_owners],
                        first_level_vectors=sorted({v for h in first_owners for v in handlers[h]}),
                        vectors=sorted({v for h in owners for v in handlers[h]}),
                        candidates=per_target, unknown_writers=si['unknown'][:20],
                        exact_target_set=complete, classification=cls, confidence=conf,
                        reaches_dealloc=any_free))
    for h in handlers:
        per_handler[hex(h)]['exact_edges_alloc'] = exact_alloc(h)
    al, fr, lit = al_all, fr_all, lit_all
    summary = dict(
        vtor=hex(vtor), vectors=N_VECTORS, zero_vectors=zero, handlers=len(handlers),
        whole_program=dict(instructions=sum(1 for v in P.ins.values() if v), functions=len(P.funcs),
                           indirect_transfers=len(P.indirect), tbb_tbh_tables=len(P.tables),
                           unbounded=len(P.unbounded), stores=len(P.stores), calls=len(P.calls),
                           address_taken_code_pointers=len(P.consts), prologue_seeds=seeded),
        isr_reachable_instructions=len(r_all), isr_sites=len(site_info),
        isr_reaches=dict(alloc=al, free=fr, heap_vars=lit),
        classification=dict(collections.Counter(i['classification'] for i in inv)),
        handler_vectors={hex(h): v for h, v in sorted(handlers.items())},
        first_level_sites=sum(1 for i in inv if i['first_level']),
        first_level_classification=dict(collections.Counter(i['classification'] for i in inv if i['first_level'])),
        handlers_reaching_allocator_over_exact_edges=sorted(v for h in handlers if exact_alloc(h) for v in handlers[h]),
        handlers_reaching_allocator_with_candidates=sorted(
            v for h in handlers if any(h in can[nm] for nm in ALLOC.values()) for v in handlers[h]),
        unbounded=[(hex(x[0]), hex(x[1]), x[2]) for x in P.unbounded if x[0] in r_all],
        bad_decode_in_isr=[hex(b[0]) for b in P.bad if b[0] in r_all])
    json.dump(dict(summary=summary, handlers=per_handler, sites=inv), open(os.path.join(a.out, 'irq_inventory.json'), 'w'), indent=1)
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
