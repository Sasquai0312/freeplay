#!/usr/bin/env python3
"""GNI-0 provenance check. Hashes stock and a locally reproduced Play+ image.

Reads:
  STOCK   official PlayPlus_v1.3.0.ppf
  REPRO   image produced by upstream patcher/freeplay_patch.py
  PATCH   upstream patches/PlayPlus.patch.json

Does not write firmware into the repository. Exit 0 only when the stock hash
matches the patch input and the reproduced hash matches the published output.
"""
import argparse
import hashlib
import json
import os
import sys


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def version_in_hex(path, needle):
    mem = {}
    base = 0
    with open(path, "r", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line.startswith(":"):
                continue
            n = int(line[1:3], 16)
            addr = int(line[3:7], 16)
            typ = int(line[7:9], 16)
            data = bytes.fromhex(line[9 : 9 + 2 * n])
            if typ == 4:
                base = int.from_bytes(data, "big") << 16
            elif typ == 0:
                a = base + addr
                for i, b in enumerate(data):
                    mem[a + i] = b
    if not mem:
        return False
    lo, hi = min(mem), max(mem)
    blob = bytes(mem.get(a, 0) for a in range(lo, hi + 1))
    return needle in blob


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stock", required=True)
    ap.add_argument("--repro", required=True)
    ap.add_argument("--patch", required=True)
    a = ap.parse_args()
    pkg = json.load(open(a.patch))
    stock_sha = sha256(a.stock)
    repro_sha = sha256(a.repro)
    ok_in = stock_sha == pkg["input_sha256"]
    ok_out = repro_sha == pkg["output_sha256"]
    ok_ver = version_in_hex(a.repro, b"1.3.0-FreePlay1.0.2")
    print(f"stock_size {os.path.getsize(a.stock)}")
    print(f"stock_sha256 {stock_sha}")
    print(f"stock_matches_input {ok_in}")
    print(f"repro_size {os.path.getsize(a.repro)}")
    print(f"repro_sha256 {repro_sha}")
    print(f"repro_matches_published {ok_out}")
    print(f"version_string_1.3.0-FreePlay1.0.2 {ok_ver}")
    return 0 if ok_in and ok_out and ok_ver else 1


if __name__ == "__main__":
    sys.exit(main())
