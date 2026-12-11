#!/usr/bin/env python3
"""Render the first-level interrupt indirect-call sites of results/irq/irq_inventory.json as a
Markdown table (one row per site), for INTERRUPT_CALL_TARGET_INVENTORY.md.

usage: irq_first_level_table.py INVENTORY_JSON [MANUAL_RESOLUTIONS_JSON] > table.md"""
import json
import sys


def vec_ranges(v):
    v = sorted(set(v))
    out, i = [], 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[j + 1] == v[j] + 1:
            j += 1
        out.append(str(v[i]) if i == j else f'{v[i]}-{v[j]}')
        i = j + 1
    return ', '.join(out)


def main():
    inv = json.load(open(sys.argv[1]))
    pins = {}
    if len(sys.argv) > 2:
        for g in json.load(open(sys.argv[2]))['groups']:
            for s in g['sites']:
                pins[s] = g
    rows = [s for s in inv['sites'] if s.get('first_level')]
    rows.sort(key=lambda s: (min(s.get('first_level_vectors') or [999]), int(s['site'], 16)))
    print('| Vectors | Site | Function | Mechanism | Origin | Targets | Allocator / deallocator reach '
          '| Classification | Evidence | Confidence |')
    print('|---|---|---|---|---|---|---|---|---|---|')
    for s in rows:
        cands = s.get('candidates') or {}
        tg = ', '.join(f'`{c}`' for c in cands) if cands else '∅ (never written non-NULL)'
        if s.get('origin_kind') != 'pinned' and len(cands) > 4:
            tg = f'{len(cands)} over-approximate candidates'
        reach_a = sorted({x for c in cands.values() for x in c.get('alloc', [])})
        reach_f = sorted({x for c in cands.values() for x in c.get('free', [])})
        exact_a = sorted({x for c in cands.values() for x in c.get('structural_alloc', [])})
        if not reach_a and not reach_f:
            reach = 'none (with candidates)'
        else:
            reach = (f"over direct calls from a target: {'none' if not exact_a else ', '.join(exact_a)}; with "
                     f"downstream candidates: {len(reach_a)} alloc / {len(reach_f)} free entries")
        g = pins.get(s['site'])
        if g:
            ev = f"manual: {g['name']}"
            conf = 'high (static, whole-image sweep)' if not g.get('residual', '').startswith(
                ('A struct', 'Later', 'Inlined', '0x600ad379')) else 'high; residual noted'
        else:
            ev = f"automatic ({s.get('origin_kind')})"
            conf = 'medium' if s['classification'].startswith('RESOLVED') else 'low'
        print(f"| {vec_ranges(s.get('first_level_vectors') or [])} | `{s['site']}` | `{s['function']}` "
              f"| `{s.get('mechanism', '')}` | `{s.get('origin', '')}` | {tg} | {reach} | "
              f"`{s['classification']}` | {ev} | {conf} |")


if __name__ == '__main__':
    main()
