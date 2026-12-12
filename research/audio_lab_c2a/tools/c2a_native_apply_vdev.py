#!/usr/bin/env python3
"""A2H real native Apply on the virtual Play+ (Unicorn running the authentic stock 1.3.0 image patched
with the frozen A2G F6g candidate). Emulator-only evidence; disposable emulator projects only.

Unlike the A2G R2 walkthrough there is no Apply boundary: Bottom runs the production
genesis_midi_apply_ex, which writes the destination MIDI track through the stock step toggle and step
setters. Every case starts from the same snapshot (stock import of the A2E and A2H fixtures done once
through the stock Samples menu), so cases are independent disposable projects.

Workflow per case: Select source -> Configure -> Analyze (bounded slices) -> Preview -> Confirm Apply
(Bottom; Bottom again for a replace) -> native write -> full readback of all 16 tracks x 64 steps
(on, note, velocity, duration, chord) through the stock step getters, compared with an oracle built
from the S1 engine reference and the documented EMPTY_ONLY / REPLACE_REGION semantics.

Harness writes (documented fixture preparation, never during an Apply): destination pre-population
with the stock fw_step_toggle and the stock step setters (note, velocity, duration, chord lock), the
stock Track Length knob, the project scale/root/filter fields (the same fields and rule as the CFW
Scale page in pages.c), the one-shot diag_fail_at byte the production UI already exposes for fault
injection, and the source frame count during one invalidation case (restored). Never writes PCM.

The write audit hooks the step setters (set/clear-lock), fw_step_toggle, cfw_edit_begin and
genesis_midi_apply_ex, tagging each call with the harness phase, so writes made by Apply are
separated from fixture preparation.

usage: a2i_native_apply_vdev.py F6_PPF --a2e-fixtures DIR --a2h-fixtures DIR --out DIR [--only a,b]"""
import argparse
import hashlib
import json
import os
import re
import struct
import sys
import time
import traceback

import numpy as np
from unicorn import UC_HOOK_MEM_WRITE
from unicorn import arm_const as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'cfw', 'vdev'), os.path.join(ROOT, 'cfw', 'tests'),
                os.path.join(ROOT, 'research', 'audio_lab_a2i', 'tools'),
                os.path.join(ROOT, 'cfw', 'tools'), os.path.join(ROOT, 'research', 'g5c_2', 'diagnostics'),
                os.path.join(ROOT, 'research', 'audio_lab_a2f', 'tests'),
                os.path.join(ROOT, 'research', 'audio_lab_a2g', 'tests')]

