#!/usr/bin/env python3
"""A2F §12: dry-link configurations F0..F6 on three extension code-generation bases and write
results/configs.json + results/configs.txt. Every number is a production-linker (cfw/tools/link.py)
measurement; no .ppf is written.

  F0 frozen G6D                         tree G6D
  F1 optimised G6D (codegen only)       tree G6D, base irmerge / irint
  F2 F1 + S1 rhythm engine + memset     + al_rhythm.c, genesis_audio.c (memset); GC roots alr_*
  F3 F2 + Route A session, cooperative  + GC roots genesis_audio_{get,begin,step,cancel}
  F4 F3 + minimum UI (Audio lab)        tree A2F-Genesis, -DGA_NO_PRECHECK -DGA_NO_PREVIEW
  F5 F4 + preview / Apply integration   tree A2F-Genesis, -DGA_NO_PRECHECK
  F6 F5 + allocation-safety pre-check   tree A2F-Genesis

usage: measure_configs.py --g6d TREE --a2f TREE [--out DIR]"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
A2F = os.path.dirname(HERE)
VARIANT = os.path.join(HERE, 'dry_link_variant.py')
MAPDIFF = os.path.join(HERE, 'map_diff.py')
BASES = {'plain': [], 'irmerge': ['--ir-merge'], 'irint': ['--ir-internalize']}


def configs(g6d, a2f):
    eng = os.path.join(a2f, 'genesis', 'engine', 'al_rhythm.c')
    ses = os.path.join(a2f, 'cfw', 'src', 'genesis_audio.c')
    inc = ['--extra-inc', os.path.join(a2f, 'cfw', 'src'), '--extra-inc', os.path.join(a2f, 'genesis', 'include'),
           '--extra-inc', os.path.join(a2f, 'cfw', 'src', 'sys')]
    core = ['--extra-src', eng, '--extra-src', ses] + inc + \
           sum((['--gc-keep', k] for k in ('alr_config_defaults', 'alr_init', 'alr_process')), [])
    sess = sum((['--gc-keep', k] for k in ('genesis_audio_get', 'genesis_audio_begin', 'genesis_audio_step',
                                            'genesis_audio_cancel')), [])
    return [
        ('F0', g6d, [], []),
        ('F2', g6d, ['--cflag', '-DGA_NO_PRECHECK'], core),
        ('F3', g6d, ['--cflag', '-DGA_NO_PRECHECK'], core + sess),
        ('F4', a2f, ['--cflag', '-DGA_NO_PRECHECK', '--cflag', '-DGA_NO_PREVIEW'], []),
        ('F5', a2f, ['--cflag', '-DGA_NO_PRECHECK'], []),
        ('F6', a2f, [], []),
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--g6d', required=True)
    ap.add_argument('--a2f', required=True)
    ap.add_argument('--out', default='/tmp/a2f-configs')
    ap.add_argument('--results', default=os.path.join(A2F, 'results'))
    a = ap.parse_args()
    rows = {}
    for base, bflags in BASES.items():
        for name, tree, flags, extra in configs(a.g6d, a.a2f):
            label = f'{name}_{base}'
            d = os.path.join(a.out, label)
            r = subprocess.run([sys.executable, VARIANT] + bflags + flags + ['--', '--tree', tree, '--out', d,
                                                                            '--label', label] + extra,
                               capture_output=True, text=True)
            if r.returncode:
                print(r.stdout[-2000:], r.stderr[-2000:])
                raise SystemExit(f'{label} failed')
            rep = json.load(open(os.path.join(d, f'{label}_report.json')))
            e = rep['extension']
            rows[label] = {'config': name, 'codegen': base, 'ext': e['size'], 'free': e['free'],
                           'reserve': e['reserve'], 'budget': e['feature_budget'], 'cave': rep['cave']['size'],
                           'ext_sha256': e['sha256'], 'writable_sections': rep['writable_sections']}
            und = subprocess.run(['llvm-nm', '-u'] + [os.path.join(d, f) for f in os.listdir(d)
                                                      if f.endswith('.o') and ('genesis_audio' in f or 'al_rhythm' in f)],
                                 capture_output=True, text=True).stdout.split()
            rows[label]['new_object_undefined'] = sorted({u for u in und if u != 'U' and not u.endswith(':')})
    f0 = rows['F0_plain']['ext']
    lines = [f'{"config":10} {"ext B":>6} {"vs F0":>6} {"free":>5} {"budget":>7}  cave']
    for k, v in rows.items():
        v['delta_vs_F0_plain'] = v['ext'] - f0
        lines.append(f'{k:10} {v["ext"]:6d} {v["ext"] - f0:+6d} {v["free"]:5d} {v["budget"]:+7d}  {v["cave"]}')
    os.makedirs(a.results, exist_ok=True)
    json.dump(rows, open(os.path.join(a.results, 'configs.json'), 'w'), indent=1)
    open(os.path.join(a.results, 'configs.txt'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    for base in BASES:
        for x, y in (('F0', 'F2'), ('F2', 'F3'), ('F3', 'F4'), ('F4', 'F5'), ('F5', 'F6'), ('F0', 'F6')):
            out = subprocess.run([sys.executable, MAPDIFF, os.path.join(a.out, f'{x}_{base}'),
                                  os.path.join(a.out, f'{y}_{base}')], capture_output=True, text=True).stdout
            open(os.path.join(a.results, f'mapdiff_{x}_{y}_{base}.txt'), 'w').write(out)


if __name__ == '__main__':
    main()
