#!/usr/bin/env python3
"""Codegen variants of the production dry link (S3 / F1 candidates). Wraps
research/audio_lab_a2d/tools/dry_link_measure.py, which compiles the tree's sources with the
production CFLAGS and links with cfw/tools/link.py. No .ppf is produced.

  --cflag X        append X to the production CFLAGS (repeatable)
  --unity          compile the extension sources as one translation unit (#include of each file)
  --unity-cave     same for the cave sources
  --ir-merge       compile each extension source to LLVM IR with the production flags, merge the
                   modules with llvm-link (clashing statics are renamed, not merged), then optimise
                   and generate code once with the same flags (whole-extension optimisation; no
                   source change). --ir-internalize also internalises every non-entry symbol.

usage: dry_link_variant.py [--cflag ..] [--unity] [--unity-cave] -- <dry_link_measure args>"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'research', 'audio_lab_a2d', 'tools'))
import dry_link_measure as m  # noqa: E402


def main():
    argv = sys.argv[1:]
    split = argv.index('--') if '--' in argv else len(argv)
    own, rest = argv[:split], argv[split + 1:]
    flags, unity = [], set()
    i = 0
    while i < len(own):
        if own[i] == '--cflag':
            flags.append(own[i + 1])
            i += 2
        elif own[i] == '--unity':
            unity.add('ext')
            i += 1
        elif own[i] == '--unity-cave':
            unity.add('cave')
            i += 1
        elif own[i] == '--ir-merge':
            unity.add('ir')
            i += 1
        elif own[i] == '--ir-internalize':
            unity.update(('ir', 'int'))
            i += 1
        else:
            raise SystemExit(f'unknown option {own[i]}')
    m.CFLAGS.extend(flags)
    orig = m.compile_list

    def compile_list(cc, cpu, includes, srcs, out_dir, tag):
        if 'ir' in unity and tag.endswith('_ext'):
            import subprocess
            bcs = []
            for s in srcs:
                bc = os.path.join(out_dir, f'{tag}_{os.path.splitext(os.path.basename(s))[0]}.bc')
                subprocess.run([cc] + cpu + m.CFLAGS + includes + ['-emit-llvm', '-c', s, '-o', bc], check=True)
                bcs.append(bc)
            merged = os.path.join(out_dir, f'{tag}_merged.bc')
            subprocess.run(['llvm-link'] + bcs + ['-o', merged], check=True)
            if 'int' in unity:
                keep = set(preserve)
                # compiler runtime entries are only referenced after code generation
                defined = subprocess.run(['llvm-nm', '--defined-only', merged], capture_output=True, text=True).stdout
                keep.update(ln.split()[-1] for ln in defined.splitlines()
                            if ln.split()[-1].startswith('__aeabi') or ln.split()[-1] in ('memcpy', 'memset', 'memmove'))
                for f in os.listdir(out_dir):
                    if f.startswith(tag.replace('_ext', '_cave')) and f.endswith('.o'):
                        nm = subprocess.run(['llvm-nm', '-u', os.path.join(out_dir, f)], capture_output=True,
                                            text=True).stdout.split()
                        keep.update(x for x in nm if x != 'U')
                inter = os.path.join(out_dir, f'{tag}_internal.bc')
                subprocess.run(['opt', '-passes=internalize,globaldce',
                                '-internalize-public-api-list=' + ','.join(sorted(keep)), merged, '-o', inter],
                               check=True)
                open(os.path.join(out_dir, f'{tag}_preserved.txt'), 'w').write('\n'.join(sorted(keep)) + '\n')
                merged = inter
            return [m.compile_one(cc, cpu, [], merged, os.path.join(out_dir, f'{tag}_merged.o'))]
        if tag.rsplit('_', 1)[-1] not in unity:
            return orig(cc, cpu, includes, srcs, out_dir, tag)
        u = os.path.join(out_dir, f'{tag}_unity.c')
        with open(u, 'w') as f:
            for s in srcs:
                f.write(f'#include "{s}"\n')
        return [m.compile_one(cc, cpu, includes, u, os.path.join(out_dir, f'{tag}_unity.o'))]

    import json
    tree = rest[rest.index('--tree') + 1]
    img = json.load(open(os.path.join(tree, 'cfw', 'targets', 'playplus-1.3.0', 'target.json')))['images'][0]
    preserve = set(img.get('entry_points', [])) | set(img.get('gc_keep', [])) | set(img.get('gc_keep_diag', []))
    preserve |= {h['symbol'] for h in img.get('hooks', []) if 'symbol' in h}
    m.compile_list = compile_list
    sys.argv = [sys.argv[0]] + rest
    m.main()


if __name__ == '__main__':
    main()
