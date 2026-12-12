#!/usr/bin/env python3
"""Research-only: inject CFW_EXT_CFLAGS / selective -fno-jump-tables into a worktree build.py.

Does not modify the repository production tree. Applied only inside disposable G6D worktrees.
"""
from __future__ import annotations

import pathlib
import sys

HELPER = '''
def _ext_extra_cflags(src_path=None):
    """C2-S research: optional -fno-jump-tables via env (never production default)."""
    import fnmatch, os
    extra = []
    # Global extra flags (space-separated)
    for tok in os.environ.get("CFW_EXT_CFLAGS", "").split():
        if tok:
            extra.append(tok)
    # Selective: only matching source basenames at C→bitcode
    glob = os.environ.get("CFW_EXT_NOJUMP_GLOB", "")
    if glob and src_path and fnmatch.fnmatch(os.path.basename(src_path), glob):
        if "-fno-jump-tables" not in extra:
            extra.append("-fno-jump-tables")
    return extra


def _codegen_extra_cflags():
    import os
    extra = []
    for tok in os.environ.get("CFW_EXT_CFLAGS", "").split():
        if tok:
            extra.append(tok)
    if os.environ.get("CFW_EXT_NOJUMP_CODEGEN", "") in ("1", "true", "yes"):
        if "-fno-jump-tables" not in extra:
            extra.append("-fno-jump-tables")
    return extra

'''


def main():
    path = pathlib.Path(sys.argv[1])
    t = path.read_text()
    if "_ext_extra_cflags" in t:
        print("already injected")
        return
    # Insert helpers after CFLAGS block
    needle = "def h(x):"
    if needle not in t:
        raise SystemExit("cannot find def h(x)")
    t = t.replace(needle, HELPER + "\ndef h(x):", 1)

    # Per-file compile: add extras when building extension bitcode/objects
    # Match both patched forms: CFLAGS + inc + (['-emit-llvm'] if mode else [])
    old1 = "cmd = [cc] + img['cpu'] + CFLAGS + inc + (['-emit-llvm'] if mode else []) + ['-c', sp, '-o', op]"
    new1 = (
        "extra = _ext_extra_cflags(sp) if (mode and img['name'].endswith('_ext')) else []\n"
        "        cmd = [cc] + img['cpu'] + CFLAGS + extra + inc + (['-emit-llvm'] if mode else []) + ['-c', sp, '-o', op]"
    )
    if old1 not in t:
        raise SystemExit("cannot find emit-llvm compile line (codegen patch missing?)")
    t = t.replace(old1, new1, 1)

    # Final IR→object codegen line(s)
    old2 = "subprocess.run([cc] + img['cpu'] + CFLAGS + ['-c', merged, '-o', obj], check=True)"
    new2 = (
        "subprocess.run([cc] + img['cpu'] + CFLAGS + _codegen_extra_cflags() + "
        "['-c', merged, '-o', obj], check=True)"
    )
    if old2 not in t:
        raise SystemExit("cannot find ir_codegen final compile line")
    t = t.replace(old2, new2, 1)

    path.write_text(t)
    print("injected nojump hooks into", path)


if __name__ == "__main__":
    main()
