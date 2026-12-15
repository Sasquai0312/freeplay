#!/usr/bin/env python3
"""Shared heap / ownership helpers for A2J-H2 millis-rollover research."""
from __future__ import annotations

import hashlib
import json
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [
    str(ROOT / 'research' / 'audio_lab_a2jh1f' / 'tools'),
    str(ROOT / 'research' / 'audio_lab_a2jh1b' / 'tools'),
    str(ROOT / 'cfw' / 'vdev'),
    str(ROOT / 'cfw' / 'tests'),
    str(ROOT / 'research' / 'g5c_2' / 'diagnostics'),
]

import a2jh1b_ui as ui  # noqa: E402
import a2jh1f_lifecycle as life  # noqa: E402
import flows  # noqa: E402
import g5c2_interact as gi  # noqa: E402

WORK = os.environ.get('A2JH2_WORK', '/tmp/a2jh2-work')
PPF = os.path.join(WORK, 'PlayPlus_FreePlay_01.ppf')
OUT = Path(__file__).resolve().parents[1]
EV = OUT / 'evidence'

CFW_RAM, CFW_RAM_END = 0x20002700, 0x20002800
FW_MILLIS = 0x200064C8
PG_MAGIC = 0x50414731
GA_MAGIC = 0x47414131
FREE_LIST, SBRK_START, SBRK_END = 0x20039B54, 0x20039B58, 0x2003B198
OFF_AUDIO, OFF_HASH, OFF_RECOVERY, OFF_VALID = ui.OFF_AUDIO, ui.OFF_HASH, gi.OFF_RECOVERY, ui.OFF_VALID
OFF_CONFIRM = 31
PAGES_SLOT = 0xFC  # cfw_ram.pages documented offset; also discovered by magic walk


def setup_env():
    os.environ['VPLAY_DIR'] = WORK
    life.WORK = ui.WORK = WORK
    ui.SRC_SNAP = os.path.join(WORK, 'proto.boot.snap')
    ui.SRC_IMG = os.path.join(WORK, 'sd.img')
    EV.mkdir(parents=True, exist_ok=True)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def load_syms(ppf=PPF):
    syms = {}
    for line in open(os.path.join(os.path.dirname(ppf), 'link.map')):
        parts = line.split()
        if len(parts) == 2 and parts[0].startswith('0x'):
            syms[parts[1]] = int(parts[0], 16) & ~1
    return syms


def boot_lab(tag='h2', open_audio=True, length=64):
    """Boot from the image-matched snap. Do not prepare_card (would clobber GAR/cache)."""
    setup_env()
    syms = load_syms()
    lab = ui.Lab(PPF, syms.get('cfw_sample_get', 0))
    tempo, _ = lab.tempo()
    if abs(tempo - 120.0) > 0.05:
        lab.set_tempo(120.0)
    if open_audio:
        lab.open_audio(length)
        lab.configure(length)
    lab.boot_row = life.capture(lab, tag + ':entered')
    return lab


def ram_ptr(a):
    return not a & 3 and (
        0x20000000 <= a < 0x20080000
        or 0x20200000 <= a < 0x20300000
        or 0x80000000 <= a < 0x82000000
    )


def chain(lab):
    vp, gn = lab.vp, gi.GN_MAGIC
    pages_field = vp.r32(CFW_RAM + PAGES_SLOT)
    pg = 0
    if ram_ptr(pages_field) and vp.r32(pages_field) == PG_MAGIC:
        pg = pages_field
    else:
        pg = next(
            (w for w in (vp.r32(a) for a in range(CFW_RAM, CFW_RAM_END, 4))
             if ram_ptr(w) and vp.r32(w) == PG_MAGIC),
            0,
        )
    ui_base = 0
    if pg:
        ui_base = next(
            (w for w in (vp.r32(pg + o) for o in range(0, 0x1000, 4))
             if ram_ptr(w) and vp.r32(w) == gn),
            0,
        )
    audio = vp.r32(ui_base + OFF_AUDIO) if ui_base else 0
    audio_magic = vp.r32(audio) if ram_ptr(audio) else 0

    def r8(a):
        return vp.mu.mem_read(a, 1)[0]

    return {
        'pg': pg,
        'ui': ui_base,
        'audio': audio,
        'audio_magic': audio_magic,
        'layout': vp.r32(CFW_RAM),
        'alive_ms': vp.r32(CFW_RAM + 4),
        'fw_millis': vp.r32(FW_MILLIS),
        'pages_field': pages_field,
        'recovery': r8(ui_base + OFF_RECOVERY) if ui_base else None,
        'prev_valid': r8(ui_base + OFF_VALID) if ui_base else None,
        'confirm': r8(ui_base + OFF_CONFIRM) if ui_base else None,
        'nev': r8(ui_base + gi.OFF_NEV) if ui_base else None,
        'dest_hash': vp.r32(ui_base + OFF_HASH) if ui_base else None,
        'phase': r8(audio + 15) if ram_ptr(audio) and audio_magic == GA_MAGIC else None,
    }