FW_NEW, MALLOC = 0x600AAB64, 0x60150BF4
EXT_LO, EXT_HI = 0x60190B00, 0x60190B00 + 65536
APP_PATMGR, PM_PROJECT, PROJ_POOL, PROJ_TEMPO = 0x4430, 0x00, 0x418, 0x1F0
PROJ_SCALE, PROJ_ROOT, PROJ_FILTER = 0x1E4, 0x1E8, 0x1F8
POOL_ENTRIES, ENTRY_SIZE, SLOTS = 4, 0x38, 255
BOOT_MS = 23000
A2E = ['a2e_imp_mono', 'a2e_ramp_mono', 'a2e_ramp_st', 'a2e_rhy_clean', 'a2e_rhy_hard', 'a2e_rhy_st']
A2H = ['a2h_dense', 'a2h_edges', 'a2h_long', 'a2h_multi']
FIXTURES = A2E + A2H                     # browser rows are the files in name order
BTN_BACK, BTN_TOP, BTN_BOT, BTN_CLICK, BTN_PLAY, BTN_SHIFT = 7, 0, 3, 6, 8, 10
LAB_AUDIO, MIDI_T, MIDI_T2, SAMPLE_T = 7, 8, 9, 0
MENU_SAMPLES_DELETE_UNUSED = 3
ST = {0: 'CFG', 1: 'PREV', 2: 'ERR', 3: 'CONFIRM', 4: 'RUN'}
OFF_ST, OFF_LAB, OFF_TRACK, OFF_LEN, OFF_DENS, OFF_GATE, OFF_ROOT = 4, 5, 7, 8, 9, 10, 11
OFF_VMIN, OFF_VMAX, OFF_RECOVERY, OFF_NEV, OFF_APPLIED, OFF_DIAG = 14, 15, 28, 29, 30, 32
OFF_PAGE, OFF_NATIVE, OFF_EVENTS, OFF_ASRC, OFF_AUDIO = 33, 34, 464, 3206, 3208
P_NOTE, P_VEL, P_DUR, P_CHORD = 6, 0, 1, 10
STEP_VT_IS_ON, STEP_VT_SET_PARAM, STEP_VT_GET_PARAM, STEP_VT_CLEAR_LOCK = 0x0C, 0x10, 0x18, 0x30
FW_STEP_TOGGLE = 0x600DE6F1
FAIL_AFTER_FIRST_WRITE, FAIL_MID_EDIT, FAIL_DURING_RESTORE, FAIL_PAGE_EDGE, FAIL_AFTER_CHORD = 4, 5, 7, 8, 13
LPUART4 = 0x40190000
USB_MIDI_TX = 0x600C6688
IRQ_WATCH = [(0x200064C0, 4, 'vector116_gpt1_holder'), (0x20005DF0, 8, 'gpio2_callable_and_owner'),
             (0x20001630, 4, 'reent_sig_func')]
LABELS = {OFF_TRACK: 'Track', OFF_LEN: 'Phrase', OFF_ROOT: 'Root', OFF_DENS: 'Sens', OFF_VMIN: 'V.min',
          OFF_VMAX: 'V.max', OFF_GATE: 'Gate%', OFF_ASRC: 'Sample'}


def u16le(b):
    return struct.unpack('<h', b)[0]


