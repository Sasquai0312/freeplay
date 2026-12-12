#!/usr/bin/env python3
"""Generate a tiny synthetic Thumb blob that forces tbb sizing failure.

Research-only. Does not touch production verify.py.
Writes fixtures/neg_zero_entry.bin + fixtures/neg_zero_entry.meta.json
"""
from __future__ import annotations

import json
from pathlib import Path

# Thumb: nop; tbb [pc, r0]; table bytes 00 (forces end<=t0 under unsized heuristic)
# Encoding: 00 bf (nop) ; df e8 00 f0 (tbb [pc, r0]) ; 00 (entry)
BLOB = bytes.fromhex("00bfdfe800f000")
HERE = Path(__file__).resolve().parent.parent / "fixtures"


def main():
    HERE.mkdir(parents=True, exist_ok=True)
    (HERE / "neg_zero_entry.bin").write_bytes(BLOB)
    meta = {
        "base": "0x1000",
        "tbb": "0x1002",
        "expect_production": "tbb table could not be sized",
        "expect_experimental": "tbb table could not be sized",
        "note": "no cmp/cmp.w; first table byte 0x00",
    }
    (HERE / "neg_zero_entry.meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    print("wrote", HERE / "neg_zero_entry.bin")


if __name__ == "__main__":
    main()
