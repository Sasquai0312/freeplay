#!/usr/bin/env python3
"""Link the A2E emulator-only harness (research/audio_lab_a2e/src/a2e_harness.c, unchanged) with
the A2F S1 rhythm engine instead of the frozen one, and without any 64-bit compiler helper.
Same production linker, flags and emulator-only address as A2E's link_harness.py.

usage: link_harness_s1.py --tree G6D_TREE --out DIR [--base 0x60800000]"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
A2F = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(A2F, '..', '..'))
A2C = os.path.join(ROOT, 'research', 'audio_lab_a2c')
A2D = os.path.join(ROOT, 'research', 'audio_lab_a2d')
A2E = os.path.join(ROOT, 'research', 'audio_lab_a2e')
sys.path.insert(0, os.path.join(A2D, 'tools'))
from dry_link_measure import CFLAGS  # noqa: E402

ENTRY = ['a2e_new', 'a2e_bind_pool', 'a2e_step', 'a2e_invalidate', 'a2e_cancel', 'a2e_phase', 'a2e_layout']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tree', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--base', default='0x60800000')
    a = ap.parse_args()
    tree = os.path.abspath(a.tree)
    sys.path.insert(0, os.path.join(tree, 'cfw', 'tools'))
    from link import Linker, load_symbols
    tdir = os.path.join(tree, 'cfw', 'targets', 'playplus-1.3.0')
    img = json.load(open(os.path.join(tdir, 'target.json')))['images'][0]
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    inc = [f'-I{os.path.join(tree, "cfw", "src")}', f'-I{tdir}', f'-I{os.path.join(A2D, "thumb_sys")}',
           f'-I{os.path.join(A2C, "include")}', f'-I{os.path.join(A2D, "src")}']
    srcs = [os.path.join(A2E, 'src', 'a2e_harness.c'), os.path.join(A2F, 'src', 'al_rhythm_s1.c'),
            os.path.join(A2D, 'src', 'a2d_acq_min.c'), os.path.join(A2D, 'src', 'a2d_session.c'),
            os.path.join(A2D, 'src', 'a2d_string.c'), os.path.join(tree, 'cfw', 'src', 'genesis_aeabi.c')]
    objs = []
    for s in srcs:
        o = os.path.join(out, 'h_' + os.path.splitext(os.path.basename(s))[0] + '.o')
        subprocess.run(['clang'] + img['cpu'] + CFLAGS + inc + ['-c', s, '-o', o], check=True)
        objs.append(o)
    syms = {}
    for s in img['symbols']:
        syms.update(load_symbols(os.path.join(tdir, s)))
    base = int(a.base, 0)
    lk = Linker(base, syms, base + 0x10000, {}, None, gc=True, gc_keep=set(ENTRY))
    for o in objs:
        lk.add(o)
    code = lk.link()
    open(os.path.join(out, 'harness.bin'), 'wb').write(code)
    m = {n: v for n, v in lk.symbols.items() if n.startswith(('a2e_', 'a2d_', 'alr_', '__aeabi')) or n == 'fw_operator_new'}
    helpers = sorted(n for n in lk.symbols if n.startswith('__aeabi_ul'))
    json.dump({'base': base, 'size': len(code), 'symbols': m, 'uldiv_helpers_linked': helpers,
               'sections': [[ad, sz, os.path.basename(p), nm] for ad, sz, p, nm in lk.sections]},
              open(os.path.join(out, 'harness.json'), 'w'), indent=1)
    print(f'S1 harness: {len(code)} bytes at {base:#x}; 64-bit helpers linked: {helpers or "none"}')


if __name__ == '__main__':
    main()
