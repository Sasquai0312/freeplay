#!/usr/bin/env python3
"""Count tbb/tbh in extension text of a C2-S build OUTDIR (uses patch.json + stock; no retained ppf)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from capstone import CS_ARCH_ARM, CS_MODE_MCLASS, CS_MODE_THUMB, Cs


def main():
    out = Path(sys.argv[1])
    pkg_path = out / "PlayPlus_FreePlay_01.patch.json"
    stock = Path("/agent/repos/freeplay/PlayPlus_v1.3.0.ppf")
    if not pkg_path.exists():
        print("tbb_count n/a (no patch.json)")
        return 0
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "cfw" / "tools"))
    # Prefer tools from a G6D-adjacent tree if present next to OUT
    for cand in [out.parent.parent / "cfw" / "tools", Path("/tmp/c2s-repo/cfw/tools")]:
        if (cand / "ppf.py").exists():
            sys.path.insert(0, str(cand))
            break
    from ppf import PPF  # noqa: WPS433

    pkg = json.loads(pkg_path.read_text())
    img = PPF(str(stock)).patched({int(a, 16): bytes.fromhex(h) for a, h in pkg["patches"].items()})
    for ap in pkg.get("appends", []):
        img = img.appended(
            int(ap["after"], 16),
            {int(a, 16): bytes.fromhex(h) for a, h in ap["blobs"].items()},
        )

    # Extension span from report or default
    lo, hi = 0x60190B00, None
    md = next(out.glob("PlayPlus_FreePlay_01.md"), None)
    if md:
        import re

        m = re.search(r"0x60190b00\.\.0x([0-9a-f]+)", md.read_text())
        if m:
            hi = int(m.group(1), 16)
    if hi is None:
        hi = lo + 70000

    md_cs = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    sites = []
    # Linear decode skipping nothing sophisticated — good enough for counting
    a = lo
    data = img.read(lo, hi - lo)
    # Use verify.sweep for accuracy if available
    try:
        import verify as V

        def rd(addr, n):
            return img.read(addr, n)

        # Sweep only .text sections from map if present
        mp = out / "link.map"
        if mp.exists():
            _, sections = V.read_map(str(mp))
            ranges = [(a0, a0 + n) for a0, n, name in sections if name.startswith(".text") and a0 >= lo]
        else:
            ranges = [(lo, hi)]
        for a0, a1 in ranges:
            _, _, errs = V.sweep(rd, a0, a1)
            # recount by disasm
            pass
        for a0, a1 in ranges:
            blob = img.read(a0, a1 - a0)
            for i in md_cs.disasm(blob, a0):
                if i.mnemonic in ("tbb", "tbh"):
                    sites.append(i.address)
    except Exception as e:
        print(f"tbb_count_error {e!r}")
        return 0

    print(f"tbb_tbh_count {len(sites)}")
    if sites:
        print("tbb_sites " + ",".join(f"{x:#x}" for x in sites[:32]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
