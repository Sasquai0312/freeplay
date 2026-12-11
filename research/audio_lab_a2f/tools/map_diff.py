#!/usr/bin/env python3
"""Per-symbol size diff of two dry-link maps (dry_link_measure.py output).

Size of a symbol = distance to the next symbol in the same region (cave or extension), so
alignment padding and unnamed rodata that follow a function are charged to it. Totals therefore
add up to the region size exactly; nothing is double counted.

usage: map_diff.py BASE_DIR CAND_DIR [--min BYTES] [--json OUT]"""
import argparse
import json
import os

CAVE = (0x6018CA40, 0x60190A40)
EXT = (0x60190B00, 0x601A0B00)


def load(d):
    label = os.path.basename(os.path.normpath(d))
    rep = json.load(open(os.path.join(d, f'{label}_report.json')))
    syms = []
    for line in open(os.path.join(d, f'{label}_link.map')):
        f = line.split()
        if len(f) == 2 and f[0].startswith('0x'):
            syms.append((int(f[0], 16) & ~1, f[1]))
    out = {}
    for lo, hi, end in ((CAVE[0], CAVE[1], CAVE[0] + rep['cave']['size'] if 'size' in rep['cave'] else CAVE[1]),
                        (EXT[0], EXT[1], EXT[0] + rep['extension']['size'])):
        reg = sorted((a, n) for a, n in syms if lo <= a < hi)
        for k, (a, n) in enumerate(reg):
            nxt = reg[k + 1][0] if k + 1 < len(reg) else end
            key = n if n not in out else f'{n}@{a:#x}'
            out[key] = (nxt - a, 'ext' if lo == EXT[0] else 'cave')
    return rep, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('base')
    ap.add_argument('cand')
    ap.add_argument('--min', type=int, default=1)
    ap.add_argument('--json')
    a = ap.parse_args()
    rb, b = load(a.base)
    rc, c = load(a.cand)
    rows = []
    for n in sorted(set(b) | set(c)):
        sb, sc = b.get(n, (0, ''))[0], c.get(n, (0, ''))[0]
        if sb != sc:
            rows.append((sc - sb, n, sb, sc, (c.get(n) or b.get(n))[1]))
    rows.sort(key=lambda r: (-abs(r[0]), r[1]))
    eb, ec = rb['extension']['size'], rc['extension']['size']
    print(f'extension {eb} -> {ec} ({ec - eb:+d} B); budget {rb["extension"]["feature_budget"]} -> '
          f'{rc["extension"]["feature_budget"]}; cave {rb["cave"]["size"]} -> {rc["cave"]["size"]}')
    print(f'{"delta":>6} {"base":>6} {"cand":>6} region symbol')
    tot = {'ext': 0, 'cave': 0}
    for d, n, sb, sc, reg in rows:
        tot[reg] += d
        if abs(d) >= a.min:
            print(f'{d:+6d} {sb:6d} {sc:6d} {reg:5} {n}')
    print(f'sum of symbol deltas: ext {tot["ext"]:+d}, cave {tot["cave"]:+d}')
    if a.json:
        json.dump({'base': a.base, 'cand': a.cand, 'ext_base': eb, 'ext_cand': ec,
                   'rows': [dict(delta=d, symbol=n, base=sb, cand=sc, region=reg) for d, n, sb, sc, reg in rows]},
                  open(a.json, 'w'), indent=1)


if __name__ == '__main__':
    main()
