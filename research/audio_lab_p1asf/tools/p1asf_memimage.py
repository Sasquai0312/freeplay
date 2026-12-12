#!/usr/bin/env python3
"""Reconstruct the frozen P1AS-R present image in memory. Never writes a .ppf."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

STOCK = Path("/agent/repos/freeplay/PlayPlus_v1.3.0.ppf")
PATCH = Path("/tmp/p1asr-out-pres/PlayPlus_FreePlay_01.patch.json")
EXPECTED = "d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100"
TOKEN = "MEMIMAGE"


def tools_dir() -> Path:
    for cand in (
        Path("/tmp/freeplay-g6d/cfw/tools"),
        Path("/tmp/c2s-repo/cfw/tools"),
    ):
        if (cand / "ppf.py").exists():
            return cand
    raise SystemExit("ppf.py not found")


def reconstruct():
    sys.path.insert(0, str(tools_dir()))
    from ppf import PPF

    pkg = json.loads(PATCH.read_text())
    img = PPF(str(STOCK)).patched(
        {int(a, 16): bytes.fromhex(h) for a, h in pkg["patches"].items()}
    )
    for ap in pkg.get("appends", []):
        img = img.appended(
            int(ap["after"], 16),
            {int(a, 16): bytes.fromhex(h) for a, h in ap["blobs"].items()},
        )
    digest = hashlib.sha256(img.text).hexdigest()
    if digest != EXPECTED:
        raise SystemExit(f"image hash {digest} != frozen {EXPECTED}")
    return img


def install_hook(img=None):
    """Make PPF('MEMIMAGE') return the reconstructed image in every later import."""
    img = img or reconstruct()
    tdir = str(tools_dir())
    if tdir not in sys.path:
        sys.path.insert(0, tdir)
    import ppf as ppfmod

    real = ppfmod.PPF
    if getattr(real, "_p1asf_wrapped", False):
        return img

    def wrapped(path=None, text=None):
        if path == TOKEN or (isinstance(path, str) and path.endswith("/" + TOKEN)):
            return real(text=img.text)
        return real(path, text)

    wrapped._p1asf_wrapped = True
    ppfmod.PPF = wrapped
    # Modules that already bound PPF at import time.
    for name in ("vplay", "hle"):
        mod = sys.modules.get(name)
        if mod is not None and hasattr(mod, "PPF"):
            mod.PPF = wrapped
    return img


if __name__ == "__main__":
    img = reconstruct()
    print("sha256", hashlib.sha256(img.text).hexdigest())
    print("bytes", len(img.text))
    print("no_file_written")
