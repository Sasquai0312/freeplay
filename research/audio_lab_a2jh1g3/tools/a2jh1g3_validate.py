#!/usr/bin/env python3
"""A2J-H1G3 offline validation: ABI, memory boundary, reset matrix, early access."""
from __future__ import annotations

import csv
import json
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / 'cfw' / 'vdev')]

from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE  # noqa: E402
from unicorn import arm_const as A  # noqa: E402
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS  # noqa: E402
import boot  # noqa: E402

PPF = os.environ.get('A2JH1G3_PPF', '/tmp/a2jh1g3-corr/PlayPlus_FreePlay_01.ppf')
BASE_PPF = os.environ.get('A2JH1G3_BASE_PPF', '/tmp/a2jh1g3-base/PlayPlus_FreePlay_01.ppf')
OUT = Path(__file__).resolve().parents[1] / 'evidence'
WORK = os.environ.get('VPLAY_DIR', '/tmp/a2jh1g3-vplay')
os.environ['VPLAY_DIR'] = WORK
os.makedirs(WORK, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

CFW = 0x20002700
CFW_END = 0x20002800
MILLIS = 0x200064c8
LAYOUT = 0xCF080100
STUB = 0x6018F950
LIBC = 0x6015091C
CHECK = 0x6018F910
BL = 0x600303A0


def u32(vp, a):
    return vp.r32(a)


def seed(vp, alive, pages=0x200489F0, layout=LAYOUT, view_ext=0, extra=None):
    blob = bytearray(256)
    struct.pack_into('<II', blob, 0, layout, alive)
    # view starts after magic/count/bits — keep simple: poke ext at known offset if needed
    if view_ext:
        # cfw_view is after layout,alive,magic,count,bits[8][2]=64 → offset 8+8+64=80?
        # Safer: fill non-header with pattern then set pages
        for i in range(8, 252):
            blob[i] = 0xA5
        blob[80] = view_ext & 0xFF  # best-effort; matrix records raw bytes
    if pages:
        struct.pack_into('<I', blob, 0xFC, pages)
    if extra:
        for off, val in extra.items():
            if isinstance(val, int):
                struct.pack_into('<I', blob, off, val)
            else:
                blob[off:off + len(val)] = val
    vp.mu.mem_write(CFW, bytes(blob))
    vp.mu.mem_write(MILLIS, (alive + 0x1234).to_bytes(4, 'little'))
    return bytes(blob)


def make(ppf=PPF):
    boot.fnnames = lambda: (lambda pc: hex(pc))
    vp = boot.make(ppf, fresh=False)
    vp.ms = 0
    return vp


def snap(vp):
    return {
        'layout': hex(u32(vp, CFW)),
        'alive': u32(vp, CFW + 4),
        'pages': hex(u32(vp, CFW + 0xFC)),
        'millis': u32(vp, MILLIS),
        'ms': getattr(vp, 'ms', 0),
        'cfw_nonzero': sum(1 for b in vp.mu.mem_read(CFW, 256) if b),
    }


def run_to(vp, ms, hooks=None):
    if hooks:
        for begin, end, cb in hooks:
            vp.mu.hook_add(UC_HOOK_CODE, cb, begin=begin, end=end)
    vp.run(10**11, on_chunk=lambda v: setattr(v, 'stopped', '_ok') if getattr(v, 'ms', 0) >= ms else None)


def disasm_stub():
    vp = make()
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    lines = []
    for i in md.disasm(bytes(vp.mu.mem_read(STUB, 0x20)), STUB):
        lines.append(f'{i.address:#010x}\t{i.bytes.hex():10}\t{i.mnemonic}\t{i.op_str}')
        if i.address >= STUB + 0x1A:
            break
    bl = bytes(vp.mu.mem_read(BL, 4)).hex()
    for i in md.disasm(bytes(vp.mu.mem_read(BL, 4)), BL):
        bl_dis = f'{i.mnemonic} {i.op_str}'
    return {'bl_bytes': bl, 'bl_dis': bl_dis, 'stub': lines}


def abi_trace():
    vp = make()
    seed(vp, 0x100)
    hits = []
    libc_n = [0]

    def on(mu, addr, size, _):
        name = {
            0x6003032C: 'reset', 0x60030392: 'bss', BL: 'bl', STUB: 'stub',
            LIBC: 'libc', 0x600303A4: 'cpsie', 0x600303A6: 'main',
        }.get(addr)
        if name == 'libc':
            libc_n[0] += 1
        if name and (name != 'libc' or libc_n[0] == 1):
            if not any(h['name'] == name for h in hits):
                hits.append({'name': name, 'addr': hex(addr), **snap(vp)})

    run_to(vp, 100, [(0x6003032C, 0x600303A8, on), (STUB, STUB + 2, on), (LIBC, LIBC + 2, on)])
    return {'hits': hits, 'libc_count': libc_n[0], 'after_cpsie': snap(vp)}


def memory_boundary():
    vp = make()
    seed(vp, 0x100, pages=0x200489F0)
    vp.mu.mem_write(0x200026F0, b'\x5A' * 16)
    # above will be cleared by .bss — track stub PCs only
    writes = []

    def onw(mu, acc, addr, size, val, _):
        pc = mu.reg_read(A.UC_ARM_REG_PC)
        if STUB <= pc <= STUB + 0x1C:
            writes.append(addr)

    def stop_after_libc(mu, addr, size, _):
        if addr == 0x600303A4:
            vp.stopped = '_after_stub'

    vp.mu.hook_add(UC_HOOK_MEM_WRITE, onw)
    vp.mu.hook_add(UC_HOOK_CODE, stop_after_libc, begin=0x600303A4, end=0x600303A6)
    vp.run(10**11, on_chunk=lambda v: None)
    below = bytes(vp.mu.mem_read(0x200026F0, 16))
    cfw = bytes(vp.mu.mem_read(CFW, 256))
    return {
        'stub_writes': len(writes),
        'min': hex(min(writes)) if writes else None,
        'max': hex(max(writes)) if writes else None,
        'all_in_window': all(CFW <= a < CFW_END for a in writes),
        'cfw_zero': all(b == 0 for b in cfw),
        'below_intact': below == b'\x5A' * 16,
        'layout': hex(u32(vp, CFW)),
        'pages': hex(u32(vp, CFW + 0xFC)),
    }


def mod_live_probe(after_stub=True):
    """Controlled predicate: layout cleared => mod_live false."""
    vp = make()
    # Seed as if Mod was live previous lifetime
    blob = bytearray(b'\x00' * 256)
    struct.pack_into('<II', blob, 0, LAYOUT, 100)
    # view.ext at offset: layout+alive+magic+count+bits = 4+4+4+4+64 = 80
    blob[80] = 1
    struct.pack_into('<I', blob, 0xFC, 0x200489F0)
    vp.mu.mem_write(CFW, bytes(blob))
    before = {'layout': hex(u32(vp, CFW)), 'view0': vp.mu.mem_read(CFW + 80, 1)[0]}
    if after_stub:
        # run only through stub
        def stop(mu, addr, size, _):
            if addr == 0x600303A4:
                vp.stopped = '_x'
        vp.mu.hook_add(UC_HOOK_CODE, stop, begin=0x600303A4, end=0x600303A6)
        vp.run(10**11)
    layout = u32(vp, CFW)
    view_ext = vp.mu.mem_read(CFW + 80, 1)[0]
    millis = u32(vp, MILLIS)
    alive = u32(vp, CFW + 4)
    # recreate mod_live predicate
    live = layout == LAYOUT and view_ext == 1 and millis >= alive
    return {'before': before, 'layout': hex(layout), 'view_ext': view_ext, 'mod_live': bool(live),
            'millis': millis, 'alive': alive}


def scenario(sid, alive, pages=0x200489F0, run_ms=2500, note='', view_ext=0, extra=None, ppf=PPF):
    vp = make(ppf)
    before = seed(vp, alive, pages=pages, view_ext=view_ext, extra=extra)
    mid = {}
    after_stub = {}

    def on_stub(mu, addr, size, _):
        if addr == STUB and 'entered' not in mid:
            mid['entered'] = snap(vp)
        if addr == LIBC and 'after_clear' not in after_stub:
            after_stub.update(snap(vp))

    libc_n = [0]

    def on_libc(mu, addr, size, _):
        if addr == LIBC:
            libc_n[0] += 1

    check_hit = {}

    def on_check(mu, addr, size, _):
        if addr == CHECK and not check_hit:
            check_hit.update(snap(vp))

    vp.mu.hook_add(UC_HOOK_CODE, on_stub, begin=STUB, end=STUB + 2)
    vp.mu.hook_add(UC_HOOK_CODE, on_libc, begin=LIBC, end=LIBC + 2)
    vp.mu.hook_add(UC_HOOK_CODE, on_check, begin=CHECK, end=CHECK + 2)
    run_to(vp, run_ms)
    final = snap(vp)
    return {
        'id': sid,
        'note': note,
        'alive_seed': alive,
        'before_layout': hex(struct.unpack_from('<I', before, 0)[0]),
        'before_pages': hex(struct.unpack_from('<I', before, 0xFC)[0]),
        'after_stub': after_stub,
        'at_first_check': check_hit,
        'libc_count': libc_n[0],
        'final': final,
        'exec_class': 'synthetic_emulator',
        'stale_pages_at_check': check_hit.get('pages') == hex(pages) and check_hit.get('layout') == hex(LAYOUT),
        'cleared_before_check': check_hit.get('layout') == '0x0' if check_hit else None,
    }


def main():
    results = {}
    results['disasm'] = disasm_stub()
    results['abi'] = abi_trace()
    results['memory'] = memory_boundary()
    results['mod_live_after_stub'] = mod_live_probe(True)

    rows = []
    # HG3-01 cold: no seed retention (zeros already)
    rows.append(scenario('HG3-01', 0, pages=0, note='cold-ish seed zeros', run_ms=4000))
    rows.append(scenario('HG3-02', 0x100, note='short-alive early miss seed'))
    rows.append(scenario('HG3-03', 1951, note='alive == first-check-ish'))
    rows.append(scenario('HG3-04', 1950, note='alive just below first-check'))
    rows.append(scenario('HG3-05', 500000, note='long-alive'))
    rows.append(scenario('HG3-06', 0x100, pages=0x200489F0, note='retained pages pointer'))
    rows.append(scenario('HG3-07', 0x100, extra={0x08: 0x47454E31}, note='retained genesis-ish magic word'))
    rows.append(scenario('HG3-08', 0x100, view_ext=1, note='nonzero view'))
    rows.append(scenario('HG3-09', 0x100, extra={0x10: b'\x01\x02\x03\x04'}, note='preview-ish markers'))
    # HG3-10 repeated cycles
    cyc = []
    for i in range(3):
        cyc.append(scenario(f'HG3-10.{i}', 0x100 + i, note=f'cycle {i}'))
    rows.extend(cyc)
    # HG3-11: after one boot, call check path by running longer (ordinary checks)
    rows.append(scenario('HG3-11', 0x100, run_ms=5000, note='longer run for repeated checks'))

    # Compare baseline short-alive still fails (control)
    if os.path.exists(BASE_PPF):
        # baseline check addr may match
        vp = make(BASE_PPF)
        seed(vp, 0x100)
        hit = {}

        def on(mu, addr, size, _):
            if addr in (0x6018F910, 0x6018F932, 0x6018F93E) and addr not in hit:
                hit[addr] = snap(vp)
        vp.mu.hook_add(UC_HOOK_CODE, on, begin=0x6018F910, end=0x6018F942)
        run_to(vp, 2200)
        results['baseline_short_control'] = {hex(k): v for k, v in hit.items()}

    results['scenarios'] = rows
    (OUT / 'validation.json').write_text(json.dumps(results, indent=2) + '\n')

    # TSV matrices
    with open(OUT.parent / 'RESET_REGRESSION_RESULTS.tsv', 'w', newline='') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['id', 'alive_seed', 'after_stub_layout', 'after_stub_pages', 'check_layout',
                    'check_pages', 'cleared_before_check', 'stale_pages_at_check', 'libc_count',
                    'final_layout', 'final_pages', 'exec_class', 'note'])
        for r in rows:
            a = r.get('after_stub') or {}
            c = r.get('at_first_check') or {}
            fin = r.get('final') or {}
            w.writerow([r['id'], r['alive_seed'], a.get('layout'), a.get('pages'), c.get('layout'),
                        c.get('pages'), r.get('cleared_before_check'), r.get('stale_pages_at_check'),
                        r['libc_count'], fin.get('layout'), fin.get('pages'), r['exec_class'], r['note']])

    with open(OUT.parent / 'STARTUP_EXECUTION_TRACE.tsv', 'w', newline='') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['seq', 'name', 'addr', 'ms', 'layout', 'pages', 'alive', 'millis'])
        for i, h in enumerate(results['abi']['hits']):
            w.writerow([i, h['name'], h['addr'], h['ms'], h['layout'], h['pages'], h['alive'], h['millis']])

    # summary gates
    mem = results['memory']
    abi = results['abi']
    short = next(r for r in rows if r['id'] == 'HG3-02')
    long = next(r for r in rows if r['id'] == 'HG3-05')
    summary = {
        'memory_ok': mem['all_in_window'] and mem['cfw_zero'] and mem['below_intact'] and mem['stub_writes'] == 256,
        'abi_ok': abi['libc_count'] == 1 and any(h['name'] == 'cpsie' for h in abi['hits']),
        'short_cleared': short['cleared_before_check'] is True and short['stale_pages_at_check'] is False,
        'long_cleared': long['cleared_before_check'] is True,
        'mod_live_false': results['mod_live_after_stub']['mod_live'] is False,
        'tail_bl': 'b.w' in results['disasm']['stub'][-2] or any('b.w' in x for x in results['disasm']['stub']),
    }
    (OUT / 'validation_summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2))
    return 0 if all(summary.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())
