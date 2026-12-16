#!/usr/bin/env python3
"""Generate rebuild/export/functions.tsv stub from a link.map.

Used only by cfw/vdev/boot.fnnames() for stage progress labels.
Not a Ghidra-verified native symbol export. vdev_mod resolves symbols
from link.map via link_symbol(), not from this stub.
"""
from __future__ import annotations

import argparse
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--map', required=True)
    ap.add_argument('--out', default='rebuild/export/functions.tsv')
    a = ap.parse_args()
    rows = [
        'Location\tLength\tAlignment\tNamespace\tSourceType\tName',
        '0x60000000\t1\t1\tGlobal\tstub\t_stub_base',
    ]
    seen = set()
    for line in open(a.map):
        parts = line.split()
        if len(parts) == 2 and parts[0].startswith('0x') and not parts[1].startswith('.'):
            if parts[1] in seen:
                continue
            seen.add(parts[1])
            addr = int(parts[0], 16) & ~1
            rows.append(f'0x{addr:08x}\t1\t1\tGlobal\tstub\t{parts[1]}')
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text('\n'.join(rows) + '\n')
    print('wrote', out, 'symbols', len(rows) - 1)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
