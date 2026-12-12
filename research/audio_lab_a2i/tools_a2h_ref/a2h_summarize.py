#!/usr/bin/env python3
"""Summarise an a2h_native_apply_vdev.py output directory as Markdown tables.

usage: a2h_summarize.py OUT_DIR > summary.md"""
import json
import os
import sys


def fmt_step(s):
    on, note, vel, dur, chord = s
    return '·' if not on else f'{note}/{vel}/{dur}' + (f'/c{chord}' if chord not in (0, 128) else '')


def main():
    out = sys.argv[1]
    top = json.load(open(os.path.join(out, 'a2h_native_apply.json')))
    print(f"Image `{top['ppf_sha256'][:8]}…`, tempo {top['tempo']}, fixture slots {top['slots']}\n")
    print(f"**{top['passed']}/{top['total']} checks passed.**\n")
    by_case = {}
    for c in top['checks']:
        by_case.setdefault(c['case'], []).append(c)
    print('| Case | Checks | Failed |\n|---|---|---|')
    for name, cs in by_case.items():
        bad = [c['name'] for c in cs if not c['ok']]
        print(f"| `{name}` | {sum(c['ok'] for c in cs)}/{len(cs)} | {'; '.join(bad) if bad else '—'} |")
    obs = top.get('observations', [])
    if obs:
        print('\n## Observations\n')
        for o in obs:
            print(f"- `{o['case']}`: {o['name']}: `{json.dumps(o['detail'], default=str)[:600]}`")
    print('\n## Native Apply calls, edit labels and allocations per case\n')
    print('| Case | Apply calls (track, step0, n, policy, fail_at) | Edit labels | `_malloc_r` (size, IPSR) | '
          'Extension `operator new` | Interrupt-word writes |\n|---|---|---|---|---|---|')
    for name in by_case:
        p = os.path.join(out, f'case_{name}.json')
        if not os.path.exists(p):
            continue
        r = json.load(open(p))
        ap = '; '.join(f"({e['track']},{e['step0']},{e['n']},{e['policy']},{e['fail_at']})"
                       for e in r.get('apply_entries', [])) or '—'
        lab = ', '.join(f'{a}:{b}' for a, b in r.get('edit_labels', [])) or '—'
        al = ', '.join(f'{s}/{i}' for s, i in r.get('allocations', [])) or '—'
        nw = ', '.join(f'{x[0]}/{x[1]}/{x[2]}' for x in r.get('extension_operator_new', [])) or '—'
        iw = len(r.get('irq_watch', {}).get('writes', []))
        print(f'| `{name}` | {ap} | {lab} | {al} | {nw} | {iw} |')
    print('\n## Readback grids (on/note/velocity/duration; · = off)\n')
    for name in by_case:
        p = os.path.join(out, f'case_{name}.json')
        if not os.path.exists(p):
            continue
        r = json.load(open(p))
        if not all(isinstance(r.get(k), list) for k in ('before', 'after')):
            continue
        n = len(r['after'])
        print(f"### `{name}`: {r.get('fixture')} → {n} steps, policy {r.get('policy')}, region {r.get('region')}, "
              f"{len(r.get('events', []))} events, mismatches vs oracle: {len(r.get('mismatches', []))}\n")
        print('| Step | ' + ' | '.join(str(i) for i in range(min(n, 16))) + ' |')
        print('|---|' + '---|' * min(n, 16))
        for base in range(0, n, 16):
            for label, key in (('before', 'before'), ('after', 'after'), ('oracle', 'oracle')):
                if not isinstance(r.get(key), list):
                    continue
                row = r[key][base:base + 16]
                cells = [fmt_step(s) if s is not None and None not in s else '?' for s in row]
                print(f'| {label} {base}–{base + len(row) - 1} | ' + ' | '.join(cells) + ' |')
        print()


if __name__ == '__main__':
    main()
