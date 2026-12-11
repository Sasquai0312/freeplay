#!/usr/bin/env python3
"""A2G firmware-backed Audio lab workflow on the virtual Play+ (Unicorn running the authentic stock
1.3.0 image patched with the A2G F6g candidate: G6D + Genesis Audio lab, strategy A allocation, C1
codegen). Emulator-only evidence. Derived from research/audio_lab_a2f/tools/a2f_audio_lab_vdev.py; the
only changes: the Audio lab allocation is now _malloc_r(_impure_ptr, 1256) called from the CFW
extension, so _malloc_r entries whose caller lies in the extension window are recorded as allocations
(operator new calls are recorded as before), one check that the session object came from that path,
two authentic native pool changes while a cancelled session exists (§14): a stock import (then every
fixture and the new entry are re-analysed) and the stock "Delete Unused Samples" (then every former
fixture slot is re-analysed), and the snapshot/output names. Menus are reached with single encoder
detents (menus remember their row), and the display-command log cap is raised so late text checks see
the screen.

Drives the real UI only (pads, buttons, encoder) through the stock main loop:
  stock import of the A2E fixtures -> Menu > Genesis -> Lab+ to "Audio" -> choose the Sample slot
  -> Click (bounded analysis in cfw_genesis_tick slices, progress) -> shared Genesis preview,
then: preview events vs the S1 engine reference, destination untouched, no Apply and no native edit,
explicit Apply confirmation through an offline boundary at genesis_midi_apply_ex (returns OCCUPIED
from the entry, so the native writer never runs), Back, progress, cancel, input swallowing, read
failure (empty slot), invalidation (fault injection on the pool entry's frame count only, restored
afterwards), leaving Genesis from a running analysis, repeated analyses of every fixture, one Audio
lab allocation in total, thread-mode allocation audit, source PCM untouched.

Native Apply never executes. Never writes PCM. The only emulator memory written by the harness is
the pool entry frame count during the invalidation case (restored). The stock deletion runs on the
virtual card's synthetic fixtures, after the PCM audit. Progress, cancel, invalidation and
exit cases pace genesis_audio_step (one real call per 60 emulated ms) so the RUN state lasts long
enough to draw and to receive input; paced results are checked equal to unpaced ones.

usage: a2g_audio_lab_vdev.py F6_PPF --fixtures DIR --out DIR   (link.map next to the .ppf)"""
import argparse
import hashlib
import json
import os
import struct
import sys
import time

import numpy as np
from unicorn import arm_const as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(ROOT, 'cfw', 'vdev'), os.path.join(ROOT, 'cfw', 'tests'),
                os.path.join(ROOT, 'cfw', 'tools'), os.path.join(ROOT, 'research', 'g5c_2', 'diagnostics'),
                os.path.join(ROOT, 'research', 'audio_lab_a2f', 'tests')]

FW_NEW = 0x600AAB64
MALLOC = 0x60150BF4
EXT_LO, EXT_HI = 0x60190B00, 0x60190B00 + 65536
NANO_FREE_LIST = 0x20039B54
APP_PATMGR, PROJ_POOL, PROJ_TEMPO = 0x4430, 0x418, 0x1F0
POOL_ENTRIES, ENTRY_SIZE, SLOTS = 4, 0x38, 255
BOOT_MS = 23000
FIXTURES = ['a2e_imp_mono', 'a2e_ramp_mono', 'a2e_ramp_st', 'a2e_rhy_clean', 'a2e_rhy_hard', 'a2e_rhy_st']
BTN_BACK, BTN_TOP, BTN_BOT, BTN_CLICK = 7, 0, 3, 6
LAB_AUDIO = 7
MENU_SAMPLES_DELETE_UNUSED = 3  # Samples submenu: View Sample Pool, Load Sample Pack, Load Files or Folders, Delete Unused
ST = {0: 'CFG', 1: 'PREV', 2: 'ERR', 3: 'CONFIRM', 4: 'RUN'}
OFF_ST, OFF_LAB, OFF_TRACK, OFF_LEN, OFF_DENS, OFF_GATE, OFF_ROOT = 4, 5, 7, 8, 9, 10, 11
OFF_VMIN, OFF_VMAX, OFF_NEV, OFF_EVENTS = 14, 15, 29, 464
OFF_ASRC, OFF_AUDIO = 3206, 3208
GA_PHASES = ['IDLE', 'RUN', 'DONE', 'ERR_READ', 'ERR_CHANGED', 'ERR_ENGINE', 'CANCELLED']
GA_SIZE = 1256