class Case:
    """One disposable emulator project: a fresh session restored from the imported snapshot."""

    def __init__(self, ctx, name):
        import g5c2_interact as gi
        self.ctx, self.name, self.gi = ctx, name, gi

        class H(gi.H):
            pin = None

            def ui(self_):
                if self_.pin:
                    self_.base = self_.pin()
                    return self_.base
                magic = struct.pack('<I', gi.GN_MAGIC)
                for lo, size in ((0x20000000, 0x80000), (0x20200000, 0x80000)):
                    blob = bytes(self_.vp.mu.mem_read(lo, size))
                    i = blob.find(magic)
                    while i >= 0:
                        b = blob[i:i + 16]
                        if b[4] <= 4 and b[5] <= LAB_AUDIO and b[6] < 48 and b[7] < 16 and 1 <= b[8] <= 64:
                            self_.base = lo + i
                            return self_.base
                        i = blob.find(magic, i + 4)
                self_.base = 0
                return 0
        self.h = h = H(ctx.ppf, ctx.import_snap)
        self.d, self.s, self.vp = h.d, h.d.s, h.vp
        self.vp.eve.max_log = 2_000_000
        self.results, self.observations, self.phase = [], [], 'setup'
        self.audit = []          # (phase, kind, track, step, param, value)
        self.apply_entries, self.edit_labels, self.allocs, self.news = [], [], [], []
        self.pacer = dict(k=0, last=-10 ** 9)
        self._step_ids = {}
        self._install_hooks()

    # ---- hooks -----------------------------------------------------------------------------------
    def _install_hooks(self):
        vp, d, syms = self.vp, self.d, self.ctx.syms
        for t in range(16):
            for i in range(64):
                self._step_ids[d.step(t, i)] = (t, i)
        set_fns = {d.vfn(d.step(t, 0), STEP_VT_SET_PARAM) for t in (SAMPLE_T, MIDI_T)}
        clr_fns = {d.vfn(d.step(t, 0), STEP_VT_CLEAR_LOCK) for t in (SAMPLE_T, MIDI_T)}

        def reg(i):
            return vp.mu.reg_read(getattr(A, f'UC_ARM_REG_R{i}')) & 0xFFFFFFFF

        def on_set(v):
            t, i = self._step_ids.get(reg(0), (-1, -1))
            self.audit.append((self.phase, 'set', t, i, reg(1), reg(2) - (1 << 32) if reg(2) >= 1 << 31 else reg(2)))

        def on_clr(v):
            t, i = self._step_ids.get(reg(0), (-1, -1))
            self.audit.append((self.phase, 'clear_lock', t, i, reg(1), None))

        def on_toggle(v):
            self.audit.append((self.phase, 'toggle', reg(1), reg(2), None, None))
        for f in set_fns:
            vp.hook_addr(f, on_set)
        for f in clr_fns:
            vp.hook_addr(f, on_clr)
        vp.hook_addr(FW_STEP_TOGGLE, on_toggle)

        def on_apply(v):
            n = v.r32(v.mu.reg_read(A.UC_ARM_REG_SP))
            sp = v.mu.reg_read(A.UC_ARM_REG_SP)
            self.apply_entries.append(dict(phase=self.phase, track=reg(1), step0=reg(2), n=n,
                                           policy=v.r32(sp + 8), fail_at=v.r32(sp + 16)))
        vp.hook_addr(syms.get('genesis_midi_apply_ex'), on_apply)

        def on_edit(v):
            p = reg(1)
            lab = bytes(v.mu.mem_read(p, 24)).split(b'\0')[0].decode('latin1') if p else ''
            self.edit_labels.append((self.phase, lab))
        vp.hook_addr(syms['cfw_edit_begin'], on_edit)

        def on_malloc(v):
            lr = v.mu.reg_read(A.UC_ARM_REG_LR) & 0xFFFFFFFE
            if EXT_LO <= lr < EXT_HI:
                self.allocs.append((reg(1), v.ipsr))
        vp.hook_addr(MALLOC, on_malloc)

        def on_new(v):
            lr = v.mu.reg_read(A.UC_ARM_REG_LR) & 0xFFFFFFFE
            if EXT_LO <= lr < EXT_HI:
                self.news.append((reg(0), v.ipsr, self.phase))
        vp.hook_addr(FW_NEW, on_new)

        self.watch, self.nvic = [], []
        extra = [(int(x.split(':')[0], 16), int(x.split(':')[1], 16), 'extra') for x in
                 os.environ.get('A2I_WATCH', '').split(',') if x]
        for lo, n, tag in IRQ_WATCH + extra:
            vp.mu.hook_add(UC_HOOK_MEM_WRITE, lambda mu, acc, addr, size, val, _, tag=tag: self.watch.append(
                (self.phase, tag, hex(addr), val & 0xFFFFFFFF, hex(mu.reg_read(A.UC_ARM_REG_PC)),
                 hex(mu.reg_read(A.UC_ARM_REG_LR)))),
                begin=lo, end=lo + n - 1)
        for k in range(1, 8):
            a_ = 0xE000E100 + 4 * k
            prev_rule = vp.write_rules.get(a_)

            def on_iser(v, addr, size, val, prev_rule=prev_rule, k=k):
                self.nvic.append((self.phase, k, val & 0xFFFFFFFF))
                if prev_rule:
                    prev_rule(v, addr, size, val)
            vp.write_rules[a_] = on_iser

        def on_step(v):
            if self.pacer['k'] and v.ms - self.pacer['last'] < self.pacer['k']:
                v.mu.reg_write(A.UC_ARM_REG_R0, 1)
                v.mu.reg_write(A.UC_ARM_REG_PC, v.mu.reg_read(A.UC_ARM_REG_LR))
                return
            self.pacer['last'] = v.ms
        addr=syms.get('genesis_audio_step'); addr and vp.hook_addr(addr, on_step)

    # ---- checks ----------------------------------------------------------------------------------
    def check(self, name, ok, detail=''):
        self.results.append(dict(case=self.name, name=name, ok=bool(ok), detail=detail))
        self.ctx.log(f"{'PASS' if ok else 'FAIL'} [{self.name}] {name}" + (f': {detail}' if detail != '' else ''))
        return ok

    def observe(self, name, detail):
        """A measured fact with no expected value; recorded, never counted as PASS or FAIL."""
        self.observations.append(dict(case=self.name, name=name, detail=detail))
        self.ctx.log(f'OBS  [{self.name}] {name}: {detail}')

    # ---- readback --------------------------------------------------------------------------------
    def read_step(self, t, i):
        d, vp = self.d, self.vp
        st = d.step(t, i)
        on = vp.call_fn(d.vfn(st, STEP_VT_IS_ON), st) & 0xFF
        out = [int(bool(on))]
        for p in (P_NOTE, P_VEL, P_DUR, P_CHORD):
            vp.w32(d.out_word, 0)
            ok = vp.call_fn(d.vfn(st, STEP_VT_GET_PARAM), st, p, d.out_word) & 0xFF
            v = u16le(bytes(vp.mu.mem_read(d.out_word, 2)))
            if p == P_CHORD:
                out.append((0x80 | (v & 0x7F)) if ok else (v & 0x7F))
            else:
                out.append(v if ok else -1)
        return tuple(out)

    def snapshot(self, tracks=range(16)):
        return {t: [self.read_step(t, i) for i in range(64)] for t in tracks}

    def track_lengths(self):
        vp, d = self.vp, self.d
        pv = vp.r32(d.sel + 0x5C)
        out = {}
        for t in range(16):
            trk = vp.call_fn(d.vfn(pv, 0), pv, t)
            out[t] = vp.call_fn(d.vfn(trk, 4), trk) & 0xFFFFFFFF
        return out

    def pcm_hash(self):
        hs = hashlib.sha256()
        for n, e in sorted(self.ctx.slots.items()):
            en = self.entry(e['slot'])
            for p in en['chans']:
                hs.update(bytes(self.vp.mu.mem_read(p, 2 * en['frames'])))
        return hs.hexdigest()

    def entry(self, i):
        vp = self.vp
        proj = vp.r32(vp.profile['app'] + APP_PATMGR)
        ents = vp.r32(vp.r32(proj + PROJ_POOL) + POOL_ENTRIES)
        e = ents + i * ENTRY_SIZE
        b, en = vp.r32(e), vp.r32(e + 4)
        chans = [vp.r32(b + 4 * k) for k in range((en - b) // 4)] if 0 <= en - b <= 64 else []
        name = bytes(vp.mu.mem_read(e + 0x14, 36)).split(b'\0')[0].decode('latin1')
        return dict(addr=e, chans=chans, frames=vp.r32(e + 0xc), name=name)

    # ---- fixture preparation (harness writes; phase 'fixture') ------------------------------------
    def prefill(self, t, i, note, vel, dur, chord=None):
        vp, d = self.vp, self.d
        prev, self.phase = self.phase, 'fixture'
        st = d.step(t, i)
        if not (vp.call_fn(d.vfn(st, STEP_VT_IS_ON), st) & 0xFF):
            vp.call_fn(FW_STEP_TOGGLE, d.sel, t, i)
        for p, v in ((P_NOTE, note), (P_VEL, vel), (P_DUR, dur)):
            vp.call_fn(d.vfn(st, STEP_VT_SET_PARAM), st, p, v)
        if chord is not None:
            vp.call_fn(d.vfn(st, STEP_VT_SET_PARAM), st, P_CHORD, chord)
        self.phase = prev

    def latent_chord(self, t, i, chord):
        """An off step with a locked chord id (what a removed chord step leaves)."""
        vp, d = self.vp, self.d
        prev, self.phase = self.phase, 'fixture'
        st = d.step(t, i)
        if vp.call_fn(d.vfn(st, STEP_VT_IS_ON), st) & 0xFF:
            vp.call_fn(FW_STEP_TOGGLE, d.sel, t, i)
        vp.call_fn(d.vfn(st, STEP_VT_SET_PARAM), st, P_CHORD, chord)
        self.phase = prev

    def toggle(self, t, i):
        prev, self.phase = self.phase, 'fixture'
        self.vp.call_fn(FW_STEP_TOGGLE, self.d.sel, t, i)
        self.phase = prev

    def set_project_scale(self, scale, root):
        vp = self.vp
        pr = vp.r32(vp.profile['app'] + APP_PATMGR + PM_PROJECT)
        vp.w32(pr + PROJ_SCALE, scale)
        vp.w32(pr + PROJ_ROOT, root)
        vp.mu.mem_write(pr + PROJ_FILTER, bytes([1 if scale else 0]))
        return pr

    def unrelated(self):
        """Disposable content outside the destination: MIDI track 9 and sample track 0."""
        for i in range(0, 64, 3):
            self.prefill(MIDI_T2, i, 40 + i % 24, 30 + i, 60)
        for i in range(0, 16, 4):
            self.toggle(SAMPLE_T, i)

    # ---- UI ----------------------------------------------------------------------------------------
    def press(self, btn, hold_ms=60, after_ms=250):
        m = self.h.mark()
        self.vp.inputs.button(btn, 0)
        self.s.run_ms(hold_ms)
        self.vp.inputs.button(btn, 1)
        self.s.run_ms(after_ms)
        return self.h.since(m)

    def st(self):
        return ST.get(self.h.u8(OFF_ST), self.h.u8(OFF_ST))

    def open_audio_lab(self, length=None):
        import flows
        gi, s, h = self.gi, self.s, self.h
        h.arm()
        if length:
            got = h.set_len(length)
            self.check(f'stock Track Length knob sets the destination to {length} steps', got == length, got)
        flows.close_menu(s)
        self.vp.w32(self.d.sel + 0x0C, 1 << gi.MIDI)
        flows.open_menu(s)
        s.run_ms(180)
        for _ in range(24):
            s.turn(-1, after_ms=60)
        for _ in range(gi.MENU_GENESIS):
            s.turn(1, after_ms=120)
        s.tap(flows.BTN_ENTER, after_ms=350)
        s.run_ms(250)
        h.ui()
        for _ in range(10):
            if h.u8(OFF_LAB) == LAB_AUDIO:
                break
            h.tap(BTN_TOP, 160)
        return h.base != 0 and h.u8(OFF_LAB) == LAB_AUDIO

    def set_param(self, off, target):
        h = self.h
        for _ in range(4):
            if h.u8(off) == target:
                return True
            h.focus(LABELS[off], limit=60)
            h.turns(target - h.u8(off))
        return h.u8(off) == target

    def configure(self, fixture=None, **kw):
        ok = True
        offs = dict(length=OFF_LEN, root=OFF_ROOT, vmin=OFF_VMIN, vmax=OFF_VMAX, gate=OFF_GATE, dens=OFF_DENS,
                    track=OFF_TRACK)
        for k, v in kw.items():
            ok &= self.set_param(offs[k], v)
        if fixture is not None:
            slot = self.ctx.slots[fixture]['slot'] if isinstance(fixture, str) else fixture
            ok &= self.set_param(OFF_ASRC, slot)
        return ok

    def analyse(self, pace_ms=0):
        self.pacer.update(k=pace_ms, last=-10 ** 9)
        m = self.h.mark()
        self.press(BTN_CLICK, after_ms=0)
        guard = 0
        while self.h.u8(OFF_ST) == 4 and guard < 3000:
            self.s.run_ms(20)
            guard += 1
        self.s.run_ms(200)
        self.pacer['k'] = 0
        return self.st(), self.events(), self.h.since(m)

    def events(self):
        n = self.h.u8(OFF_NEV)
        return [struct.unpack_from('<IBBBBI', self.h.rb(OFF_EVENTS, 12 * n), 12 * k) for k in range(n)]

    # ---- oracle -------------------------------------------------------------------------------------
    def reference_events(self, fixture):
        h, f = self.h, self.ctx.fx[fixture]
        import ga_session_unicorn as ga
        sens = float(np.float32(h.u8(OFF_DENS)) / np.float32(100.0))
        vel, limit, _ = ga.reference(self.ctx.ref_m, f['raw'], f['ch'], f['frames'], 44100, h.u8(OFF_LEN),
                                     self.ctx.tempo, sens)
        vmin, vmax, root, gate = h.u8(OFF_VMIN), h.u8(OFF_VMAX), h.u8(OFF_ROOT), h.u8(OFF_GATE)
        dur = max(1, (480 * gate + 50) // 100)
        return [(i * 480, root, min(max(v, vmin), vmax), 0, 0, dur) for i, v in enumerate(vel) if v]

    @staticmethod
    def native_of(ev):
        tick, note, vel, _ch, _f, dur = ev
        return tick // 480, note, vel, min(3840, (dur * 60 + 240) // 480)

    def oracle(self, before, events, policy):
        """Expected destination after Apply. None marks a field the documented semantics leave
        unspecified (note/velocity/duration of a step that REPLACE_REGION switched off)."""
        exp = [tuple(x) for x in before]
        steps = {self.native_of(e)[0]: self.native_of(e) for e in events}
        r0, r1 = min(steps), max(steps)
        for s_ in range(r0, r1 + 1):
            b = before[s_]
            if s_ in steps:
                _, note, vel, dur = steps[s_]
                exp[s_] = (1, note, vel, dur, 0x80)
            elif policy == 'replace' and (b[0] or ((b[4] & 0x80) and (b[4] & 0x7F))):
                exp[s_] = (0, None, None, None, 0x80)
        return exp, (r0, r1)

    @staticmethod
    def compare(after, exp):
        bad = []
        for i, (a, e) in enumerate(zip(after, exp)):
            if any(ev is not None and av != ev for av, ev in zip(a, e)):
                bad.append((i, a, e))
        return bad

    def writes(self, phase):
        return [w for w in self.audit if w[0] == phase]

    # ---- MIDI output model (§11) -------------------------------------------------------------------
    def capture_playback(self, ms=1500):
        """Play the project with the audio clock on and the opt-in LPUART4 transmit-completion model
        (see a2i_midi_probe.py): every byte the firmware's own LPUART4 handler writes to DATA, and the
        firmware's USB MIDI transmit calls (stubbed: no USB device)."""
        import hle
        vp, s = self.vp, self.s
        tx, usb = [], []
        vp.write_rules[LPUART4 + 0x1C] = lambda v, a, sz, val: tx.append((v.ms, val & 0xFF))
        stub = vp.addr_hooks[USB_MIDI_TX & ~1]

        def on_usb(v):
            usb.append(v.ms)
            stub(v)
        vp.addr_hooks[USB_MIDI_TX & ~1] = on_usb

        def uart_irq(v):
            for _ in range(4):
                if not (v.mmio_w.get(LPUART4 + 0x18, 0) & (3 << 22)) or v.irq_masked():
                    return
                v.ipsr = 39
                v.call_isr(39)
                v.ipsr = 0
        hle.enable_audio(vp)
        vp.periodic = list(vp.periodic) + [uart_irq]
        seq = vp.r32(vp.profile['app'] + 0x10)
        playing = lambda: vp.call_fn(vp.r32(vp.r32(seq) + 0x28), seq) & 1  # noqa: E731
        prev, self.phase = self.phase, 'playback'
        s.run_ms(100)
        for _ in range(2):
            s.tap(BTN_BACK, hold_ms=40, after_ms=200)
        self.left_genesis = self.h.wmode()
        s.tap(BTN_PLAY, hold_ms=40, after_ms=100)
        was = playing()
        s.run_ms(ms)
        s.tap(BTN_PLAY, hold_ms=40, after_ms=300)
        self.phase = prev
        msgs, k = [], 0
        while k < len(tx):
            b = tx[k][1]
            n = 3 if (b & 0xF0) in (0x80, 0x90, 0xA0, 0xB0, 0xE0) else 2 if (b & 0xF0) in (0xC0, 0xD0) else 1
            msgs.append([x[1] for x in tx[k:k + n]])
            k += n
        return dict(wmode_after_back=self.left_genesis, played=bool(was), stopped=not playing(), uart_bytes=len(tx), messages=msgs,
                    note_messages=[m for m in msgs if (m[0] & 0xE0) == 0x80], usb_midi_tx_calls=len(usb))


class Ctx:
    pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ppf')
    ap.add_argument('--a2e-fixtures', required=True)
    ap.add_argument('--a2h-fixtures', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--g6d', default='/tmp/freeplay-g6d')
    ap.add_argument('--only', default='')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    work = os.environ.setdefault('VPLAY_DIR', '/tmp/a2h-vplay')
    os.makedirs(work, exist_ok=True)
    ctx = Ctx()
    ctx.ppf, lines = a.ppf, []

    def log(msg):
        print(msg, flush=True)
        lines.append(msg)
    ctx.log = log
    ctx.syms = {}
    for line in open(os.path.join(a.g6d, 'cfw', 'targets', 'playplus-1.3.0', 'symbols.ld')):
        m_ = re.match(r'\s*(\w+)\s*=\s*(0x[0-9a-fA-F]+)\s*;', line)
        if m_:
            ctx.syms[m_.group(1)] = int(m_.group(2), 16)
    for line in open(os.path.join(os.path.dirname(os.path.abspath(a.ppf)), 'link.map')):
        p = line.split()
        if len(p) >= 2 and p[0].startswith('0x'):
            ctx.syms[p[-1]] = int(p[0], 16)
    ctx.fx = {}
    for d_ in (a.a2e_fixtures, a.a2h_fixtures):
        for line in open(os.path.join(d_, 'manifest.txt')):
            if not line.startswith('#'):
                n, ch, fr, _, _ = line.split()
                ctx.fx[n] = dict(ch=int(ch), frames=int(fr), raw=open(os.path.join(d_, n + '.raw'), 'rb').read(),
                                 wav=os.path.join(d_, n + '.wav'))
    t0 = time.time()
    boot_snap = os.path.join(work, os.path.basename(a.ppf) + '.a2h.boot.snap')
    ctx.import_snap = os.path.join(work, os.path.basename(a.ppf) + '.a2h.imported.snap')
    if not os.path.exists(boot_snap):
        import boot
        import stage
        if not os.path.exists(os.path.join(ROOT, 'rebuild', 'export', 'functions.tsv')):
            boot.fnnames = lambda: hex
        files = {f'/Samples/{n}.wav': open(ctx.fx[n]['wav'], 'rb').read() for n in FIXTURES}
        log('booting the F6 candidate with the A2E and A2H fixtures on the card (one-off) ...')
        _, reason = stage.stage(a.ppf, None, boot_snap, insns=BOOT_MS * 100_000, seconds=3600, quiet=True,
                                sd_files=files)
        log(f'boot stage ended: {reason}; {time.time() - t0:.0f}s')
    if not os.path.exists(ctx.import_snap):
        from session import Session
        import flows
        s = Session(boot_snap, ppf=a.ppf)
        s.vp.eve.max_log = 2_000_000
        s.run_ms(300)
        flows.load_samples(s, list(range(len(FIXTURES))), settle_ms=8000)
        s.run_ms(500)
        s.save(ctx.import_snap)
        log(f'stock import of {len(FIXTURES)} fixtures saved to {ctx.import_snap}; {time.time() - t0:.0f}s')

    import s1_arm_unicorn as s1
    os.makedirs(os.path.join(a.out, 'ref'), exist_ok=True)
    rcode, rsyms, _ = s1.build(a.g6d, os.path.join(a.out, 'ref'), 's1')
    ctx.ref_m = s1.Machine(rcode, rsyms)

    # slots and tempo, from a probe session
    probe = Case(ctx, 'probe')
    ctx.slots = {}
    for i in range(SLOTS):
        en = probe.entry(i)
        if en['frames'] and en['chans']:
            for n in FIXTURES:
                if en['name'].lower().startswith(n) and n not in ctx.slots:
                    ctx.slots[n] = dict(en, slot=i)
    vp = probe.vp
    proj = vp.r32(vp.profile['app'] + APP_PATMGR)
    ctx.tempo = struct.unpack('<f', bytes(vp.mu.mem_read(proj + PROJ_TEMPO, 4)))[0]
    ctx.empty_slot = next(i for i in range(SLOTS) if not probe.entry(i)['frames'])
    results = list(probe.results)
    log(f'fixtures in pool slots {[(n, v["slot"]) for n, v in ctx.slots.items()]}; tempo {ctx.tempo}; '
        f'empty slot {ctx.empty_slot}')
    results.append(dict(case='setup', name='every fixture imported by the stock importer',
                        ok=len(ctx.slots) == len(FIXTURES), detail={n: v['slot'] for n, v in ctx.slots.items()}))
    del probe

    from a2i_cases import CASES
    only = [x for x in a.only.split(',') if x]
    records, observations = {}, []
    for name, fn in CASES:
        if only and name not in only:
            continue
        log(f'==== case {name} ({time.time() - t0:.0f}s)')
        c = Case(ctx, name)
        rec = dict(case=name)
        try:
            fn(c, rec, a.out)
        except Exception:
            c.check('case ran to completion', False, traceback.format_exc()[-1500:])
        c.check('emulator still running, no fault', not c.vp.stopped, c.vp.stopped)
        rec['writes_by_phase'] = {}
        for w in c.audit:
            rec['writes_by_phase'].setdefault(w[0], []).append(w[1:])
        rec['observations'] = c.observations
        rec['apply_entries'] = c.apply_entries
        rec['edit_labels'] = c.edit_labels
        rec['allocations'] = c.allocs
        rec['extension_operator_new'] = c.news
        rec['irq_watch'] = dict(writes=c.watch, nvic_iser_writes=c.nvic,
                                gpt1=[c.vp.mmio_w.get(0x401EC000 + o, 0) for o in range(0, 0x28, 4)],
                                holder=c.vp.r32(0x200064C0), callable=c.vp.r32(0x20005DF0),
                                sig_func=c.vp.r32(0x20001630))
        records[name] = rec
        results += c.results
        observations += c.observations
        json.dump(rec, open(os.path.join(a.out, f'case_{name}.json'), 'w'), indent=1, default=str)
        del c
    npass = sum(r['ok'] for r in results)
    log(f'{npass}/{len(results)} passed; {time.time() - t0:.0f}s')
    json.dump(dict(ppf=a.ppf, ppf_sha256=hashlib.sha256(open(a.ppf, 'rb').read()).hexdigest(), tempo=ctx.tempo,
                   slots={n: v['slot'] for n, v in ctx.slots.items()}, checks=results, observations=observations, passed=npass,
                   total=len(results)), open(os.path.join(a.out, 'a2i_native_apply.json'), 'w'), indent=1, default=str)
    open(os.path.join(a.out, 'a2i_native_apply_console.txt'), 'w').write('\n'.join(lines) + '\n')
    return 0 if npass == len(results) else 1


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.exit(main())