def heap_chunks(lab):
    vp = lab.vp
    lo, hi = vp.r32(SBRK_START), vp.r32(SBRK_END)
    chunks, a = {}, lo
    while lo and a < hi:
        sz = vp.r32(a)
        if sz < 12 or sz & 3 or a + sz > hi:
            return None, None, lo, hi
        chunks[a] = sz
        a += sz
    free, f, guard = set(), vp.r32(FREE_LIST), 0
    while f and guard < 4096:
        free.add(f)
        f, guard = vp.r32(f + 4), guard + 1
    return chunks, free, lo, hi


def chunk_of(lab, addr, chunks=None, free=None):
    if chunks is None:
        chunks, free, _, _ = heap_chunks(lab)
    for st, sz in (chunks or {}).items():
        if st <= addr < st + sz:
            return {'start': st, 'size': sz, 'free': st in free}
    return None


def chunk(lab, p):
    if not p:
        return None
    ch = chunk_of(lab, p - 4)
    if not ch:
        return None
    return {
        'start': ch['start'],
        'size': ch['size'],
        'in_use': not ch['free'],
        'user_off': p - ch['start'],
        'payload': ch['size'] - (p - ch['start']),
    }


def free_heap_stats(lab):
    chunks, free, lo, hi = heap_chunks(lab)
    if chunks is None:
        return {'ok': False}
    free_sizes = [chunks[f] for f in free if f in chunks]
    used = sum(sz for st, sz in chunks.items() if st not in free)
    return {
        'ok': True,
        'sbrk_lo': lo,
        'sbrk_hi': hi,
        'break_pos': hi,
        'n_chunks': len(chunks),
        'n_free': len(free),
        'total_free': sum(free_sizes),
        'largest_free': max(free_sizes) if free_sizes else 0,
        'total_used': used,
        'arena_bytes': hi - lo,
    }


def owned_objects(lab):
    vp = lab.vp
    chunks, free, _, _ = heap_chunks(lab)
    found = {}

    def add(p, path):
        if p in found or not ram_ptr(p):
            return False
        ch = chunk_of(lab, p - 4, chunks, free)
        if not ch or ch['free'] or p - ch['start'] not in (4, 8):
            return False
        found[p] = (path, hex(vp.r32(p)), ch['size'])
        return True

    def cfw_owned(p):
        return not 0x60000000 <= int(found[p][1], 16) < 0x60400000

    for a in range(CFW_RAM, CFW_RAM_END, 4):
        p = vp.r32(a)
        if add(p, f'cfw_ram+{a - CFW_RAM:#x}'):
            for o in range(0, found[p][2] - 8, 4):
                add(vp.r32(p + o), f'cfw_ram+{a - CFW_RAM:#x} -> +{o:#x}')
    for p, (path, magic, _) in list(found.items()):
        if int(magic, 16) == gi.GN_MAGIC:
            add(vp.r32(p + OFF_AUDIO), path + f' -> +{OFF_AUDIO} (Audio Lab session)')
    stock = {p: v for p, v in found.items() if not cfw_owned(p)}
    owned = {p: v for p, v in found.items() if p not in stock}
    return owned, stock


def hexify_chain(c):
    out = {}
    for k, v in c.items():
        if isinstance(v, int) and k not in ('nev', 'recovery', 'prev_valid', 'confirm', 'phase'):
            out[k] = hex(v)
        else:
            out[k] = v
    return out


def poke_near_wrap(lab, remain_ms=1500):
    """Controlled near-wrap seed. Stock SysTick must then advance across the boundary."""
    lab.vp.w32(FW_MILLIS, (0xFFFFFFFF - remain_ms) & 0xFFFFFFFF)


def advance_across_wrap(lab, run_ms=4000):
    poke_near_wrap(lab, 1500)
    lab.s.run_ms(run_ms)


def forward_jump(lab, value=0x80000000, run_ms=2000):
    lab.vp.w32(FW_MILLIS, value)
    lab.s.run_ms(run_ms)


# NUM_TRACKS=16 → bits[16][2] after layout/alive/magic/count → view @ +0x90; ext @ +0xbb.
CFW_RAM_LAYOUT_EXPECTED = 0xCF080100
VIEW_EXT_OFF = 0xBB


def mod_live_probe(lab):
    """Evaluate the same predicate as mod_live() without forcing an audio IRQ."""
    layout = lab.vp.r32(CFW_RAM)
    alive = lab.vp.r32(CFW_RAM + 4)
    now = lab.vp.r32(FW_MILLIS)
    ext = lab.vp.mu.mem_read(CFW_RAM + VIEW_EXT_OFF, 1)[0]
    layout_ok = layout == CFW_RAM_LAYOUT_EXPECTED
    time_ok = now >= alive
    ext_ok = ext == 1
    return {
        'layout': layout,
        'alive_ms': alive,
        'fw_millis': now,
        'ext': ext,
        'layout_ok': layout_ok,
        'time_ok': time_ok,
        'ext_ok': ext_ok,
        'mod_live': bool(layout_ok and ext_ok and time_ok),
    }


def dump_json(name, obj):
    path = EV / name
    with open(path, 'w') as f:
        json.dump(obj, f, indent=2, default=str)
    return path


def tsv_write(path, rows, fields):
    with open(path, 'w') as f:
        f.write('\t'.join(fields) + '\n')
        for r in rows:
            f.write('\t'.join(str(r.get(k, '')) for k in fields) + '\n')
