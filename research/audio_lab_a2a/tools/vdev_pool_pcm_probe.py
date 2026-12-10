#!/usr/bin/env python3
"""Firmware-backed pool PCM probe for Play+ 1.3.0 (vdev).

Requires (not present in this A2A environment by default):
  - PlayPlus_v1.3.0.ppf (or a patched FreePlay image)
  - unicorn, numpy, pillow (requirements.txt)
  - mkfs.fat + mtools on PATH

When runnable, this script should:
  1. Boot virtual Play+ with a deterministic WAV on the card
  2. Drive stock Load Files into the sample pool (flows.load_samples)
  3. Walk pool entries using the same offsets as cfw_pool_sample / vdev_export.py
  4. Dump planar int16 and compare to the source WAV PCM

This file documents the intended offline validation path. It exits 2 if
prerequisites are missing so CI/research can record BLOCKED honestly.

Offsets (cfw/targets/playplus-1.3.0/target.h + vdev_export.py):
  PROJ_POOL=0x418, POOL_ENTRIES=0x04, entry size 0x38
  ENT_CH_BEGIN=0x00, ENT_CH_END=0x04, ENT_FRAMES=0x0c, ENT_RATE=0x10, ENT_NAME=0x14
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))


def main() -> int:
    missing = []
    try:
        import unicorn  # noqa: F401
    except ImportError:
        missing.append("python module unicorn")
    ppf_candidates = [
        os.path.join(ROOT, "PlayPlus_v1.3.0.ppf"),
        os.path.join(ROOT, "cfw", "PlayPlus_v1.3.0.ppf"),
    ]
    if not any(os.path.isfile(p) for p in ppf_candidates):
        missing.append("PlayPlus_v1.3.0.ppf (gitignored stock firmware)")
    if missing:
        print("BLOCKED: firmware-backed pool probe prerequisites missing:")
        for m in missing:
            print(f"  - {m}")
        print("See OFFLINE_ACQUISITION_TESTS.md and cfw/tests/vdev_export.py for the proven read pattern.")
        return 2
    print("Prerequisites present — extend this script to boot vdev and compare PCM.")
    print("Reference implementation of pool walk: cfw/tests/vdev_export.py entry()/pcm().")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
