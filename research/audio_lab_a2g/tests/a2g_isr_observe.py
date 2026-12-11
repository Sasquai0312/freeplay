#!/usr/bin/env python3
"""A2G §7/§8 supporting evidence only: forced invocation of every installed exception handler on the
booted virtual Play+, with code hooks on the native allocator / deallocator entries and on the
first-level interrupt indirect sites (records the observed target of each site that executes).

The virtual device models peripheral status registers only as far as the boot and UI paths need, so
most handlers take their "nothing pending" path. An observation that a handler did not allocate is NOT
a proof (see INTERRUPT_CALL_TARGET_INVENTORY.md); this run only shows which paths the emulator can
exercise and that no exercised path reached the allocator. Each vector runs on a freshly loaded
snapshot, so handlers cannot disturb one another. Also forces one audio render through the registered
DMA completion callback (ITCM 0x13a81) and through the render hook (0x600ad379).

usage: a2g_isr_observe.py PPF SNAP INVENTORY_JSON --out DIR [--g6d TREE]"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import irq_inventory as inv  # noqa: E402

ALLOC_FREE = {**inv.ALLOC, **inv.FREE}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ppf')
    ap.add_argument('snap')
    ap.add_argument('inventory')
    ap.add_argument('--out', required=True)
    ap.add_argument('--g6d', default='/tmp/freeplay-g6d')
    a = ap.parse_args()
    data = json.load(open(a.inventory))
    first = {int(x['site'], 16): x for x in data['sites'] if x['first_level']}
    vectors = sorted({v for h in data['summary']['handler_vectors'].values() for v in h})

    import unicorn
    from unicorn import arm_const as A

    def instrumented():
        d = inv.load_device(a.ppf, a.snap, a.g6d)
        mu = d.vp.mu
        log = dict(alloc=[], sites={}, insns=0)
        for addr, name in ALLOC_FREE.items():
            mu.hook_add(unicorn.UC_HOOK_CODE, lambda m, ad, sz, u, n=name: log['alloc'].append(n),
                        begin=addr, end=addr)
        for site, x in first.items():
            reg = x['mechanism'].split()[-1]
            rid = getattr(A, 'UC_ARM_REG_' + {'sb': 'R9', 'sl': 'R10', 'fp': 'R11', 'ip': 'R12'}.get(reg, reg).upper())

            def hit(m, ad, sz, u, s=site, r=rid):
                log['sites'].setdefault(hex(s), set()).add(hex(m.reg_read(r)))
            mu.hook_add(unicorn.UC_HOOK_CODE, hit, begin=site, end=site)
        return d, log

    rows = []
    for v in vectors:
        d, log = instrumented()
        try:
            ok = d.vp.call_isr(v, max_insns=2_000_000)
            err = None
        except Exception as e:  # unmapped access etc.: recorded, not hidden
            ok, err = False, str(e)
        rows.append(dict(vector=v, returned=ok, error=err or d.vp.stopped, allocator_entries=log['alloc'],
                         observed_sites={k: sorted(s) for k, s in log['sites'].items()}))

    forced = []
    for label, fn in (('DMA completion callback 0x13a81 (handle 0x20006b48)', 0x13A81),
                      ('render hook 0x600ad379', 0x600AD379)):
        d, log = instrumented()
        if fn == 0x13A81:
            args = (0x20006B48, 0, 1, 1)  # handle, userData, transferDone, tcds
        else:
            args = (0x20280000, 0x20280400)  # two scratch 0x400-byte buffers (throwaway snapshot)
        try:
            d.vp.call_fn(fn, *args, max_insns=50_000_000)
            err = d.vp.stopped
        except Exception as e:
            err = str(e)
        forced.append(dict(what=label, error=err, allocator_entries=log['alloc'],
                           observed_sites={k: sorted(s) for k, s in log['sites'].items()}))

    os.makedirs(a.out, exist_ok=True)
    res = dict(kind='emulator observation (supporting only; not a proof of absence)',
               vectors=len(rows), returned=sum(r['returned'] for r in rows),
               vectors_reaching_allocator=[r['vector'] for r in rows if r['allocator_entries']],
               vectors_executing_first_level_sites=sorted({r['vector'] for r in rows if r['observed_sites']}),
               per_vector=rows, forced=forced)
    json.dump(res, open(os.path.join(a.out, 'isr_observation.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != 'per_vector'}, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
