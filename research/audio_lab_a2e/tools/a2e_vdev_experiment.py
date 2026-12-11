#!/usr/bin/env python3
"""A2E firmware-backed validation on the virtual Play+ (Unicorn running the authentic stock
1.3.0 + G6D image).

  * boots the G6D image with the A2E WAV fixtures on the emulated SD card (one-off snapshot),
  * loads every fixture through the stock Menu > Samples > Load Files path (stock importer),
  * opens Genesis once so its 3208-byte UI object is live on the stock heap,
  * reads the stock newlib-nano heap state (sbrk end, free list) without allocating,
  * loads the emulator-only harness (tools/link_harness.py) at an emulator-only address,
  * runs it only from inside the real cfw_app_update hook (cooperative main-loop slot):
    one fw_operator_new call, Route A binds to stock pool entries, chunked analysis,
    invalidate / cancel / reuse, and compares PCM, reader checksums and events with the host.

Never writes the pool PCM, never frees, never allocates beyond the one harness context.

usage: a2e_vdev_experiment.py G6D_PPF --harness DIR --fixtures DIR --host-ref BIN --out DIR
       (needs link.map next to the .ppf; VPLAY_DIR selects a private scratch dir)"""
import argparse
import hashlib
import json
import os
import struct
import subprocess
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'cfw', 'vdev'), os.path.join(ROOT, 'cfw', 'tests'),
                os.path.join(ROOT, 'cfw', 'tools'), os.path.join(ROOT, 'research', 'g5c_2', 'diagnostics')]
from unicorn import UC_HOOK_CODE, arm_const as A  # noqa: E402

FW_NEW = 0x600AAB64            # fw_operator_new thunk -> 0x600ad664 -> malloc 0x60150bf4
NANO_FREE_LIST = 0x20039B54    # newlib-nano __malloc_free_list
NANO_SBRK_START = 0x20039B58   # newlib-nano __malloc_sbrk_start
SBRK_HEAP_END = 0x2003B198     # _sbrk static heap_end
HEAP_BASE = 0x2003B264         # _sbrk initial value (end of .bss)
HEAP_LIMIT = 0x2005CA64        # _sbrk refuses an end >= this (literal at 0x601714a4)
OOM_FLAG = 0x20004C94          # operator new: if this byte != 0, OOM lights all pads and halts
RESET_SP = 0x20060000
APP_PATMGR, PROJ_POOL = 0x4430, 0x418
POOL_ENTRIES, ENTRY_SIZE, SLOTS = 4, 0x38, 255
BOOT_MS = 23000
FIXTURES = ['a2e_imp_mono', 'a2e_ramp_mono', 'a2e_ramp_st', 'a2e_rhy_clean', 'a2e_rhy_hard', 'a2e_rhy_st']


