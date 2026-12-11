#!/usr/bin/env python3
"""A2G: SHA-256 of every build input and output of one a2g_build.sh run, plus the extension region.

usage: artifact_hashes.py WORKTREE OUTDIR  (prints JSON)"""
import glob
import hashlib
import json
import os
import re
import sys


def sha(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    wt, out = sys.argv[1], sys.argv[2]
    sys.path.insert(0, os.path.join(wt, 'cfw', 'tools'))
    from ppf import PPF
    tj = os.path.join(wt, 'cfw', 'targets', 'playplus-1.3.0', 'target.json')
    t = json.load(open(tj))
    tdir = os.path.dirname(tj)
    inputs = {}
    for img in t['images']:
        srcs = list(img.get('sources', [])) + list((img.get('ext') or {}).get('sources', []))
        for s in srcs:
            p = os.path.normpath(os.path.join(tdir, s))
            inputs[os.path.relpath(p, wt)] = sha(p)
    for p in sorted(glob.glob(os.path.join(wt, 'cfw', 'src', '**', '*.h'), recursive=True) +
                    glob.glob(os.path.join(wt, 'genesis', 'include', '*.h'))):
        inputs[os.path.relpath(p, wt)] = sha(p)
    for p in ('cfw/tools/build.py', 'cfw/tools/link.py', 'cfw/tools/verify.py', 'cfw/tools/ppf.py',
              'cfw/targets/playplus-1.3.0/target.json', 'cfw/targets/playplus-1.3.0/symbols.ld'):
        inputs[p] = sha(os.path.join(wt, p))
    inter = {os.path.basename(p): sha(p) for p in sorted(glob.glob(os.path.join(out, '*.o')) +
                                                          glob.glob(os.path.join(out, '*.bc')))}
    res = dict(inputs=inputs, intermediates=inter)
    md = os.path.join(out, t['output'][:-4] + '.md')
    ppf = os.path.join(out, t['output'])
    if os.path.exists(ppf) and os.path.exists(md):
        m = re.search(r'Inserted \| \d+ new data records at `(0x[0-9a-f]+)\.\.(0x[0-9a-f]+)`', open(md).read())
        lo, hi = int(m.group(1), 16), int(m.group(2), 16)
        ext = PPF(ppf).read(lo, hi - lo)
        res.update(ppf_sha256=sha(ppf), cave_bin_sha256=sha(os.path.join(out, 'rt1062.bin')),
                   ext_base=hex(lo), ext_size=hi - lo, ext_sha256=hashlib.sha256(ext).hexdigest(),
                   budget_vs_reserve=65536 - 2048 - (hi - lo))
    print(json.dumps(res, indent=1, sort_keys=True))


if __name__ == '__main__':
    main()
