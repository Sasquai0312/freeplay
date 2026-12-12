#!/usr/bin/env python3
"""P1AS-F: FLUSH/type-7 attribution on the frozen P1AS-R image.

Image is reconstructed in memory (no .ppf written). Compares idle, ordinary
redraw, capture-without-refresh, capture-with-presentation, and dismissal.
"""
from __future__ import annotations

import json
import os
import struct
import sys
import time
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
GN_MAGIC = 0x47454E31
GHP_MAGIC = 0x47485031
WMODE_GENESIS = 7
OFF_ST, OFF_LAB, OFF_DIRTY = 4, 5, 26
OFF_DIAG, OFF_DIAG_VALID = 3208, 3240

# Stock display-manager / widget entries (P1A-R toast resolve).
REFRESH = 0x600AB134
FLUSH = 0x600AB350
TYPE7_BEGIN = 0x600B43C8
SNPR = 0x601517E0
MALLOC = 0x60150BF4
NEW = 0x600AD664
NEW_THUNK = 0x600AAB64
FREE_A = 0x601546D8
FREE_B = 0x601509EC
GEN_RENDER = 0x6019CFFC
GEN_TICK = 0x6019B310
WAVE_RENDER = 0x6018D19C
FREE_LIST = 0x20039B54
SBRK_END = 0x2003B198
EXT_LO, EXT_HI = 0x60190B00, 0x601A0000

NAMES = {
    REFRESH: "DISP_REFRESH",
    FLUSH: "FLUSH",
    TYPE7_BEGIN: "type7_begin",
    SNPR: "sniprintf",
    MALLOC: "_malloc_r",
    NEW: "operator_new",
    NEW_THUNK: "operator_new_thunk",
    FREE_A: "delete_a",
    FREE_B: "delete_b",
    GEN_RENDER: "cfw_genesis_render",
    GEN_TICK: "cfw_genesis_tick",
    WAVE_RENDER: "cfw_wave_render",
}


def frames(vp, n=8):
    from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_SP

    lr = vp.mu.reg_read(UC_ARM_REG_LR) & ~1
    sp = vp.mu.reg_read(UC_ARM_REG_SP)
    out = [lr]
    try:
        blob = bytes(vp.mu.mem_read(sp, n * 4))
    except Exception:
        return out
    for i in range(0, len(blob), 4):
        w = struct.unpack_from("<I", blob, i)[0]
        a = w & ~1
        if (w & 1) and 0x60030000 <= a < 0x60200000:
            out.append(a)
    return out[:n]