def heap_state(vp):
    end = vp.r32(SBRK_HEAP_END)
    p, chunks = vp.r32(NANO_FREE_LIST), []
    while p and len(chunks) < 4096:
        chunks.append((p, vp.r32(p)))
        p = vp.r32(p + 4)
    free_b = sum(s for _, s in chunks)
    eff_end = end or HEAP_BASE
    return dict(sbrk_start=vp.r32(NANO_SBRK_START), heap_end=end, heap_base=HEAP_BASE, limit=HEAP_LIMIT,
                arena=HEAP_LIMIT - HEAP_BASE, sbrk_used=eff_end - HEAP_BASE, sbrk_headroom=HEAP_LIMIT - eff_end,
                free_list_chunks=len(chunks), free_list_bytes=free_b,
                free_list_largest=max([s for _, s in chunks] or [0]),
                live_bytes_upper=eff_end - HEAP_BASE - free_b, oom_flag=vp.mu.mem_read(OOM_FLAG, 1)[0])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ppf')
    ap.add_argument('--harness', required=True)
    ap.add_argument('--fixtures', required=True)
    ap.add_argument('--host-ref', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--from-loaded', action='store_true',
                    help='debug only: start from the snapshot saved after stock import + Genesis')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    work = os.environ.setdefault('VPLAY_DIR', '/tmp/a2e-vplay')
    os.makedirs(work, exist_ok=True)
    log_lines, results = [], []

    def log(msg):
        print(msg, flush=True)
        log_lines.append(msg)

    def check(name, ok, detail=''):
        results.append((name, bool(ok), detail))
        log(f"{'PASS' if ok else 'FAIL'} {name}" + (f': {detail}' if detail else ''))

    syms = {}
    for line in open(os.path.join(os.path.dirname(os.path.abspath(a.ppf)), 'link.map')):
        p = line.split()
        if len(p) >= 2 and p[0].startswith('0x'):
            syms[p[-1]] = int(p[0], 16)
    app_update = syms['cfw_app_update']
    hj = json.load(open(os.path.join(a.harness, 'harness.json')))
    hbin = open(os.path.join(a.harness, 'harness.bin'), 'rb').read()
    hb, hs = hj['base'], hj['symbols']
    fx = {}
    for line in open(os.path.join(a.fixtures, 'manifest.txt')):
        if line.startswith('#'):
            continue
        n, ch, fr, hw, hr = line.split()
        fx[n] = dict(ch=int(ch), frames=int(fr), wav_sha=hw, raw_sha=hr,
                     raw=open(os.path.join(a.fixtures, n + '.raw'), 'rb').read())

    # ---- boot (one-off snapshot with the fixtures on the card) ----------------------------------
    snap = os.path.join(work, os.path.basename(a.ppf) + '.a2e.boot.snap')
    t0 = time.time()
    if not os.path.exists(snap):
        import boot
        import stage
        if not os.path.exists(os.path.join(ROOT, 'rebuild', 'export', 'functions.tsv')):
            boot.fnnames = lambda: hex   # names only label progress lines; the Ghidra export is not in Git
        files = {f'/Samples/{n}.wav': open(os.path.join(a.fixtures, n + '.wav'), 'rb').read() for n in FIXTURES}
        log('booting G6D image with A2E fixtures on the card (one-off) ...')
        _, reason = stage.stage(a.ppf, None, snap, insns=BOOT_MS * 100_000, seconds=3600, quiet=True,
                                sd_files=files)
        log(f'boot stage ended: {reason}; {time.time() - t0:.0f}s')
    from g5c2_interact import H
    import flows
    loaded_snap = os.path.join(work, os.path.basename(a.ppf) + '.a2e.loaded.snap')
    h = H(a.ppf, loaded_snap if a.from_loaded else snap)
    d, s, vp = h.d, h.d.s, h.vp
    allocs = []

    def on_new(v):
        allocs.append((v.mu.reg_read(A.UC_ARM_REG_R0) & 0xFFFFFFFF, v.mu.reg_read(A.UC_ARM_REG_LR) & 0xFFFFFFFF))
    vp.hook_addr(FW_NEW, on_new)
    coop = dict(hits=0, queue=[], sp=[])

    def on_update(v):
        coop['hits'] += 1
        if coop['queue'] and not v.delivering:
            coop['sp'].append(v.mu.reg_read(A.UC_ARM_REG_SP))
            v.at_safe_point = True
            v.mu.emu_stop()
    vp.hook_addr(app_update, on_update)
    orig_deliver = vp.deliver_inputs

    def deliver():
        if coop['queue'] and not vp.delivering and (vp.pc() & ~1) == (app_update & ~1):
            coop['queue'].pop(0)()
        else:
            orig_deliver()
    vp.deliver_inputs = deliver

    heaps = {'boot': heap_state(vp)}
    log(f"heap after boot: {heaps['boot']}")
    hits0, ms0 = coop['hits'], vp.ms
    s.run_ms(500)
    upd_rate = (coop['hits'] - hits0) / ((vp.ms - ms0) / 1000.0)
    check('cfw_app_update is executed by the emulated stock main loop', coop['hits'] > hits0,
          f'{coop["hits"] - hits0} calls in {vp.ms - ms0} emulated ms ({upd_rate:.0f}/s)')

    # ---- stock import of the fixtures -----------------------------------------------------------
    n_alloc = len(allocs)
    if not a.from_loaded:
        flows.load_samples(s, list(range(len(FIXTURES))))
    heaps['after_load'] = heap_state(vp)
    log(f"stock sample load: {len(allocs) - n_alloc} fw_operator_new calls; heap {heaps['after_load']}")
    proj = vp.r32(vp.profile['app'] + APP_PATMGR)
    pool = vp.r32(proj + PROJ_POOL)
    ents = vp.r32(pool + POOL_ENTRIES)

    def entry(i):
        e = ents + i * ENTRY_SIZE
        b, en = vp.r32(e), vp.r32(e + 4)
        chans = [vp.r32(b + 4 * k) for k in range((en - b) // 4)] if 0 <= en - b <= 64 else []
        name = bytes(vp.mu.mem_read(e + 0x14, 36)).split(b'\0')[0].decode('latin1')
        rate = struct.unpack('<f', bytes(vp.mu.mem_read(e + 0x10, 4)))[0]
        return dict(addr=e, chans=chans, frames=vp.r32(e + 0xc), rate=rate, name=name)
    found = {}
    for i in range(SLOTS):
        en = entry(i)
        if en['frames'] and en['chans']:
            for n in FIXTURES:
                if en['name'].lower().startswith(n) and n not in found:
                    found[n] = dict(en, slot=i)
    log('pool entries: ' + ', '.join(f"{n}=slot{e['slot']}:{e['name']!r}:{len(e['chans'])}ch:{e['frames']}fr"
                                     f":{e['rate']:.0f}Hz:ch0@{e['chans'][0]:#x}" for n, e in found.items()))
    check('all six fixtures present in the stock pool after stock import', len(found) == len(FIXTURES),
          str(sorted(found)))

    def planar(n):
        import numpy as np
        f = fx[n]
        x = np.frombuffer(f['raw'], '<i2').reshape(-1, f['ch'])
        return [x[:, c].tobytes() for c in range(f['ch'])]
    src_hash = {}
    for n, e in found.items():
        f = fx[n]
        want = planar(n)
        got = [bytes(vp.mu.mem_read(p, 2 * e['frames'])) for p in e['chans']]
        region = sorted({hex(p >> 24 << 24) for p in e['chans']})
        check(f'Route A PCM {n}: {f["ch"]} ch, {f["frames"]} frames, 44100 Hz, planar int16 byte-exact',
              len(got) == f['ch'] and e['frames'] == f['frames'] and abs(e['rate'] - 44100) < 0.5 and got == want,
              f"ch={len(got)} frames={e['frames']} rate={e['rate']} region={region}")
        src_hash[n] = [hashlib.sha256(g).hexdigest() for g in got]

    # ---- Genesis live on the heap ----------------------------------------------------------------
    n_alloc = len(allocs)
    if a.from_loaded:
        gen_ptr = h.ui()
        log(f'(debug resume) Genesis UI object at {gen_ptr:#x}')
    else:
        h.arm()
        h.open_genesis()
        gen_ptr = h.ui()
        g_allocs = allocs[n_alloc:]
        check('Genesis UI object allocated through fw_operator_new (3208 B) and live',
              any(sz == 0xC88 for sz, _ in g_allocs) and gen_ptr != 0,
              f'ptr {gen_ptr:#x}; allocs {[(sz, hex(lr)) for sz, lr in g_allocs]}')
        flows.close_menu(s)
        s.run_ms(300)
        coop_q, coop['queue'] = coop['queue'], []
        from vplay import save_snapshot
        save_snapshot(vp, loaded_snap)
        coop['queue'] = coop_q
    heaps['after_genesis'] = heap_state(vp)

    # ---- harness into emulator-only memory -------------------------------------------------------
    blank = bytes(vp.mu.mem_read(hb, len(hbin)))
    check('emulator-only harness address is erased flash in the emulator (no firmware there)',
          blank == b'\xff' * len(hbin), f'{hb:#x} +{len(hbin)}')
    vp.mu.mem_write(hb, hbin)
    S = {k: v for k, v in hs.items()}

    def call(name, *args):
        try:
            return vp.call_fn(S[name], *args) & 0xFFFFFFFF
        except Exception as ex:
            log(f'FAULT in {name}{tuple(hex(x) for x in args)}: {ex}; {vp.stopped}')
            json.dump(dict(fault=name, args=args, stopped=vp.stopped, checks=results),
                      open(os.path.join(a.out, 'a2e_vdev_fault.json'), 'w'), indent=1, default=str)
            open(os.path.join(a.out, 'a2e_vdev_console.txt'), 'w').write('\n'.join(log_lines) + '\n')
            raise

    def sgn(x):
        return x - (1 << 32) if x & 0x80000000 else x

    def at_update(fn):
        """run fn() inside the next real cfw_app_update call (main-loop cooperative slot)"""
        box = {}
        coop['queue'].append(lambda: box.setdefault('r', fn()))
        for _ in range(2000):
            if 'r' in box:
                return box['r']
            s.run_ms(1)
        raise RuntimeError('cfw_app_update slot not reached')
    lay = {k: at_update(lambda k=k: call('a2e_layout', k)) for k in range(8)}
    log(f'harness layout: ctx={lay[0]} events@{lay[1]} reader@{lay[2]} buf@{lay[3]} session@{lay[4]} '
        f'session_bytes(thumb)={lay[5]} chunk={lay[6]} ev_cap={lay[7]}')

    # ---- the one allocation ----------------------------------------------------------------------
    pre = heap_state(vp)
    n_alloc = len(allocs)
    ctx = at_update(lambda: call('a2e_new'))
    post = heap_state(vp)
    h_allocs = allocs[n_alloc:]
    heaps['before_harness_alloc'], heaps['after_harness_alloc'] = pre, post
    chunk = ((lay[0] + 3) & ~3) + 8
    check('a2e_new: exactly one fw_operator_new call, size = sizeof(ctx), caller in harness',
          len(h_allocs) == 1 and h_allocs[0][0] == lay[0] and hb <= h_allocs[0][1] < hb + len(hbin),
          f'{[(sz, hex(lr)) for sz, lr in h_allocs]}')
    check('returned pointer non-null, 8-byte aligned, in DTCM heap arena, magic written',
          ctx != 0 and ctx % 8 == 0 and HEAP_BASE <= ctx < HEAP_LIMIT and vp.r32(ctx) == 0x41324531,
          f'ctx={ctx:#x}')
    check('heap accounting: one nano-malloc chunk ((size+3)&~3)+8 consumed (sbrk or free list)',
          (post['sbrk_used'] - pre['sbrk_used']) + (pre['free_list_bytes'] - post['free_list_bytes']) == chunk,
          f'chunk={chunk} sbrk {pre["heap_end"]:#x}->{post["heap_end"]:#x} free {pre["free_list_bytes"]}->'
          f'{post["free_list_bytes"]}')
    check('ctx does not overlap Genesis UI object', not (gen_ptr <= ctx < gen_ptr + 0xC88)
          and not (ctx <= gen_ptr < ctx + lay[0]), f'genesis {gen_ptr:#x} ctx {ctx:#x}')

    # ---- instruction count / stack depth of one cooperative step ---------------------------------
    meas = dict(insns=0, min_sp=0xFFFFFFFF)

    def count(mu, addr, size, _):
        meas['insns'] += 1
        sp = mu.reg_read(A.UC_ARM_REG_SP)
        if sp < meas['min_sp']:
            meas['min_sp'] = sp

    def host(n, sq, eq):
        out = subprocess.run([a.host_ref, os.path.join(a.fixtures, n + '.raw'), str(fx[n]['ch']), str(sq), str(eq)],
                             check=True, capture_output=True, text=True).stdout.split('\n')
        fr, st, en, cs, ne = map(int, out[0].split())
        evs = [tuple(int(t, 16) if k == 3 else int(t) for k, t in enumerate(l.split()[1:])) for l in out[1:] if l]
        return dict(frames=fr, start=st, end=en, checksum=cs, events=evs)

    def emu_events():
        n = vp.r32(ctx + 4)
        out = []
        for i in range(n):
            b = bytes(vp.mu.mem_read(ctx + lay[1] + 12 * i, 12))
            fr, midi, vel = struct.unpack_from('<IBB', b)
            out.append((fr, midi, vel, struct.unpack_from('<I', b, 8)[0]))
        return out

    def job(n, sq=0, eq=32768, gen=0, per_update=4, measure=False, interrupt=None):
        e = found[n]
        r = at_update(lambda: sgn(call('a2e_bind_pool', ctx, e['addr'], sq, eq, gen)))
        if r != 0:
            return dict(bind=r)
        updates, status, hk = 0, 0, None
        sp0 = None
        while True:
            if interrupt and updates == interrupt[0]:
                at_update(lambda: call(interrupt[1], ctx))
            if measure and updates == 0:
                hk = vp.mu.hook_add(UC_HOOK_CODE, count, begin=hb, end=hb + len(hbin))
            status = at_update(lambda: sgn(call('a2e_step', ctx, per_update)))
            if measure and updates == 0:
                vp.mu.hook_del(hk)
                sp0 = coop['sp'][-1]
            updates += 1
            if status != 0:
                break
        return dict(bind=0, status=status, updates=updates, ev=emu_events(), checksum=vp.r32(ctx + 8),
                    frames=vp.r32(ctx + 20), start=vp.r32(ctx + 28), end=vp.r32(ctx + 32),
                    channels=vp.r32(ctx + 24), phase=at_update(lambda: call('a2e_phase', ctx)) & 0xFF, sp0=sp0)

    cases = [(n, 0, 32768) for n in FIXTURES] + [
        ('a2e_ramp_mono', 8192, 24576), ('a2e_ramp_mono', 1, 32767), ('a2e_ramp_mono', 16384, 32768),
        ('a2e_ramp_st', 8192, 30000), ('a2e_imp_mono', 0, 16384), ('a2e_rhy_clean', 4096, 28672),
        ('a2e_rhy_st', 4096, 28672)]
    case_rows = []
    first = True
    for n, sq, eq in cases:
        r = job(n, sq, eq, measure=first)
        ref = host(n, sq, eq)
        if first:
            per_chunk = meas['insns'] / 4
            stack = r['sp0'] - 0x80 - meas['min_sp']
            log(f'cooperative step ({n}, 4 x 256-frame chunks): {meas["insns"]} harness instructions '
                f'({per_chunk:.0f}/chunk); harness stack depth {stack} B below the call frame; '
                f'main-loop SP at cfw_app_update {r["sp0"]:#x} ({r["sp0"] - HEAP_LIMIT} B above the heap limit)')
            meas['per_chunk'], meas['stack'], meas['sp_update'] = per_chunk, stack, r['sp0']
            first = False
        ev_exact = r.get('ev') == ref['events']
        ev_frames = [x[:3] for x in r.get('ev', [])] == [x[:3] for x in ref['events']]
        ok = (r.get('status') == 1 and r['start'] == ref['start'] and r['end'] == ref['end']
              and r['checksum'] == ref['checksum'] and r['frames'] == ref['end'] - ref['start'] and ev_frames)
        case_rows.append(dict(fixture=n, start_q15=sq, end_q15=eq, start=r.get('start'), end=r.get('end'),
                              frames=r.get('frames'), updates=r.get('updates'), checksum_emu=r.get('checksum'),
                              checksum_host=ref['checksum'], events_emu=len(r.get('ev', [])),
                              events_host=len(ref['events']), events_bit_exact=ev_exact,
                              phase_after=r.get('phase')))
        check(f'firmware-backed {n} [{sq},{eq}) -> frames [{r.get("start")},{r.get("end")}): reader checksum = host, '
              f'events (onset/midi/velocity) = host', ok,
              f'{len(r.get("ev", []))} events, conf bit-exact={ev_exact}, {r.get("updates")} app_update slots')

    # ---- invalidate / cancel / reuse -------------------------------------------------------------
    r = job('a2e_ramp_mono', interrupt=(2, 'a2e_invalidate'))
    check('invalidate (generation bump) mid-analysis: step returns STALE (-3), session back to READY',
          r['status'] == -3 and r['phase'] == 1, f"status {r['status']} phase {r['phase']} after {r['updates']} slots")
    r = job('a2e_rhy_clean', interrupt=(3, 'a2e_cancel'))
    check('cancel mid-analysis: step returns CANCEL (-2), session back to READY',
          r['status'] == -2 and r['phase'] == 1, f"status {r['status']} phase {r['phase']}")
    ref = host('a2e_rhy_clean', 0, 32768)
    runs = [job('a2e_rhy_clean') for _ in range(3)]
    check('reuse after STALE and CANCEL: 3 further full analyses on the same ctx, all = host',
          all(x['status'] == 1 and [e[:3] for e in x['ev']] == [e[:3] for e in ref['events']]
              and x['checksum'] == ref['checksum'] for x in runs), str([len(x['ev']) for x in runs]))
    total_harness_allocs = [x for x in allocs if hb <= x[1] < hb + len(hbin)]
    check('allocation count constant: one harness fw_operator_new over the whole experiment',
          len(total_harness_allocs) == 1, str(total_harness_allocs))
    unchanged = all([hashlib.sha256(bytes(vp.mu.mem_read(p, 2 * e['frames']))).hexdigest() for p in e['chans']]
                    == src_hash[n] for n, e in found.items())
    check('source PCM untouched (SHA-256 of every pool channel buffer before = after)', unchanged)
    heaps['end'] = heap_state(vp)
    check('emulator still running, no fault', not vp.stopped, str(vp.stopped))

    res = dict(ppf=os.path.abspath(a.ppf), ppf_sha256=hashlib.sha256(open(a.ppf, 'rb').read()).hexdigest(),
               harness_base=hb, harness_size=len(hbin), layout=lay, cfw_app_update=app_update,
               app_update_rate_per_s=upd_rate, heaps=heaps, genesis_ptr=gen_ptr, ctx=ctx,
               harness_allocs=total_harness_allocs, measure=meas, cases=case_rows,
               pool={n: dict(slot=e['slot'], name=e['name'], channels=len(e['chans']), frames=e['frames'],
                             rate=e['rate'], ch_ptrs=[hex(p) for p in e['chans']]) for n, e in found.items()},
               checks=[dict(name=n, ok=o, detail=dt) for n, o, dt in results],
               passed=sum(o for _, o, _ in results), total=len(results), wall_s=time.time() - t0)
    json.dump(res, open(os.path.join(a.out, 'a2e_vdev_results.json'), 'w'), indent=1, default=str)
    log(f"{res['passed']}/{res['total']} passed")
    open(os.path.join(a.out, 'a2e_vdev_console.txt'), 'w').write('\n'.join(log_lines) + '\n')
    return 0 if res['passed'] == res['total'] else 1


if __name__ == '__main__':
    sys.exit(main())
