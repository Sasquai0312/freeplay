#!/usr/bin/env python3
"""Repeat two P1AS-F observations on the packaged image bytes.

1. Back out of Genesis with the diagnostic never armed.
2. Rewrite every free chunk whose size is >= 64 down to 32, then Shift+Top.

The image is the in-memory reconstruction. p1asf_memimage refuses a hash
mismatch, and PACKAGED_PAYLOAD_VERIFICATION.md shows that reconstruction
equals the packaged PPF text. This script does not write a PPF and does not
install UC_HOOK_MEM_WRITE.
"""
from __future__ import annotations

import json
import os
import struct
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/audio_lab_p1asf/tools"))
sys.path[:0] = [
    "/tmp/freeplay-g6d/cfw/vdev",
    "/tmp/freeplay-g6d/cfw/tests",
    "/tmp/freeplay-g6d/cfw/tools",
    str(ROOT / "research/g5c_2/diagnostics"),
]

from p1asf_memimage import TOKEN, install_hook  # noqa: E402

BTN_BACK, BTN_TOP, BTN_SHIFT = 7, 0, 10
MENU_GENESIS = 4
MIDI = 8
FREE_LIST = 0x20039B54
MALLOC = 0x60150BF4
FLUSH = 0x600AB350
TYPE7 = 0x600B43C8
GEN_RENDER = 0x6019CFFC
WMODE_GENESIS = 7
OFF_DIAG = 3208
GN_MAGIC = 0x47454E31


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "research/audio_lab_p1p/results"))
    out.mkdir(parents=True, exist_ok=True)
    img = install_hook()
    import vplay
    import ppf as ppfmod

    vplay.PPF = ppfmod.PPF
    from vdev_slice import Device
    import flows
    from vplay import load_snapshot

    os.environ.setdefault("VPLAY_DIR", "/tmp/p1asr-vplay")
    snap = "/tmp/p1asr-vplay/PlayPlus_FreePlay_01.ppf.boot.snap"
    d = Device(TOKEN, snap)
    vp = d.vp
    counts = Counter()

    def hit(name):
        def fn(_v):
            counts[name] += 1
        return fn

    for addr, name in (
        (MALLOC, "malloc"),
        (FLUSH, "flush"),
        (TYPE7, "type7"),
        (GEN_RENDER, "render"),
    ):
        vp.hook_addr(addr, hit(name))

    def ui_base():
        blob = bytes(vp.mu.mem_read(0x20000000, 0x80000))
        i = blob.find(struct.pack("<I", GN_MAGIC))
        return 0x20000000 + i if i >= 0 else 0

    def wmode():
        cfw = d.cfw_ram
        if vp.r32(cfw + 144) != 0x56494557:
            return 0
        return vp.mu.mem_read(cfw + 144 + 41, 1)[0]

    def open_genesis():
        vp.w32(d.sel + 0x0C, 1 << MIDI)
        flows.open_menu(d.s)
        d.s.run_ms(180)
        flows.enter_item(d.s, MENU_GENESIS, after_ms=400)
        d.s.run_ms(200)

    def shift_top():
        vp.inputs.button(BTN_SHIFT, 0)
        d.s.run_ms(20)
        vp.inputs.button(BTN_TOP, 0)
        d.s.run_ms(40)
        vp.inputs.button(BTN_TOP, 1)
        vp.inputs.button(BTN_SHIFT, 1)
        d.s.run_ms(250)

    def texts():
        return [a[2] for n, a in vp.eve.cmd_log if n == "TEXT" and len(a) > 2]

    print("opening", flush=True)
    open_genesis()
    base = ui_base()
    print("base", hex(base), "wmode", wmode(), flush=True)
    open_snap = "/tmp/p1p-genesis-open.snap"
    from vplay import save_snapshot
    save_snapshot(vp, open_snap)

    # 1. Leave with the diagnostic never armed.
    load_snapshot(vp, open_snap)
    counts.clear()
    vp.eve.cmd_log.clear()
    d.s.tap(BTN_BACK, hold_ms=40, after_ms=250)
    if wmode() == WMODE_GENESIS:
        d.s.tap(BTN_BACK, hold_ms=40, after_ms=200)
    undiagnosed = dict(
        malloc=counts["malloc"],
        flush=counts["flush"],
        type7=counts["type7"],
        render=counts["render"],
        wmode=wmode(),
        free_list=hex(vp.r32(FREE_LIST)),
    )
    print("undiagnosed", undiagnosed, flush=True)

    # 2. Shrink every free chunk of size >= 64 to 32, then capture.
    load_snapshot(vp, open_snap)
    counts.clear()
    vp.eve.cmd_log.clear()
    c = vp.r32(FREE_LIST)
    seen = 0
    rewritten = 0
    while c and seen < 1024:
        seen += 1
        if c & 3 or not (0x20000000 <= c < 0x20060000):
            break
        sz = vp.r32(c)
        nxt = vp.r32(c + 4)
        if sz >= 64 and sz < 0x100000:
            vp.w32(c, 32)
            rewritten += 1
        c = nxt
    shift_top()
    base = ui_base()
    diag = {}
    if base:
        raw = bytes(vp.mu.mem_read(base + OFF_DIAG, 32))
        fields = struct.unpack_from("<8I", raw)
        diag = dict(
            magic=hex(fields[0]),
            count=fields[1],
            total=fields[2],
            largest=fields[3],
            fits=fields[6],
            status=fields[7],
        )
    line = [t for t in texts() if isinstance(t, str) and (t.startswith("n") or t.startswith("heap"))]
    shrunk = dict(
        rewritten=rewritten,
        walked=seen,
        diag=diag,
        line=line[:4],
        malloc=counts["malloc"],
        flush=counts["flush"],
        type7=counts["type7"],
        render=counts["render"],
    )
    print("shrunk", shrunk, flush=True)
    rec = dict(
        image_sha256=img.sha256(),
        container_equals_frozen=img.sha256() == "d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100",
        undiagnosed_leave=undiagnosed,
        insufficient_contiguous=shrunk,
    )
    dest = out / "malformed_and_leave.json"
    dest.write_text(json.dumps(rec, indent=1))
    print("wrote", dest, flush=True)


if __name__ == "__main__":
    main()