def static_notes(img_bytes_reader):
    """Direct-edge notes for REFRESH/FLUSH and type-7 vs type-9. img is PPF."""
    return {
        "wmode_genesis_is_not_widget_type7": True,
        "genesis_widget": "stock type-9 vtable 0x600770fc with render replaced by cfw_wave_render",
        "type7_vtable": "0x600776b4",
        "type7_begin": hex(TYPE7_BEGIN),
        "type7_begin_alloc_witness": "type7 begin → sniprintf 0x601517e0 → _malloc_r (P1A-R static)",
        "diagnostic_dirty_edge": "cfw_genesis_tick → DISP_REFRESH(vt+0x08) when dirty && elapsed>=40ms",
        "note": "FLUSH walks the global dirty queue; type-7 begin runs only if a type-7 widget is dirty. Genesis panel is type-9.",
    }


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "research/audio_lab_p1asf/results"))
    out.mkdir(parents=True, exist_ok=True)
    img = install_hook()
    # Patch already-imported vplay if boot imports it after hook.
    import vplay
    import ppf as ppfmod

    vplay.PPF = ppfmod.PPF

    from vdev_slice import Device
    import flows
    import boot
    from vplay import load_snapshot, save_snapshot

    t0 = time.time()
    # Reuse the P1AS-R boot scratch (sd.img) so the frozen snap matches.
    work = os.environ.setdefault("VPLAY_DIR", "/tmp/p1asr-vplay")
    os.makedirs(work, exist_ok=True)
    boot_snap = "/tmp/p1asr-vplay/PlayPlus_FreePlay_01.ppf.boot.snap"
    if not os.path.exists(boot_snap):
        import stage
        boot_snap = os.path.join(work, "boot.snap")
        if not os.path.exists(os.path.join(ROOT, "rebuild/export/functions.tsv")):
            boot.fnnames = lambda: hex
        print("booting from memory image", flush=True)
        stage.stage(TOKEN, None, boot_snap, insns=2300 * 100_000, seconds=3600, quiet=True)

    d = Device(TOKEN, boot_snap)
    vp = d.vp
    phase = ["boot"]
    counts = Counter()
    events = []

    def hit(name):
        def fn(v):
            counts[name] += 1
            if name in ("_malloc_r", "operator_new", "operator_new_thunk", "delete_a", "delete_b", "type7_begin", "sniprintf", "FLUSH", "cfw_genesis_render"):
                fr = frames(v)
                ext = any(EXT_LO <= a < EXT_HI for a in fr[:1])
                events.append(
                    dict(phase=phase[0], ev=name, lr=hex(fr[0]) if fr else None,
                         ext_lr=ext, stack=[hex(a) for a in fr[:6]],
                         r1=v.mu.reg_read(__import__("unicorn.arm_const", fromlist=["UC_ARM_REG_R1"]).UC_ARM_REG_R1)
                         if name == "_malloc_r" else None)
                )
        return fn

    for addr, name in NAMES.items():
        vp.hook_addr(addr, hit(name))

    # Do not install UC_HOOK_MEM_WRITE: on this Unicorn build it suppresses the
    # store and corrupts the allocator. Sample the words around each scenario.
    heap_writes = Counter()

    class H:
        def __init__(self):
            self.base = 0

        def ui(self):
            magic = struct.pack("<I", GN_MAGIC)
            blob = bytes(vp.mu.mem_read(0x20000000, 0x80000))
            i = blob.find(magic)
            self.base = 0x20000000 + i if i >= 0 else 0
            return self.base

        def u8(self, off):
            return vp.mu.mem_read(self.base + off, 1)[0]

        def u32(self, off):
            return struct.unpack("<I", bytes(vp.mu.mem_read(self.base + off, 4)))[0]

        def wmode(self):
            cfw = d.cfw_ram
            if vp.r32(cfw + 144) != 0x56494557:
                return 0
            return vp.mu.mem_read(cfw + 144 + 41, 1)[0]

        def texts(self):
            return [a[2] for n, a in vp.eve.cmd_log if n == "TEXT" and len(a) > 2]

    h = H()

    def arm_midi():
        vp.inputs.button(BTN_SHIFT, 0)
        d.s.run_ms(25)
        vp.inputs.button(2, 0)
        d.s.run_ms(35)
        vp.inputs.button(2, 1)
        d.s.run_ms(15)
        vp.inputs.button(BTN_SHIFT, 1)
        d.s.run_ms(40)
        d.s.pad(0, 19, hold_ms=30, after_ms=80)
        d.s.touch(10, hold_ms=25, after_ms=40)

    def open_genesis():
        phase[0] = "open"
        vp.w32(d.sel + 0x0C, 1 << MIDI)
        flows.open_menu(d.s)
        d.s.run_ms(180)
        flows.enter_item(d.s, MENU_GENESIS, after_ms=400)
        d.s.run_ms(200)
        h.ui()

    def shift_top(after=80, hold=40):
        vp.inputs.button(BTN_SHIFT, 0)
        d.s.run_ms(20)
        vp.inputs.button(BTN_TOP, 0)
        d.s.run_ms(hold)
        vp.inputs.button(BTN_TOP, 1)
        vp.inputs.button(BTN_SHIFT, 1)
        d.s.run_ms(after)

    def snapshot_counts():
        return dict(counts)

    def delta(before):
        return {k: counts[k] - before.get(k, 0) for k in counts}

    print("opening genesis", flush=True)
    arm_midi()
    open_genesis()
    open_snap = str(out / "genesis_open.snap")
    save_snapshot(vp, open_snap)
    print(f"genesis base {hex(h.base)} wmode {h.wmode()}", flush=True)

    scenarios = {}

    def begin(name):
        load_snapshot(vp, open_snap)
        h.ui()
        phase[0] = name
        return snapshot_counts(), len(events), len(vp.eve.cmd_log)

    def finish(name, before, ev0, log0, extra=None):
        dlt = delta(before)
        ev = events[ev0:]
        texts = [a[2] for n, a in vp.eve.cmd_log[log0:] if n == "TEXT" and len(a) > 2]
        diag = [t for t in texts if isinstance(t, str) and (t.startswith("n") or t.startswith("heap"))]
        rec = dict(
            delta=dlt,
            alloc_events=[e for e in ev if e["ev"] in ("_malloc_r", "operator_new", "operator_new_thunk")],
            free_events=[e for e in ev if e["ev"].startswith("delete")],
            type7=dlt.get("type7_begin", 0),
            sniprintf=dlt.get("sniprintf", 0),
            flush=dlt.get("FLUSH", 0),
            refresh=dlt.get("DISP_REFRESH", 0),
            genesis_render=dlt.get("cfw_genesis_render", 0),
            ext_lr_alloc=sum(1 for e in ev if e["ev"] == "_malloc_r" and e["ext_lr"]),
            diag_texts=diag[:6],
            diag_valid=h.u8(OFF_DIAG_VALID) if h.base else None,
            status=h.u32(OFF_DIAG + 28) if h.base else None,
            free_list=hex(vp.r32(FREE_LIST)),
            sbrk_end=hex(vp.r32(SBRK_END)),
            wmode=h.wmode(),
        )
        if extra:
            rec.update(extra)
        scenarios[name] = rec
        print(name, {k: rec[k] for k in ("flush", "refresh", "type7", "genesis_render", "ext_lr_alloc", "diag_texts")}, flush=True)

    # A idle
    b, e0, l0 = begin("A_idle")
    d.s.run_ms(400)
    finish("A_idle", b, e0, l0)

    # B ordinary encoder redraw
    b, e0, l0 = begin("B_ordinary_redraw")
    d.s.turn(1, after_ms=250)
    finish("B_ordinary_redraw", b, e0, l0)

    # C capture, clear dirty before the 40 ms redraw gate
    b, e0, l0 = begin("C_capture_no_present")
    vp.inputs.button(BTN_SHIFT, 0)
    d.s.run_ms(15)
    vp.inputs.button(BTN_TOP, 0)
    d.s.run_ms(25)
    h.ui()
    if h.base:
        vp.mu.mem_write(h.base + OFF_DIRTY, b"\x00")
    vp.inputs.button(BTN_TOP, 1)
    vp.inputs.button(BTN_SHIFT, 1)
    d.s.run_ms(250)
    finish("C_capture_no_present", b, e0, l0)

    # D capture + presentation
    b, e0, l0 = begin("D_capture_present")
    shift_top(after=250, hold=40)
    finish("D_capture_present", b, e0, l0)

    # E dismiss after presentation
    b, e0, l0 = begin("E_dismiss")
    shift_top(after=200, hold=40)
    d.s.tap(BTN_BACK, hold_ms=40, after_ms=250)
    if h.wmode() == WMODE_GENESIS:
        d.s.tap(BTN_BACK, hold_ms=40, after_ms=200)
    finish("E_dismiss", b, e0, l0, extra=dict(left=h.wmode() != WMODE_GENESIS))

    # Lifecycle
    b, e0, l0 = begin("L_already_dirty")
    d.s.turn(1, after_ms=30)
    shift_top(after=250, hold=30)
    finish("L_already_dirty", b, e0, l0)

    b, e0, l0 = begin("L_repeat")
    shift_top(after=180, hold=30)
    shift_top(after=180, hold=30)
    finish("L_repeat", b, e0, l0)

    b, e0, l0 = begin("L_rapid_dismiss")
    shift_top(after=10, hold=20)
    d.s.tap(BTN_BACK, hold_ms=30, after_ms=200)
    finish("L_rapid_dismiss", b, e0, l0, extra=dict(wmode_after=h.wmode()))

    b, e0, l0 = begin("L_invalid_meta")
    vp.w32(FREE_LIST, 1)  # misaligned head; probe must fail-closed. Restored next scenario.
    shift_top(after=200, hold=30)
    finish("L_invalid_meta", b, e0, l0)

    b, e0, l0 = begin("L_small_chunk")
    head = vp.r32(FREE_LIST)
    # If head looks like a chunk, shrink recorded size below 1264 and restore via next snapshot.
    shrunk = False
    if head and (head & 3) == 0 and 0x20000000 <= head < 0x20060000:
        sz = vp.r32(head)
        if 12 <= sz < 0x100000:
            vp.w32(head, 16)
            shrunk = True
    shift_top(after=200, hold=30)
    fits = h.u32(OFF_DIAG + 24) if h.base else None
    finish("L_small_chunk", b, e0, l0, extra=dict(shrunk=shrunk, fits=fits, head=hex(head)))

    summary = dict(
        image_sha256="d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100",
        no_ppf_written=True,
        static=static_notes(None),
        scenarios=scenarios,
        elapsed_s=round(time.time() - t0, 1),
    )
    (out / "flush_audit.json").write_text(json.dumps(summary, indent=1))
    print("wrote", out / "flush_audit.json", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception:
        import traceback
        traceback.print_exc()
        raise SystemExit(2)
