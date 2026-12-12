#!/usr/bin/env python3
"""Rebuild a transient .ppf from patch.json + stock (research only; shred after use)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path('/tmp/freeplay-g6d/cfw/tools')))
from ppf import PPF  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('patch_json')
    ap.add_argument('--stock', default='/agent/repos/freeplay/PlayPlus_v1.3.0.ppf')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    pkg = json.loads(Path(a.patch_json).read_text())
    stock = PPF(a.stock)
    if stock.sha256() != pkg['input_sha256']:
        raise SystemExit(f"stock sha mismatch: {stock.sha256()} != {pkg['input_sha256']}")
    patches = {int(addr, 16): bytes.fromhex(hx) for addr, hx in pkg['patches'].items()}
    out = stock.patched(patches)
    for apnd in pkg.get('appends', []):
        after = int(apnd['after'], 16)
        blobs = {int(addr, 16): bytes.fromhex(hx) for addr, hx in apnd['blobs'].items()}
        out = out.appended(after, blobs)
    if out.sha256() != pkg['output_sha256']:
        raise SystemExit(f"output sha mismatch: {out.sha256()} != {pkg['output_sha256']}")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    out.save(a.out)
    print(out.sha256(), a.out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