def free_list(vp):
    p, out = vp.r32(NANO_FREE_LIST), []
    while p and len(out) < 4096:
        out.append(vp.r32(p))
        p = vp.r32(p + 4)
    return dict(chunks=len(out), bytes=sum(out), largest=max(out or [0]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ppf')
    ap.add_argument('--fixtures', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--g6d', default='/tmp/freeplay-g6d')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    work = os.environ.setdefault('VPLAY_DIR', '/tmp/a2g-r2-vplay')
    os.makedirs(work, exist_ok=True)
    log_lines, results = [], []

    def log(msg):
        print(msg, flush=True)
        log_lines.append(msg)

    def check(name, ok, detail=''):
        results.append((name, bool(ok), str(detail)))
        log(f"{'PASS' if ok else 'FAIL'} {name}" + (f': {detail}' if detail != '' else ''))

    syms = {}
    for line in open(os.path.join(os.path.dirname(os.path.abspath(a.ppf)), 'link.map')):
        p = line.split()
        if len(p) >= 2 and p[0].startswith('0x'):
            syms[p[-1]] = int(p[0], 16)
    fx = {}
    for line in open(os.path.join(a.fixtures, 'manifest.txt')):
        if not line.startswith('#'):
            n, ch, fr, _, _ = line.split()
            fx[n] = dict(ch=int(ch), frames=int(fr), raw=open(os.path.join(a.fixtures, n + '.raw'), 'rb').read())

    snap = os.path.join(work, os.path.basename(a.ppf) + '.a2g.boot.snap')
    t0 = time.time()
    if not os.path.exists(snap):
        import boot
        import stage
        if not os.path.exists(os.path.join(ROOT, 'rebuild', 'export', 'functions.tsv')):
            boot.fnnames = lambda: hex
        files = {f'/Samples/{n}.wav': open(os.path.join(a.fixtures, n + '.wav'), 'rb').read() for n in FIXTURES}
        log('booting the F6 candidate with the A2E fixtures on the card (one-off) ...')
        _, reason = stage.stage(a.ppf, None, snap, insns=BOOT_MS * 100_000, seconds=3600, quiet=True, sd_files=files)
        log(f'boot stage ended: {reason}; {time.time() - t0:.0f}s')
    import g5c2_interact

    class H(g5c2_interact.H):
        """The G6D harness rejects lab >= 7 when locating the UI object; A2F adds lab 7 (Audio)."""
        def ui(self):
            magic = struct.pack('<I', g5c2_interact.GN_MAGIC)
            for lo, size in ((0x20000000, 0x80000), (0x20200000, 0x80000)):
                blob = bytes(self.vp.mu.mem_read(lo, size))
                i = blob.find(magic)
                while i >= 0:
                    b = blob[i:i + 16]
                    if b[4] <= 4 and b[5] <= LAB_AUDIO and b[6] < 48 and b[7] < 16 and 1 <= b[8] <= 64:
                        self.base = lo + i
                        return self.base
                    i = blob.find(magic, i + 4)
            self.base = 0
            return 0
    import flows
    h = H(a.ppf, snap)
    d, s, vp = h.d, h.d.s, h.vp
    vp.eve.max_log = 2_000_000  # the 20 000 default fills before the import case; marks then see no text

    allocs, mallocs, edits, applies, ticks = [], [], [0], [0], [0]
    ext_mallocs = []                              # (size, lr, ipsr, reent) for _malloc_r called from the extension
    trace = []                                    # (ms, pos, limit, phase) at each cfw_genesis_tick in ST_RUN
    pacer = dict(k=0, last=-10 ** 9, real=0, held=0)

    def on_new(v):
        allocs.append((v.mu.reg_read(A.UC_ARM_REG_R0) & 0xFFFFFFFF, v.mu.reg_read(A.UC_ARM_REG_LR) & 0xFFFFFFFF,
                       v.ipsr))

    def on_tick(v):
        ticks[0] += 1
        if h.base and v.mu.mem_read(h.base + OFF_ST, 1)[0] == 4:
            p = v.r32(h.base + OFF_AUDIO)
            trace.append((v.ms, v.r32(p + 20), v.r32(p + 24), v.mu.mem_read(p + 33, 1)[0]))

    def on_step(v):
        """Pacing harness (only when k > 0): between real calls, return GA_RUN without processing so that
        the RUN state lasts long enough to be drawn and to receive UI input. Real calls are unchanged."""
        if pacer['k'] and v.ms - pacer['last'] < pacer['k']:
            pacer['held'] += 1
            v.mu.reg_write(A.UC_ARM_REG_R0, 1)
            v.mu.reg_write(A.UC_ARM_REG_PC, v.mu.reg_read(A.UC_ARM_REG_LR))
            return
        pacer['last'] = v.ms
        pacer['real'] += 1

    vp.hook_addr(FW_NEW, on_new)
    def on_malloc(v):
        mallocs.append(v.ipsr)
        lr = v.mu.reg_read(A.UC_ARM_REG_LR) & 0xFFFFFFFE
        if EXT_LO <= lr < EXT_HI:
            sz = v.mu.reg_read(A.UC_ARM_REG_R1) & 0xFFFFFFFF
            allocs.append((sz, lr, v.ipsr))
            ext_mallocs.append((sz, lr, v.ipsr, v.mu.reg_read(A.UC_ARM_REG_R0) & 0xFFFFFFFF))

    vp.hook_addr(MALLOC, on_malloc)
    vp.hook_addr(syms['cfw_genesis_tick'], on_tick)
    vp.hook_addr(syms['genesis_audio_step'], on_step)
    boundary = dict(on=False, calls=[])

    def on_apply(v):
        """Offline non-mutating Apply boundary. Off: count native Apply entries (must stay 0). On: return
        GEN_MIDI_ERR_OCCUPIED from the entry, before any instruction of the native writer runs, and record
        what the shared Apply path handed over (track, events)."""
        if not boundary['on']:
            applies[0] += 1
            return
        mu = v.mu
        trk_, evp, n = mu.reg_read(A.UC_ARM_REG_R1), mu.reg_read(A.UC_ARM_REG_R3), v.r32(mu.reg_read(A.UC_ARM_REG_SP))
        boundary['calls'].append((trk_, n, bytes(mu.mem_read(evp, 12 * n)) if n <= 64 else b''))
        mu.reg_write(A.UC_ARM_REG_R0, (-8) & 0xFFFFFFFF)
        mu.reg_write(A.UC_ARM_REG_PC, mu.reg_read(A.UC_ARM_REG_LR))

    vp.hook_addr(syms['genesis_midi_apply_ex'], on_apply)
    vp.hook_addr(syms['cfw_edit_begin'], lambda v: edits.__setitem__(0, edits[0] + 1))
    log('hooks: fw_operator_new, _malloc_r (extension callers recorded as allocations), cfw_genesis_tick, '
        'genesis_audio_step, cfw_edit_begin, '
        'genesis_midi_apply_ex')
    s.run_ms(300)
    n0 = len(allocs)
    flows.load_samples(s, list(range(len(FIXTURES))))
    log(f'stock import: {len(allocs) - n0} fw_operator_new calls; free list {free_list(vp)}')
    app = vp.profile['app']
    proj = vp.r32(app + APP_PATMGR)
    ents = vp.r32(vp.r32(proj + PROJ_POOL) + POOL_ENTRIES)
    tempo = struct.unpack('<f', bytes(vp.mu.mem_read(proj + PROJ_TEMPO, 4)))[0]

    def entry(i):
        e = ents + i * ENTRY_SIZE
        b, en = vp.r32(e), vp.r32(e + 4)
        chans = [vp.r32(b + 4 * k) for k in range((en - b) // 4)] if 0 <= en - b <= 64 else []
        name = bytes(vp.mu.mem_read(e + 0x14, 36)).split(b'\0')[0].decode('latin1')
        return dict(addr=e, chans=chans, frames=vp.r32(e + 0xc), name=name)
    slots = {}
    for i in range(SLOTS):
        en = entry(i)
        if en['frames'] and en['chans']:
            for n in FIXTURES:
                if en['name'].lower().startswith(n) and n not in slots:
                    slots[n] = dict(en, slot=i)
    empty = next(i for i in range(SLOTS) if not entry(i)['frames'])
    check('fixtures imported by the stock importer', len(slots) == len(FIXTURES),
          {n: v['slot'] for n, v in slots.items()})

    def pcm_hash():
        hs = hashlib.sha256()
        for n in FIXTURES:
            for p in slots[n]['chans']:
                hs.update(bytes(vp.mu.mem_read(p, 2 * slots[n]['frames'])))
        return hs.hexdigest()
    pcm0 = pcm_hash()
    log(f'project tempo {tempo} BPM; empty pool slot {empty}')

    h.arm()
    h.open_genesis()
    base = h.ui()
    check('Genesis open, UI object found', base != 0, f'{base:#x}')
    trk = h.u8(OFF_TRACK)
    dest0 = h.notes(64)
    for _ in range(10):
        if h.u8(OFF_LAB) == LAB_AUDIO:
            break
        h.tap(BTN_TOP, 160)
    check('Lab+ reaches the Audio lab (lab 7) through the stock button path',
          h.u8(OFF_LAB) == LAB_AUDIO and 'Audio' in h.texts()[-60:], h.u8(OFF_LAB))
    h.shot(os.path.join(a.out, '01_audio_lab_config.png'))
    found = h.focus('Sample', limit=60)
    check('Shift+Turn reaches the "Sample" parameter (Seed and Scale hidden in this lab)', found)

    def choose(slot):
        # focus() trusts redrawn text; a turn that lands on another parameter leaves ASRC unchanged
        for _ in range(3):
            h.turns(slot - h.u8(OFF_ASRC))
            if h.u8(OFF_ASRC) == slot:
                break
            h.focus('Sample', limit=60)
        return h.u8(OFF_ASRC)

    def progress_of(seen):
        return [int(seen[k + 1]) for k in range(len(seen) - 1) if seen[k] == 'Analyzing' and seen[k + 1].isdigit()]

    def press(btn, hold_ms=60):
        h.vp.inputs.button(btn, 0)
        s.run_ms(hold_ms)
        h.vp.inputs.button(btn, 1)

    def analyse(pace_ms=0, settle_ms=200):
        """Click, let the stock main loop run cfw_genesis_tick until the RUN state ends."""
        m, t0, n_alloc = h.mark(), len(trace), len(allocs)
        pacer.update(k=pace_ms, last=-10 ** 9, real=0, held=0)
        press(BTN_CLICK)
        guard = 0
        while h.u8(OFF_ST) == 4 and guard < 2000:
            s.run_ms(20)
            guard += 1
        s.run_ms(settle_ms)
        pacer['k'] = 0
        n = h.u8(OFF_NEV)
        evs = [struct.unpack_from('<IBBBBI', h.rb(OFF_EVENTS, 12 * n), 12 * k) for k in range(n)]
        return dict(state=ST.get(h.u8(OFF_ST), h.u8(OFF_ST)), events=evs, toasts=h.since(m),
                    trace=trace[t0:], progress=progress_of(h.since(m)), new_allocs=allocs[n_alloc:],
                    real_steps=pacer['real'], held=pacer['held'])

    def start_paced(pace_ms, run_ms):
        """Click and stay inside the RUN state (paced) for run_ms; returns the cmd-log mark."""
        m = h.mark()
        pacer.update(k=pace_ms, last=-10 ** 9, real=0, held=0)
        press(BTN_CLICK)
        s.run_ms(run_ms)
        return m

    import s1_arm_unicorn as s1
    import ga_session_unicorn as ga
    os.makedirs(os.path.join(a.out, 'ref'), exist_ok=True)
    rcode, rsyms, _ = s1.build(a.g6d, os.path.join(a.out, 'ref'), 's1')
    ref_m = s1.Machine(rcode, rsyms)

    def expected(name):
        f = fx[name]
        sens = float(np.float32(h.u8(OFF_DENS)) / np.float32(100.0))
        vel, _, _ = ga.reference(ref_m, f['raw'], f['ch'], f['frames'], 44100, h.u8(OFF_LEN), tempo, sens)
        vmin, vmax, root, gate = h.u8(OFF_VMIN), h.u8(OFF_VMAX), h.u8(OFF_ROOT), h.u8(OFF_GATE)
        dur = max(1, (480 * gate + 50) // 100)
        return [(i * 480, root, min(max(v, vmin), vmax), 0, 0, dur) for i, v in enumerate(vel) if v]

    def phase():
        return GA_PHASES[vp.mu.mem_read(vp.r32(base + OFF_AUDIO) + 33, 1)[0]]

    def reenter_audio_lab():
        """h.open_genesis, but reaching the menu top with single detents (see stock_import)."""
        flows.close_menu(s)
        vp.w32(h.d.sel + 0x0C, 1 << g5c2_interact.MIDI)
        flows.open_menu(s)
        s.run_ms(180)
        for _ in range(24):
            s.turn(-1, after_ms=60)
        for _ in range(g5c2_interact.MENU_GENESIS):
            s.turn(1, after_ms=120)
        s.tap(flows.BTN_ENTER, after_ms=350)
        s.run_ms(250)
        h.ui()
        for _ in range(10):
            if h.u8(OFF_LAB) == LAB_AUDIO:
                break
            h.tap(BTN_TOP, 160)
        h.focus('Sample', limit=60)

    # ---- main analysis on the clean rhythm fixture (unpaced: the firmware's own tick rate) --------
    got = choose(slots['a2e_rhy_clean']['slot'])
    check('Sample parameter selects the pool slot of a2e_rhy_clean', got == slots['a2e_rhy_clean']['slot'],
          f"{got} shows {[x for x in h.texts()[-12:] if 'a2e' in x][-1:]}")
    fl_before = free_list(vp)
    r = analyse()
    sess = vp.r32(base + OFF_AUDIO)
    tr = r['trace']
    lim = tr[0][2] if tr else 0
    steps_ok = bool(tr) and all(b[1] - a_[1] in (0, 1024) for a_, b in zip(tr, tr[1:])) and tr[0][1] == 0
    check('Click starts a bounded analysis: RUN for ceil(limit/1024) ticks of 4 x 256 frames, then the preview',
          steps_ok and r['state'] == 'PREV' and len(tr) == -(-lim // 1024),
          f"limit {lim} frames, {len(tr)} RUN ticks, pos {[t[1] for t in tr[:4]]}..{tr[-1][1] if tr else None}, "
          f"{tr[-1][0] - tr[0][0] if tr else 0} emulated ms (emulator tick rate, not device time)")
    check('exactly one Audio lab allocation (_malloc_r 1256 B from the extension, thread mode, after the pre-check)',
          len(r['new_allocs']) == 1 and r['new_allocs'][0][0] == GA_SIZE and r['new_allocs'][0][2] == 0 and sess,
          f"{[(sz, hex(lr), ipsr) for sz, lr, ipsr in r['new_allocs']]} -> {sess:#x}; free list before {fl_before} "
          f"after {free_list(vp)}")
    exp = expected('a2e_rhy_clean')
    check('preview events equal the S1 engine reference (tick, note, velocity, duration)', r['events'] == exp,
          f"{len(r['events'])} events; first {r['events'][:3]}")
    h.shot(os.path.join(a.out, '02_audio_lab_preview.png'))
    check('preview isolation: destination steps unchanged, no native edit, no Apply executed',
          h.notes(64) == dest0 and edits[0] == 0 and applies[0] == 0, f'edits {edits[0]} applies {applies[0]}')
    boundary['on'] = True
    m = h.mark()
    press(BTN_BOT)
    s.run_ms(250)
    conf = ST.get(h.u8(OFF_ST)), 'Replace? Apply again' in h.since(m)
    h.shot(os.path.join(a.out, '03_audio_lab_apply_confirmation.png'))
    m2 = h.mark()
    press(BTN_BACK)
    s.run_ms(250)
    back = ST.get(h.u8(OFF_ST)), 'Replace cancelled' in h.since(m2)
    boundary['on'] = False
    bc = boundary['calls']
    handed = [struct.unpack_from('<IBBBBI', bc[0][2], 12 * k) for k in range(bc[0][1])] if bc else []
    check('explicit Apply confirmation through the shared Apply path (offline boundary at genesis_midi_apply_ex '
          'returns OCCUPIED; native writer never runs): Bottom -> "Replace?" confirm, Back -> "Replace cancelled"',
          conf == ('CONFIRM', True) and back == ('PREV', True) and len(bc) == 1 and bc[0][0] == trk
          and handed == r['events'] and edits[0] == 0 and applies[0] == 0 and h.notes(64) == dest0,
          f'confirm {conf}, after Back {back}, boundary calls {[(c[0], c[1]) for c in bc]}, '
          f'handed events = preview {handed == r["events"]}')
    h.tap(BTN_BACK)
    check('Back leaves the preview without modification', ST.get(h.u8(OFF_ST)) == 'CFG' and h.notes(64) == dest0)

    # ---- progress (paced: one real step per 60 emulated ms, longer than REDRAW_MS) -----------------
    r = analyse(pace_ms=60)
    check('progress: "Analyzing" with a rising percentage and "Back: cancel" drawn while running; result '
          'unchanged by pacing', len(set(r['progress'])) >= 3 and r['progress'] == sorted(r['progress'])
          and 'Back: cancel' in r['toasts'] and r['events'] == exp and not r['new_allocs'],
          f"percent drawn {sorted(set(r['progress']))[:8]}..; real steps {r['real_steps']}, held {r['held']}")
    h.tap(BTN_BACK)

    # ---- cancel through the UI (Back while running) -----------------------------------------------
    choose(slots['a2e_rhy_st']['slot'])
    n_alloc = len(allocs)
    m = start_paced(60, 400)
    running, pos = ST.get(h.u8(OFF_ST)), vp.r32(sess + 20)
    h.shot(os.path.join(a.out, '04_audio_lab_analyzing.png'))
    press(BTN_BACK)
    s.run_ms(200)
    pacer['k'] = 0
    check('Back during analysis cancels it (state CFG, "Cancelled", session CANCELLED, no allocation)',
          running == 'RUN' and ST.get(h.u8(OFF_ST)) == 'CFG' and 'Cancelled' in h.since(m) and phase() == 'CANCELLED'
          and len(allocs) == n_alloc and 0 < pos < vp.r32(sess + 24),
          f'{running} at pos {pos}/{vp.r32(sess + 24)} -> {ST.get(h.u8(OFF_ST))}, phase {phase()}')
    start_paced(60, 200)
    for btn in (BTN_CLICK, BTN_TOP, BTN_BOT):
        press(btn)
    h.turns(3)
    still = ST.get(h.u8(OFF_ST)), h.u8(OFF_LAB), h.u8(OFF_ASRC)
    press(BTN_BACK)
    s.run_ms(200)
    pacer['k'] = 0
    check('input other than Back is swallowed while running (Click, Lab+, Bottom, turns: no change)',
          still == ('RUN', LAB_AUDIO, slots['a2e_rhy_st']['slot']) and len(allocs) == n_alloc
          and ST.get(h.u8(OFF_ST)) == 'CFG', f'state/lab/slot while running {still}')

    # ---- read failure (empty slot) -----------------------------------------------------------------
    choose(empty)
    m = h.mark()
    press(BTN_CLICK)
    s.run_ms(200)
    check('read failure: empty pool slot -> "No sample", error state, no analysis, no allocation',
          ST.get(h.u8(OFF_ST)) == 'ERR' and 'No sample' in h.since(m) and len(allocs) == n_alloc,
          f"{ST.get(h.u8(OFF_ST))}")
    h.tap(BTN_BACK)

    # ---- invalidation (fault injection on the entry's frame count only, restored) -----------------
    tgt = slots['a2e_rhy_hard']
    choose(tgt['slot'])
    m = start_paced(60, 200)
    was = ST.get(h.u8(OFF_ST))
    vp.w32(tgt['addr'] + 0xc, tgt['frames'] - 1)
    s.run_ms(200)
    vp.w32(tgt['addr'] + 0xc, tgt['frames'])
    pacer['k'] = 0
    check('invalidation: source entry changed mid-analysis -> "Sample changed", error state, session ERR_CHANGED',
          was == 'RUN' and ST.get(h.u8(OFF_ST)) == 'ERR' and 'Sample changed' in h.since(m)
          and phase() == 'ERR_CHANGED', f"{was} -> {ST.get(h.u8(OFF_ST))}, phase {phase()}")
    h.tap(BTN_BACK)

    # ---- exit without modification through the UI (Back cancels, Back leaves Genesis) -------------
    wm = h.wmode()
    choose(slots['a2e_rhy_st']['slot'])
    start_paced(60, 200)
    was = ST.get(h.u8(OFF_ST))
    press(BTN_BACK)
    s.run_ms(150)
    pacer['k'] = 0
    press(BTN_BACK)
    s.run_ms(400)
    check('exit during analysis: Back (cancel) then Back leaves Genesis; destination unchanged, no edit/Apply',
          was == 'RUN' and h.wmode() != wm and phase() == 'CANCELLED' and h.notes(64) == dest0
          and edits[0] == 0 and applies[0] == 0, f'view mode {wm} -> {h.wmode()}')
    reenter_audio_lab()
    check('re-entering Genesis keeps the Audio lab, the Sample choice and the one session object',
          h.u8(OFF_LAB) == LAB_AUDIO and vp.r32(h.base + OFF_AUDIO) == sess, f'{h.base:#x}')

    # ---- repeated analyses of every fixture --------------------------------------------------------
    n_alloc = len(allocs)
    reps = {}
    for n in FIXTURES:
        got = choose(slots[n]['slot'])
        r = analyse()
        e = expected(n)
        ok = got == slots[n]['slot'] and r['events'] == e and (
            r['state'] == 'PREV' if e else r['state'] == 'ERR' and 'No onsets' in r['toasts'])
        reps[n] = dict(ok=ok, slot=got, state=r['state'], events=len(r['events']), expected=len(e))
        h.tap(BTN_BACK)
    check('repeated analyses: every fixture matches the reference (preview, or "No onsets" when none)',
          all(v['ok'] for v in reps.values()), reps)
    check('repeated analyses reuse the one session object (no further allocation)', len(allocs) == n_alloc,
          len(allocs) - n_alloc)

    # ---- authentic native pool change while a cancelled session exists (A2G §14) ------------------
    choose(slots['a2e_rhy_st']['slot'])
    start_paced(60, 200)
    press(BTN_BACK)
    s.run_ms(150)
    pacer['k'] = 0
    ph0, pos0 = phase(), vp.r32(sess + 20)
    press(BTN_BACK)
    s.run_ms(400)
    left = h.wmode() != wm
    ids0 = {n: (entry(slots[n]['slot'])['chans'], entry(slots[n]['slot'])['frames']) for n in FIXTURES}
    n_ext = len(ext_mallocs)
    def stock_import(idx):
        """flows.load_samples for one file, but reaching the top of the menu and of the browser with
        single detents: after Genesis use the menu remembers the Genesis row and one turn(-64) does
        not reach the top, so flows.enter_item would enter Genesis instead of Samples."""
        def enter(index, after_ms):
            for _ in range(24):
                s.turn(-1, after_ms=60)
            for _ in range(index):
                s.turn(1, after_ms=120)
            s.tap(flows.BTN_ENTER, after_ms=after_ms)
        flows.close_menu(s)
        flows.open_menu(s)
        enter(flows.MENU_SAMPLES, 400)
        enter(flows.SAMPLES_LOAD_FILES, 800)
        for _ in range(24):
            s.turn(-1, after_ms=60)
        for _ in range(idx + 1):
            s.turn(1, after_ms=150)
        s.tap(flows.BTN_SOFT3, after_ms=800)
        s.tap(flows.BTN_ENTER, after_ms=800)
        s.tap(flows.BTN_SOFT3, after_ms=500)
        s.tap(flows.BTN_ENTER, after_ms=3000)
        flows.close_menu(s)

    filled0 = {i for i in range(SLOTS) if entry(i)['frames']}
    pool0 = vp.r32(proj + PROJ_POOL), vp.r32(vp.r32(proj + PROJ_POOL) + POOL_ENTRIES)
    m_imp = h.mark()
    stock_import(FIXTURES.index('a2e_rhy_clean'))  # browser rows are the fixtures in name order
    drawn = list(dict.fromkeys(t for t in h.since(m_imp) if t.strip()))
    pool1 = vp.r32(proj + PROJ_POOL), vp.r32(vp.r32(proj + PROJ_POOL) + POOL_ENTRIES)
    ids1 = {n: (entry(slots[n]['slot'])['chans'], entry(slots[n]['slot'])['frames']) for n in FIXTURES}
    moved = sorted(n for n in FIXTURES if ids0[n] != ids1[n])
    for n in FIXTURES:
        slots[n].update(entry(slots[n]['slot']))
    new_slot = sorted({i for i in range(SLOTS) if entry(i)['frames']} - filled0)
    new_names = {i: entry(i)['name'] for i in new_slot}
    new_fx = [i for i in new_slot if entry(i)['name'].lower().startswith('a2e_rhy_clean') and entry(i)['chans']]
    check('native stock import while the session is cancelled and Genesis is closed: the session neither '
          'runs nor reads PCM (phase CANCELLED, position frozen)',
          ph0 == 'CANCELLED' and left and phase() == 'CANCELLED' and vp.r32(sess + 20) == pos0
          and len(ext_mallocs) == n_ext and bool(new_fx),
          f'phase {ph0} -> {phase()}, pos {pos0} -> {vp.r32(sess + 20)}; new pool entries {new_names}; '
          f'existing entries whose identity changed: {moved or "none"}')
    log(f'INFO native import effect: pool/entries {pool0[0]:#x}/{pool0[1]:#x} -> {pool1[0]:#x}/{pool1[1]:#x}; '
        f'new pool slots {new_slot}; text drawn during the import flow {drawn[:40]}')
    import_info = dict(pool_before=pool0, pool_after=pool1, new_entries=new_names, new_fixture_entry=new_fx,
                       filled_before=sorted(filled0), names_before={i: entry(i)['name'] for i in sorted(filled0)},
                       drawn=drawn)
    reenter_audio_lab()
    reps2 = {}
    for n in FIXTURES:
        got = choose(slots[n]['slot'])
        r = analyse()
        e = expected(n)
        ok = got == slots[n]['slot'] and r['events'] == e and (
            r['state'] == 'PREV' if e else r['state'] == 'ERR' and 'No onsets' in r['toasts'])
        reps2[n] = dict(ok=ok, slot=got, state=r['state'], events=len(r['events']), expected=len(e))
        h.tap(BTN_BACK)
    if new_fx:
        got = choose(new_fx[0])
        r = analyse()
        e = expected('a2e_rhy_clean')
        reps2['new entry (a2e_rhy_clean re-imported)'] = dict(
            ok=got == new_fx[0] and r['state'] == 'PREV' and r['events'] == e, slot=got, state=r['state'],
            events=len(r['events']), expected=len(e))
        h.tap(BTN_BACK)
    check('after the native import every fixture and the newly imported entry are bound at begin and match the '
          'reference; same session object, no further allocation',
          all(v['ok'] for v in reps2.values()) and vp.r32(h.base + OFF_AUDIO) == sess and len(ext_mallocs) == n_ext,
          reps2)

    # ---- global audits -----------------------------------------------------------------------------
    audio_allocs = [x for x in allocs if x[0] == GA_SIZE and EXT_LO <= x[1] < EXT_HI]
    check('the Audio lab object came from _malloc_r(_impure_ptr, 1256) called by the extension, not from '
          'operator new', len(ext_mallocs) == 1 and ext_mallocs[0][0] == GA_SIZE and ext_mallocs[0][3] == vp.r32(0x200015E8)
          and ext_mallocs[0][2] == 0,
          [(sz, hex(lr), ipsr, hex(re)) for sz, lr, ipsr, re in ext_mallocs])
    check('Audio lab allocations over the whole experiment: 1', len(audio_allocs) == 1, len(audio_allocs))
    check('every fw_operator_new / malloc call after boot ran in thread mode (IPSR 0)',
          all(x[2] == 0 for x in allocs) and all(i == 0 for i in mallocs),
          f'{len(allocs)} operator new, {len(mallocs)} malloc; non-thread: '
          f'{sum(1 for x in allocs if x[2]) + sum(1 for i in mallocs if i)}')
    check('no native edit and no Apply over the whole experiment', edits[0] == 0 and applies[0] == 0,
          f'edits {edits[0]} applies {applies[0]}')
    check('destination MIDI track unchanged', h.notes(64) == dest0, f'track {trk}')
    check('source PCM byte-identical (SHA-256 over every fixture channel)', pcm_hash() == pcm0)

    # ---- authentic native deletion ("Delete Unused Samples") while a cancelled session exists (A2G §14).
    # After the PCM audit: deleted entries' PCM is no longer the fixtures'. Virtual card, synthetic fixtures only.
    choose(slots['a2e_rhy_st']['slot'])
    start_paced(60, 200)
    press(BTN_BACK)
    s.run_ms(150)
    pacer['k'] = 0
    ph0, pos0 = phase(), vp.r32(sess + 20)
    press(BTN_BACK)
    s.run_ms(400)
    left = h.wmode() != wm
    pool_before = {i: (entry(i)['name'], entry(i)['chans'], entry(i)['frames']) for i in range(SLOTS)
                   if entry(i)['frames']}
    n_ext, n_alloc = len(ext_mallocs), len(allocs)
    flows.close_menu(s)
    flows.open_menu(s)
    m_del = h.mark()
    for index, after in ((flows.MENU_SAMPLES, 400), (MENU_SAMPLES_DELETE_UNUSED, 3000)):
        for _ in range(24):
            s.turn(-1, after_ms=60)
        for _ in range(index):
            s.turn(1, after_ms=120)
        s.tap(flows.BTN_ENTER, after_ms=after)
    flows.close_menu(s)
    drawn_del = list(dict.fromkeys(t for t in h.since(m_del) if t.strip()))
    pool_after = {i: (entry(i)['name'], entry(i)['chans'], entry(i)['frames']) for i in range(SLOTS)
                  if entry(i)['frames']}
    gone = sorted(set(pool_before) - set(pool_after))
    replaced = sorted(i for i in pool_before if i in pool_after and pool_before[i] != pool_after[i])
    check('native "Delete Unused Samples" while the session is cancelled and Genesis is closed: the stock firmware '
          'removes pool entries; the session neither runs nor reads PCM (phase CANCELLED, position frozen)',
          ph0 == 'CANCELLED' and left and phase() == 'CANCELLED' and vp.r32(sess + 20) == pos0
          and len(ext_mallocs) == n_ext and 'Deleting samples' in drawn_del and bool(gone or replaced),
          f'phase {ph0} -> {phase()}, pos {pos0} -> {vp.r32(sess + 20)}; entries before {sorted(pool_before)}, '
          f'after {sorted(pool_after)}; removed {gone}; changed in place {replaced}')
    reenter_audio_lab()
    reps3 = {}
    for i in sorted(set(v['slot'] for v in slots.values()) | set(new_fx)):
        got = choose(i)
        r = analyse()
        now = entry(i)
        fx_now = next((n for n in FIXTURES if now['frames'] and now['chans'] and now['name'].lower().startswith(n)),
                      None)
        if fx_now is None:
            ok = r['state'] == 'ERR' and 'No sample' in r['toasts'] and not r['trace']
            want = 'No sample'
        else:
            e = expected(fx_now)
            ok = r['events'] == e and (r['state'] == 'PREV' if e else r['state'] == 'ERR' and 'No onsets' in r['toasts'])
            want = f'{fx_now} ({len(e)} events)'
        reps3[i] = dict(ok=ok and got == i, slot=got, was=pool_before.get(i, ('',))[0], now=now['name'] or None,
                        want=want, state=r['state'], events=len(r['events']))
        h.tap(BTN_BACK)
    check('after the native deletion every former fixture slot gives "No sample" (no analysis started) or analyses the '
          'entry now in it; never the deleted PCM; same session object, no allocation',
          all(v['ok'] for v in reps3.values()) and vp.r32(h.base + OFF_AUDIO) == sess
          and len(ext_mallocs) == n_ext and all(x[2] == 0 for x in allocs[n_alloc:]), reps3)
    import_info['delete_unused'] = dict(before={i: v[0] for i, v in pool_before.items()},
                                        after={i: v[0] for i, v in pool_after.items()}, drawn=drawn_del)
    check('emulator still running, no fault', not vp.stopped, vp.stopped)
    log(f'cfw_genesis_tick calls observed: {ticks[0]}; free list at end {free_list(vp)}; '
        f'display command log {len(vp.eve.cmd_log)} entries (cap {vp.eve.max_log})')
    npass = sum(ok for _, ok, _ in results)
    log(f'{npass}/{len(results)} passed')
    json.dump(dict(ppf=a.ppf, ppf_sha256=hashlib.sha256(open(a.ppf, 'rb').read()).hexdigest(), tempo=tempo,
                   pacing_note="progress/cancel/invalidation/exit cases pace genesis_audio_step (one real call per 60 emulated ms; held calls return GA_RUN without processing)",
                   checks=[dict(name=n, ok=o, detail=dt) for n, o, dt in results], passed=npass, total=len(results),
                   native_import=import_info),
              open(os.path.join(a.out, 'a2g_audio_lab_vdev.json'), 'w'), indent=1)
    open(os.path.join(a.out, 'a2g_audio_lab_vdev_console.txt'), 'w').write('\n'.join(log_lines) + '\n')
    return 0 if npass == len(results) else 1


if __name__ == '__main__':
    sys.exit(main())
