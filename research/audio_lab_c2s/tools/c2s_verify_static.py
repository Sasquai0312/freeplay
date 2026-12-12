#!/usr/bin/env python3
"""Run production verify.check_code on a C2-S OUTDIR without Unicorn/emu_slice.

Reconstructs the image from patch.json + stock. Production verify.py is imported
unchanged; this wrapper only skips the emu_slice stage that hangs in this environment.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def main():
    if len(sys.argv) < 3:
        print("usage: c2s_verify_static.py OUTDIR WORKTREE_WITH_TARGET")
        return 2
    out = Path(sys.argv[1])
    wt = Path(sys.argv[2])
    tools = wt / "cfw" / "tools"
    sys.path.insert(0, str(tools))
    import verify as V
    from ppf import PPF

    pkg = json.loads((out / "PlayPlus_FreePlay_01.patch.json").read_text())
    stock = PPF(str(Path("/agent/repos/freeplay/PlayPlus_v1.3.0.ppf")))
    img = stock.patched({int(a, 16): bytes.fromhex(h) for a, h in pkg["patches"].items()})
    for ap in pkg.get("appends", []):
        img = img.appended(
            int(ap["after"], 16),
            {int(a, 16): bytes.fromhex(h) for a, h in ap["blobs"].items()},
        )

    tdir = wt / "cfw" / "targets" / "playplus-1.3.0"
    t = json.loads((tdir / "target.json").read_text())
    image = t["images"][0]
    mp = out / ("link.map" if len(t["images"]) == 1 else f"link_{image['name']}.map")
    cfw_syms, sections = V.read_map(str(mp))
    fw = {}
    for s in image["symbols"]:
        fw.update(V.load_symbols(str(tdir / s)))
    rd = lambda a, n: img.read(a, n)  # noqa: E731
    ranges = [(a, a + n, "text" if name.startswith(".text") else "rodata") for a, n, name in sections]
    ram = (V.h(image["ram"][0]), V.h(image["ram"][1])) if image.get("ram") else (0, 0)
    lines = []
    errs = V.check_code(rd, ranges, cfw_syms, fw, ram, lines)
    tbb = [e for e in errs if "tbb" in e or "tbh" in e]
    print(f"check_code_errors {len(errs)}")
    print(f"tbb_related_errors {len(tbb)}")
    for e in errs[:40]:
        print("ERR", e)
    for e in tbb:
        print("TBB", e)
    # Also note verify.py identity
    print("verify_py", V.__file__)
    print("verify_py_sha256", __import__("hashlib").sha256(Path(V.__file__).read_bytes()).hexdigest())
    return 0 if not errs else 1


if __name__ == "__main__":
    raise SystemExit(main())
