#!/usr/bin/env python3
"""Drive the A2J-H1 hybrid prototype through the Genesis UI.

Generate and Apply are button presses. genesis_audio_load is not called from
this harness. disk_read stays the emulator card fill, which is not hardware.
"""
import json
import os
import shutil
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
WORK = '/tmp/a2jh1b-vplay'
SRC_IMG = '/tmp/a2js0c-vplay/sd.img'
SRC_SNAP = '/tmp/a2jh1b-vplay/proto.boot.snap'
GAR = '/AudioLab/source.gar'
os.makedirs(WORK, exist_ok=True)
os.environ['VPLAY_DIR'] = WORK

sys.path[:0] = [
    os.path.join(ROOT, 'cfw', 'vdev'),
    os.path.join(ROOT, 'cfw', 'tests'),
    os.path.join(ROOT, 'research', 'g5c_2', 'diagnostics'),
]

from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1  # noqa: E402
import g5c2_interact as gi  # noqa: E402

BTN_TOP, BTN_BOT, BTN_CLICK, BTN_SHIFT, BTN_BACK = 0, 3, 6, 10, 7
LAB_AUDIO, MIDI = 7, 8
OPEN, READ, CLOSE = 0x600AA8D0, 0x600AA920, 0x600AA894
NEW, FREE = 0x600AAB64, 0x601546D8
MALLOC, HEAP_FITS = 0x60150BF4, 0x6019A74D
DISK = 0x600BBCD0
FCLOSE = 0x600BEF04
APP_PATMGR, PROJ_TEMPO, PM_PLAYING = 0x4430, 0x1F0, 0x1C
# gen_preview begins at 120. Byte 139 is the high byte of event_count, not valid.
OFF_PREV, OFF_AUDIO, OFF_HASH, OFF_VALID = 120, 3208, 3212, 141
OFF_EVENTS, OFF_NEV, OFF_ST, OFF_TRACK = 464, 29, 4, 7
OFF_LEN, OFF_DENS, OFF_GATE, OFF_ROOT = 8, 9, 10, 11
OFF_VMIN, OFF_VMAX, OFF_RECOVERY = 14, 15, 28
OFF_APPLIED, OFF_DIAG, OFF_ASRC = 30, 32, 3206
STEP_SET, STEP_GET = 0x10, 0x18
P_NOTE, P_VEL, P_DUR, P_CHORD = 6, 0, 1, 10
FW_STEP_TOGGLE = 0x600DE6F1
LABELS = {OFF_LEN: 'Phrase', OFF_DENS: 'Sens', OFF_ROOT: 'Root', OFF_GATE: 'Gate%',
          OFF_VMIN: 'V.min', OFF_VMAX: 'V.max', OFF_ASRC: 'Sample', OFF_TRACK: 'Track'}
GA = {0: 'IDLE', 1: 'RUN', 2: 'DONE', 3: 'ERR_READ', 4: 'ERR_CHANGED', 5: 'ERR_ENGINE', 6: 'CANCELLED'}


def ram_ok(a):
    return (0x20000000 <= a < 0x20080000) or (0x20200000 <= a < 0x20300000)


def fnv(data):
    h = 2166136261
    for b in data:
        h ^= b
        h = (h * 16777619) & 0xFFFFFFFF
    return h


def seal(rec):
    rec = bytearray(rec)
    struct.pack_into('<I', rec, 76, fnv(rec[:76]))
    return bytes(rec)


def put_gar(data):
    from pyfat import Fat32
    img = os.path.join(WORK, 'sd.img')
    c = Fat32(img)
    got = c._lookup(GAR)
    if got is None:
        c.write_file(GAR, data)
        c.close()
        return
    parent, clus, _size = got
    chain = c._chain(clus)
    need = max(1, (len(data) + c.csize - 1) // c.csize)
    if need > len(chain):
        c.close()
        raise RuntimeError('record exceeds the existing cluster')
    for i, cl in enumerate(chain):
        if i < need:
            blk = data[i * c.csize:(i + 1) * c.csize]
            c._write(c._clus_lba(cl), blk + bytes(c.csize - len(blk)))
        else:
            c._write(c._clus_lba(cl), bytes(c.csize))
    raw = bytearray(c._read_chain(parent))
    for off in range(0, len(raw), 32):
        e = raw[off:off + 32]
        if not e or e[0] in (0, 0xE5) or e[11] == 0x0F:
            continue
        cl = (struct.unpack_from('<H', e, 20)[0] << 16) | struct.unpack_from('<H', e, 26)[0]
        if cl == clus:
            struct.pack_into('<I', raw, off + 28, len(data))
            break
    for i, cl in enumerate(c._chain(parent)):
        c._write(c._clus_lba(cl), bytes(raw[i * c.csize:(i + 1) * c.csize]))
    c.close()


def wipe_gar():
    from pyfat import Fat32
    img = os.path.join(WORK, 'sd.img')
    c = Fat32(img)
    got = c._lookup(GAR)
    if isinstance(got, tuple):
        parent, clus, _size = got
        raw = bytearray(c._read_chain(parent))
        for off in range(0, len(raw), 32):
            e = raw[off:off + 32]
            if not e or e[0] in (0, 0xE5) or e[11] == 0x0F:
                continue
            cl = (struct.unpack_from('<H', e, 20)[0] << 16) | struct.unpack_from('<H', e, 26)[0]
            if cl == clus:
                raw[off] = 0xE5
        for i, cl in enumerate(c._chain(parent)):
            c._write(c._clus_lba(cl), bytes(raw[i * c.csize:(i + 1) * c.csize]))
    c.close()


class Lab:
    def __init__(self, ppf, sample_get):
        self.h = gi.H(ppf, SRC_SNAP)
        self.d, self.s, self.vp = self.h.d, self.h.d.s, self.h.vp
        self.ops = []
        self.allocs = []
        self.frees = []
        self.sample_gets = []
        self.inject = {'left': 0}
        self.close_arm = {'on': False, 'n': 0, 'fired': 0}
        self.malloc_fail = 0
        self.malloc_skipped = []
        self.fail_next_read = False
        self._hooks(sample_get)
        self.rows = []

    def _hooks(self, sample_get):
        vp = self.vp

        def watch(kind):
            def hit(v):
                self.ops.append((kind, v.mu.reg_read(UC_ARM_REG_LR) & ~1))
                if kind == 'read' and self.fail_next_read:
                    self.fail_next_read = False
                    self.inject['left'] = 4
            return hit

        vp.hook_addr(OPEN, watch('open'))
        vp.hook_addr(READ, watch('read'))
        vp.hook_addr(CLOSE, watch('close'))
        if sample_get:
            vp.hook_addr(sample_get, watch('sample_get'))

        def on_new(v):
            sz = v.mu.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF
            lr = v.mu.reg_read(UC_ARM_REG_LR) & ~1
            self.allocs.append((sz, lr))

        def on_malloc(v):
            # fw_malloc_r(reent, size): size is r1. r0 is the reent pointer.
            sz = v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF
            lr = v.mu.reg_read(UC_ARM_REG_LR) & ~1
            if self.malloc_fail and sz == self.malloc_fail:
                self.malloc_fail = 0
                self.malloc_skipped.append((sz, lr))
                v.mu.reg_write(UC_ARM_REG_R0, 0)
                v.mu.reg_write(UC_ARM_REG_PC, v.mu.reg_read(UC_ARM_REG_LR))

        vp.hook_addr(MALLOC, on_malloc)

        def on_free(v):
            self.frees.append((v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF,
                               v.mu.reg_read(UC_ARM_REG_LR) & ~1))

        vp.hook_addr(NEW, on_new)
        vp.hook_addr(FREE, on_free)
        orig = vp.addr_hooks[DISK]

        def disk_hit(v):
            if self.inject['left'] > 0:
                self.inject['left'] -= 1
                v.mu.reg_write(UC_ARM_REG_R0, 4)
                v.mu.reg_write(UC_ARM_REG_PC, v.mu.reg_read(UC_ARM_REG_LR))
                return
            orig(v)

        vp.addr_hooks[DISK] = disk_hit

        def fclose_hit(v):
            if not self.close_arm['on']:
                return
            self.close_arm['n'] += 1
            if self.close_arm['n'] == 2:
                self.close_arm['fired'] += 1
                v.mu.reg_write(UC_ARM_REG_R0, 9)
                v.mu.reg_write(UC_ARM_REG_PC, v.mu.reg_read(UC_ARM_REG_LR))

        vp.hook_addr(FCLOSE, fclose_hit)

    def tempo(self):
        pr = self.vp.r32(self.vp.profile['app'] + APP_PATMGR)
        return struct.unpack('<f', bytes(self.vp.mu.mem_read(pr + PROJ_TEMPO, 4)))[0], pr

    def set_tempo(self, bpm):
        _cur, pr = self.tempo()
        self.vp.mu.mem_write(pr + PROJ_TEMPO, struct.pack('<f', float(bpm)))

    def audio(self):
        if not self.h.base:
            self.h.ui()
        p = self.vp.r32(self.h.base + OFF_AUDIO) if self.h.base else 0
        if not ram_ok(p):
            return {'ptr': p}
        raw = bytes(self.vp.mu.mem_read(p, 84))
        phase = raw[15]
        return {
            'ptr': p, 'phase': phase, 'phase_name': GA.get(phase, str(phase)),
            'steps': raw[16], 'sens': raw[17],
            'bpm_x10': struct.unpack_from('<H', raw, 12)[0],
            'vel': [(i, b) for i, b in enumerate(raw[18:82]) if b],
        }

    def events(self):
        n = self.h.u8(OFF_NEV)
        out = []
        blob = self.h.rb(OFF_EVENTS, 12 * n)
        for k in range(n):
            tick, note, vel, ch, _pad, dur = struct.unpack_from('<IBBBBI', blob, 12 * k)
            out.append({'index': k, 'tick': tick, 'step': tick // 480, 'note': note,
                        'velocity': vel, 'channel': ch, 'duration': dur})
        return out

    def view(self):
        h = self.h
        return {
            'wmode': h.wmode(), 'st': h.u8(OFF_ST), 'lab': h.u8(gi.OFF_LAB),
            'len': h.u8(OFF_LEN), 'dens': h.u8(OFF_DENS), 'gate': h.u8(OFF_GATE),
            'root': h.u8(OFF_ROOT), 'vmin': h.u8(OFF_VMIN), 'vmax': h.u8(OFF_VMAX),
            'asrc': h.u8(OFF_ASRC), 'nev': h.u8(OFF_NEV), 'applied': h.u8(OFF_APPLIED),
            'recovery': h.u8(OFF_RECOVERY), 'prev_valid': h.u8(OFF_VALID),
            'confirm': h.u8(31), 'prev_count': self.vp.r32(h.base + 138) & 0xFFFF if h.base else 0,
            'track': h.u8(OFF_TRACK),
            'dest_hash': self.vp.r32(h.base + OFF_HASH) if h.base else 0,
            'pattern_id': self.playing(),
            'native_len': h.u8(gi.OFF_NATIVE),
        }

    def begin(self):
        return len(self.ops), len(self.allocs), len(self.frees), self.close_arm['fired'], len(self.malloc_skipped)

    def end(self, mark, texts):
        o, a, f, fired, skipped = mark
        ops = self.ops[o:]
        return {
            'texts': list(texts)[-40:],
            'view': self.view(),
            'audio': self.audio(),
            'events': self.events(),
            'file_ops': [{'op': k, 'lr': hex(lr)} for k, lr in ops],
            'opens': sum(1 for k, _ in ops if k == 'open'),
            'reads': sum(1 for k, _ in ops if k == 'read'),
            'closes': sum(1 for k, _ in ops if k == 'close'),
            'sample_gets': sum(1 for k, _ in ops if k == 'sample_get'),
            'allocs': [sz for sz, _lr in self.allocs[a:]],
            'frees': [sz for sz, _lr in self.frees[f:]],
            'fclose_fired': self.close_arm['fired'] - fired,
            'malloc_skipped': list(self.malloc_skipped[skipped:]),
            'preview': self.preview(),
            'stopped': self.vp.stopped,
        }

    def act(self, name, fn):
        mark = self.begin()
        texts = fn()
        row = dict(name=name, **self.end(mark, texts or []))
        self.close_arm['on'] = False
        self.close_arm['n'] = 0
        self.inject['left'] = 0
        self.rows.append(row)
        v, au = row['view'], row['audio']
        print(name, 'st', v['st'], 'nev', v['nev'], 'valid', v['prev_valid'],
              'phase', au.get('phase_name'), 'opens', row['opens'],
              'sample', row['sample_gets'], 'texts', row['texts'][-4:], flush=True)
        return row

    def press(self, btn, hold_ms=60, after_ms=400):
        m = self.h.mark()
        self.vp.inputs.button(btn, 0)
        self.s.run_ms(hold_ms)
        self.vp.inputs.button(btn, 1)
        self.s.run_ms(after_ms)
        return self.h.since(m)

    def locate(self):
        magic = struct.pack('<I', gi.GN_MAGIC)
        hits = []
        for base, size in ((0x20000000, 0x80000), (0x20200000, 0x80000)):
            try:
                blob = bytes(self.vp.mu.mem_read(base, size))
            except Exception:
                continue
            start = 0
            while True:
                i = blob.find(magic, start)
                if i < 0:
                    break
                b = blob[i:i + 16]
                if len(b) >= 9 and b[4] <= 4 and b[5] <= LAB_AUDIO and b[6] < 48 and 1 <= b[8] <= 64:
                    hits.append(base + i)
                start = i + 4
        prefer = [a for a in hits if self.vp.mu.mem_read(a + 5, 1)[0] == LAB_AUDIO]
        self.h.base = (prefer or hits or [0])[0]
        return hits

    def open_audio(self, length):
        import flows
        h, s = self.h, self.s
        print('arm', flush=True)
        h.arm()
        print('set length', flush=True)
        got = h.set_len(length)
        print('length knob', got, 'wmode', h.wmode(), flush=True)
        flows.close_menu(s)
        self.vp.w32(self.d.sel + 0x0C, 1 << MIDI)
        flows.open_menu(s)
        s.run_ms(180)
        print('menu', h.texts()[-12:], flush=True)
        flows.enter_item(s, gi.MENU_GENESIS, after_ms=400)
        s.run_ms(300)
        hits = self.locate()
        print('after enter', 'wmode', h.wmode(), 'hits', [hex(x) for x in hits],
              'texts', h.texts()[-12:], flush=True)
        try:
            self.s.shot('/tmp/a2jh1b-open.png', scale=2)
        except Exception as exc:
            print('shot', exc, flush=True)
        for _ in range(10):
            self.locate()
            if self.h.base and h.u8(gi.OFF_LAB) == LAB_AUDIO:
                break
            h.tap(BTN_TOP, 180)
        self.locate()
        return got

    def set_param(self, off, target):
        h = self.h
        for _ in range(6):
            if h.u8(off) == target:
                return True
            if not h.focus(LABELS[off], limit=70):
                print('focus failed', LABELS[off], 'texts', h.texts()[-15:], flush=True)
                return False
            h.turns(target - h.u8(off))
        return h.u8(off) == target

    def read_steps(self, n=64):
        out = []
        for i in range(n):
            on = bool(self.d.is_on(MIDI, i))
            if not on and self.d.param(MIDI, i, P_NOTE) in (None, 0):
                out.append({'step': i, 'on': 0})
                continue
            out.append({
                'step': i, 'on': int(on),
                'note': self.d.param(MIDI, i, P_NOTE),
                'velocity': self.d.param(MIDI, i, P_VEL),
                'duration': self.d.param(MIDI, i, P_DUR),
                'chord': self.d.param(MIDI, i, P_CHORD),
            })
        return out

    def occupied(self, steps):
        return [s for s in steps if s.get('on')]

    def preview(self):
        if not self.h.base:
            return {}
        raw = self.h.rb(OFF_PREV, 24)
        track, step0, length, seed, count = struct.unpack_from('<iiiII', raw)
        return {
            'track': track, 'step0': step0, 'length': length, 'seed': seed,
            'event_count': count, 'generator': raw[20], 'valid': raw[21], 'policy': raw[22],
        }

    def playing(self):
        return self.vp.r32(self.vp.profile['app'] + APP_PATMGR + PM_PLAYING)

    def set_playing(self, value):
        self.vp.w32(self.vp.profile['app'] + APP_PATMGR + PM_PLAYING, value)

    def configure(self, length, dens=55, gate=50, root=60, vmin=1, vmax=127):
        return {
            'len': self.set_param(OFF_LEN, length),
            'dens': self.set_param(OFF_DENS, dens),
            'vmin': self.set_param(OFF_VMIN, vmin),
            'vmax': self.set_param(OFF_VMAX, vmax),
            'gate': self.set_param(OFF_GATE, gate),
            'root': self.set_param(OFF_ROOT, root),
        }

    def write_step(self, i, note=None, velocity=None, duration=None, chord=None, on=None):
        """Stock step setters. Fixture mutation, not an Apply."""
        d, vp = self.d, self.vp
        if on is not None and bool(on) != bool(d.is_on(MIDI, i)):
            vp.call_fn(FW_STEP_TOGGLE, d.sel, MIDI, i)
        st = d.step(MIDI, i)
        for param, value in ((P_NOTE, note), (P_VEL, velocity), (P_DUR, duration), (P_CHORD, chord)):
            if value is not None:
                vp.call_fn(d.vfn(st, STEP_SET), st, param, value)

    def in_audio(self):
        return self.h.wmode() == gi.WMODE_GENESIS and self.h.base and self.h.u8(gi.OFF_LAB) == LAB_AUDIO


def prepare_card(record):
    img = os.path.join(WORK, 'sd.img')
    if not os.path.exists(img):
        shutil.copy(SRC_IMG, img)
    put_gar(record)


def gar(name):
    return open('/tmp/a2jh1a-gar/' + name, 'rb').read()


def corrupt(kind, src):
    b = bytearray(src)
    if kind == 'magic':
        b[0:4] = b'\x00\x00\x00\x00'
    elif kind == 'checksum':
        b[76] ^= 0xFF
    elif kind == 'trunc':
        return bytes(b[:40])
    elif kind == 'trail':
        return bytes(b) + b'\x00'
    else:
        raise ValueError(kind)
    return bytes(b)


def copy_tree(src_img, dst_img, folder):
    """Copy one historical project directory onto the disposable card."""
    from pyfat import Fat32
    src, dst = Fat32(src_img), Fat32(dst_img)

    def rec(path):
        for name, attr, _size in src.listdir(path):
            child = path.rstrip('/') + '/' + name
            if attr & 0x10:
                try:
                    dst.mkdir(child)
                except Exception:
                    pass
                rec(child)
            else:
                data = src.read_file(child)
                if dst._lookup(child) is None:
                    dst.write_file(child, data)
    rec(folder)
    src.close()
    dst.close()


def main():
    ppf = sys.argv[1]
    only = sys.argv[2] if len(sys.argv) > 2 else ''
    syms = {}
    for line in open(os.path.join(os.path.dirname(ppf), 'link.map')):
        parts = line.split()
        if len(parts) == 2 and parts[0].startswith('0x'):
            syms[parts[1]] = int(parts[0], 16) & ~1
    sample_get = syms.get('cfw_sample_get', 0)
    base = open('/tmp/a2jh1a-gar/s64.gar', 'rb').read()
    out_dir = os.path.join(os.path.dirname(__file__), '..', 'evidence')
    os.makedirs(out_dir, exist_ok=True)
    all_rows = []

    def save(tag):
        path = os.path.join(out_dir, tag + '.json')
        with open(path, 'w') as f:
            json.dump(all_rows, f, indent=2)
        print('saved', path, len(all_rows), flush=True)

    def boot(record, tag, length=64, tempo_fix=True):
        prepare_card(record)
        lab = Lab(ppf, sample_get)
        tempo, _pr = lab.tempo()
        print(tag, 'project tempo', tempo, 'sample_get', hex(sample_get), flush=True)
        if tempo_fix and abs(tempo - 120.0) > 0.05:
            lab.set_tempo(120.0)
            print(tag, 'fixture tempo set to 120', flush=True)
        got = lab.open_audio(length)
        row = lab.act('open ' + tag, lambda: lab.h.texts()[-8:])
        row['track_length'] = got
        row['tempo_after'] = lab.tempo()[0]
        return lab

    def require_audio(lab, tag):
        if lab.in_audio():
            return True
        print('not in audio lab', lab.view(), flush=True)
        all_rows.extend(lab.rows)
        save(tag)
        return False

    def click(lab, name, after_ms=600, setup=None):
        before = lab.occupied(lab.read_steps())
        prev = lab.preview()

        def go():
            if setup:
                setup()
            return lab.press(BTN_CLICK, after_ms=after_ms)

        row = lab.act(name, go)
        row['dest_before'] = before
        row['dest_after'] = lab.occupied(lab.read_steps())
        row['preview_before'] = prev
        return row

    def bottom(lab, name, after_ms=500):
        before = lab.occupied(lab.read_steps())
        row = lab.act(name, lambda: lab.press(BTN_BOT, after_ms=after_ms))
        row['dest_before'] = before
        row['dest_after'] = lab.occupied(lab.read_steps())
        return row

    def capture(lab, name):
        raw = lab.h.rb(OFF_EVENTS, 12 * 7) if lab.h.base else b''
        return {
            'name': name,
            'view': lab.view(),
            'audio': lab.audio(),
            'preview': lab.preview(),
            'events': lab.events(),
            'event_bytes_hex': raw.hex(),
            'dest': lab.occupied(lab.read_steps()),
        }

    def back_if_error(lab, tag):
        if lab.h.u8(OFF_ST) == 2:
            lab.act(tag, lambda: lab.press(BTN_BACK, after_ms=300))

    def ensure_preview(lab, tag):
        back_if_error(lab, tag + '_back')
        lab.set_tempo(120.0)
        put_gar(base)
        if lab.h.u8(OFF_LEN) != 64:
            lab.set_param(OFF_LEN, 64)
        if lab.h.u8(OFF_DENS) != 55:
            lab.set_param(OFF_DENS, 55)
        if lab.h.u8(OFF_GATE) != 50:
            lab.set_param(OFF_GATE, 50)
        if lab.h.u8(OFF_ROOT) != 60:
            lab.set_param(OFF_ROOT, 60)
        if lab.h.u8(OFF_VMAX) != 127:
            lab.set_param(OFF_VMAX, 127)
        phase = lab.audio().get('phase')
        if phase != 2 or lab.h.u8(OFF_VALID) != 1 or lab.h.u8(OFF_NEV) == 0:
            click(lab, tag + '_seed')
        return lab.audio().get('phase') == 2 and lab.h.u8(OFF_VALID) == 1

    if only == 'matrix':
        lab = boot(base, 'matrix')
        if not require_audio(lab, 'matrix'):
            return
        lab.act('configure', lambda: [str(v) for v in lab.configure(64).values()])
        version = bytearray(base)
        struct.pack_into('<H', version, 4, 2)
        version = seal(version)
        flags = bytearray(base)
        flags[9] = 1
        flags = seal(flags)
        open('/tmp/a2jh1b-gar-version.gar','wb').write(version)
        open('/tmp/a2jh1b-gar-flags.gar','wb').write(flags)

        def run_fail(hid, setup):
            ready = ensure_preview(lab, hid)
            before = capture(lab, hid + '_before')
            before['seed_ready'] = ready

            def go():
                setup()
                return lab.press(BTN_CLICK, after_ms=700)

            # setup that only pokes tempo or the file can run before the click,
            # inside the same UI dispatch as Generate. Knob setups must run
            # first so the encoder is handled while the preview is still current.
            if hid in ('HB6', 'HB7'):
                setup()
                mid = capture(lab, hid + '_after_knob')
                row = click(lab, hid + '_generate')
            else:
                mid = None
                row = lab.act(hid + '_generate', go)
                row['dest_before'] = before['dest']
                row['dest_after'] = lab.occupied(lab.read_steps())
            bottom(lab, hid + '_apply')
            after = capture(lab, hid + '_after')
            all_rows.append(before)
            if mid:
                all_rows.append(mid)
            all_rows.append(after)
            back_if_error(lab, hid + '_back')
            lab.fail_next_read = False
            lab.close_arm['on'] = False
            lab.close_arm['n'] = 0
            print(hid, 'valid', after['view']['prev_valid'], 'nev', after['view']['nev'],
                  'confirm', after['view']['confirm'], 'hash', after['view']['dest_hash'],
                  'phase', after['audio'].get('phase_name'), 'st', after['view']['st'],
                  'recovery', after['view']['recovery'], flush=True)

        run_fail('HB1', lambda: (lab.set_tempo(110.0), wipe_gar()))
        run_fail('HB2', lambda: (lab.set_tempo(110.0), put_gar(corrupt('magic', base))))
        run_fail('HB3', lambda: (lab.set_tempo(110.0), put_gar(corrupt('checksum', base))))
        run_fail('HB4', lambda: (lab.set_tempo(110.0), put_gar(corrupt('trunc', base))))
        run_fail('HB5', lambda: (lab.set_tempo(110.0), put_gar(corrupt('trail', base))))
        run_fail('HB6', lambda: lab.set_param(OFF_LEN, 32))
        run_fail('HB7', lambda: lab.set_param(OFF_DENS, 15))
        # Fixture pokes, same class as the tempo poke: the knob is not what
        # clears the preview. Generate is still the UI click.
        run_fail('HB6F', lambda: lab.vp.mu.mem_write(lab.h.base + OFF_LEN, bytes([32])))
        run_fail('HB7F', lambda: lab.vp.mu.mem_write(lab.h.base + OFF_DENS, bytes([15])))
        run_fail('HB8', lambda: lab.set_tempo(110.0))
        run_fail('HB9', lambda: (setattr(lab, 'fail_next_read', True), lab.set_tempo(110.0)))
        run_fail('HB10', lambda: (lab.close_arm.__setitem__('on', True), lab.set_tempo(110.0)))
        run_fail('HB11', lambda: (lab.set_tempo(110.0), put_gar(version)))
        run_fail('HB12', lambda: (lab.set_tempo(110.0), put_gar(flags)))

        # Pending replacement confirmation, then a failed acquisition.
        ready = ensure_preview(lab, 'confirm')
        lab.write_step(2, note=40, velocity=20, duration=10, on=True)
        bottom(lab, 'confirm_enter')
        entered = capture(lab, 'confirm_entered')
        lab.act('confirm_then_missing', lambda: (
            lab.set_tempo(110.0), wipe_gar(), lab.press(BTN_CLICK, after_ms=700))[2])
        bottom(lab, 'confirm_apply_after_fail')
        after = capture(lab, 'confirm_after')
        all_rows.append(entered)
        all_rows.append(after)
        # Restore the step so this session's later Apply, if any, is not pre-occupied.
        if lab.d.is_on(MIDI, 2):
            lab.write_step(2, on=False)
        back_if_error(lab, 'confirm_back')
        # Fresh acquisition after the last failure.
        put_gar(base)
        lab.set_tempo(120.0)
        if lab.h.u8(OFF_LEN) != 64:
            lab.set_param(OFF_LEN, 64)
        if lab.h.u8(OFF_DENS) != 55:
            lab.set_param(OFF_DENS, 55)
        click(lab, 'recover_generate')
        bottom(lab, 'recover_apply')
        all_rows.append(capture(lab, 'recover_after_apply'))
        all_rows.extend(lab.rows)
        save('matrix')
        return

    if only == 'shift':
        lab = boot(base, 'shift')
        if not require_audio(lab, 'shift'):
            return
        lab.act('configure', lambda: [str(v) for v in lab.configure(64).values()])
        click(lab, 'generate')

        def shift_click():
            lab.vp.inputs.button(BTN_SHIFT, 0)
            lab.s.run_ms(30)
            texts = lab.press(BTN_CLICK, after_ms=500)
            lab.vp.inputs.button(BTN_SHIFT, 1)
            lab.s.run_ms(40)
            return texts

        lab.act('regen_shift', shift_click)
        click(lab, 'generate_again')
        all_rows.extend(lab.rows)
        save('shift')
        return

    if only == 'confirmfail':
        # Occupy the step before Generate so the preview hash matches it.
        # Bottom then enters replacement confirmation. A later failed
        # acquisition must drop that confirmation without writing.
        lab = boot(base, 'confirmfail')
        if not require_audio(lab, 'confirmfail'):
            return
        lab.act('configure', lambda: [str(v) for v in lab.configure(64).values()])
        lab.write_step(2, note=40, velocity=20, duration=10, on=True)
        click(lab, 'generate_over_occupied')
        bottom(lab, 'enter_confirm')
        entered = capture(lab, 'entered')
        lab.act('fail_missing', lambda: (lab.set_tempo(110.0), wipe_gar(), lab.press(BTN_CLICK, after_ms=700))[2])
        failed = capture(lab, 'after_fail')
        bottom(lab, 'bottom_after_fail')
        after = capture(lab, 'after_bottom')
        all_rows.extend([entered, failed, after])
        all_rows.extend(lab.rows)
        save('confirmfail')
        return

    if only == 'happy':
        lab = boot(base, 'happy')
        if not require_audio(lab, 'happy'):
            return
        lab.act('configure', lambda: [str(v) for v in lab.configure(64).values()])
        before = lab.occupied(lab.read_steps())
        lab.act('generate', lambda: lab.press(BTN_CLICK, after_ms=600))
        after = lab.occupied(lab.read_steps())
        all_rows.append({'name': 'preview_does_not_write', 'before': before, 'after': after})
        lab.act('generate_again', lambda: lab.press(BTN_CLICK, after_ms=500))
        lab.act('root_67', lambda: (lab.set_param(OFF_ROOT, 67), lab.press(BTN_CLICK, after_ms=500))[1])
        lab.act('clamp_100', lambda: (lab.set_param(OFF_VMAX, 100), lab.press(BTN_CLICK, after_ms=500))[1])
        lab.act('gate_80', lambda: (lab.set_param(OFF_GATE, 80), lab.press(BTN_CLICK, after_ms=500))[1])
        lab.act('gate_25', lambda: (lab.set_param(OFF_GATE, 25), lab.press(BTN_CLICK, after_ms=500))[1])
        lab.act('sample_slot', lambda: (
            lab.set_param(OFF_ASRC, (lab.h.u8(OFF_ASRC) + 1) & 0xFF),
            lab.press(BTN_CLICK, after_ms=500))[1])
        lab.act('restore_root_gate', lambda: (
            lab.set_param(OFF_ROOT, 60) and lab.set_param(OFF_VMAX, 127) and lab.set_param(OFF_GATE, 50),
            lab.press(BTN_CLICK, after_ms=500))[1])
        dest_before = lab.read_steps()
        lab.act('apply_empty', lambda: lab.press(BTN_BOT, after_ms=800))
        all_rows.append({'name': 'apply_readback', 'before': lab.occupied(dest_before),
                         'after': lab.occupied(lab.read_steps()), 'view': lab.view()})
        all_rows.extend(lab.rows)
        save('happy')
        return

    if only == 'fail':
        lab = boot(base, 'fail')
        if not require_audio(lab, 'fail'):
            return
        lab.act('configure', lambda: [str(v) for v in lab.configure(64).values()])
        click(lab, 'seed_preview')
        click(lab, 'regen_plain')

        def shift_click():
            lab.vp.inputs.button(BTN_SHIFT, 0)
            lab.s.run_ms(30)
            texts = lab.press(BTN_CLICK, after_ms=500)
            lab.vp.inputs.button(BTN_SHIFT, 1)
            lab.s.run_ms(40)
            return texts

        lab.act('regen_shift', shift_click)
        # Tempo is not a Genesis control. The poke forces the next Generate to
        # reopen because the finished snapshot's tenths no longer match.
        cases = [
            ('missing', lambda: (wipe_gar(), lab.set_tempo(110))),
            ('magic', lambda: (lab.set_tempo(120), put_gar(corrupt('magic', base)))),
            ('checksum', lambda: put_gar(corrupt('checksum', base))),
            ('truncated', lambda: put_gar(corrupt('trunc', base))),
            ('trailing', lambda: put_gar(corrupt('trail', base))),
            ('mismatch', lambda: put_gar(gar('sens15.gar'))),
            ('read_fail', lambda: (put_gar(base), lab.inject.__setitem__('left', 24))),
            ('close_fail', lambda: (put_gar(base), lab.close_arm.__setitem__('on', True))),
        ]
        for name, setup in cases:
            click(lab, name, setup=setup)
            bottom(lab, name + '_bottom')
        put_gar(base)
        lab.set_tempo(120)
        click(lab, 'reacquire_good')
        lab.act('phrase_32', lambda: [str(lab.set_param(OFF_LEN, 32))])
        click(lab, 'phrase_32_old_record')
        put_gar(gar('s32.gar'))
        click(lab, 'phrase_32_matching')
        lab.act('sens_15', lambda: [str(lab.set_param(OFF_DENS, 15))])
        click(lab, 'sens_15_old_record')
        lab.act('sens_restore', lambda: [str(lab.set_param(OFF_DENS, 55))])
        put_gar(gar('s32.gar'))
        click(lab, 'sens_55_reacquire')
        lab.set_tempo(110)
        all_rows.append({'name': 'tempo_poke_before_generate', 'preview': lab.preview(),
                         'view': lab.view(), 'phase': lab.audio()})
        click(lab, 'tempo_110_old_record')
        put_gar(gar('bpm110.gar'))
        # bpm110 is a 64-step record. Phrase is 32, so this is still a mismatch.
        click(lab, 'tempo_110_sixtyfour_record')
        lab.act('phrase_back_64', lambda: [str(lab.set_param(OFF_LEN, 64))])
        click(lab, 'tempo_110_matching')
        slot = lab.h.u8(OFF_ASRC)
        lab.act('sample_slot', lambda: [str(lab.set_param(OFF_ASRC, (slot + 1) & 0xFF))])
        click(lab, 'sample_slot_generate')
        all_rows.extend(lab.rows)
        save('fail')
        return

    if only == 'tempo':
        lab = boot(base, 'tempo')
        if not require_audio(lab, 'tempo'):
            return
        lab.act('configure', lambda: [str(v) for v in lab.configure(64).values()])
        click(lab, 'generate')
        lab.set_tempo(110)
        all_rows.append({'name': 'after_tempo_poke', 'preview': lab.preview(), 'view': lab.view(),
                         'audio': lab.audio(), 'tempo': lab.tempo()[0]})
        put_gar(gar('bpm110.gar'))
        click(lab, 'tempo_110_matching')
        lab.set_tempo(120)
        lab.act('sens_15', lambda: [str(lab.set_param(OFF_DENS, 15))])
        put_gar(gar('sens15.gar'))
        click(lab, 'sens_15_matching')
        lab.act('sample_slot', lambda: [str(lab.set_param(OFF_ASRC, (lab.h.u8(OFF_ASRC) + 1) & 0xFF))])
        click(lab, 'sample_slot_generate')
        lab.set_tempo(90)
        wipe_gar()
        click(lab, 'missing_after_valid')
        lab.act('back_from_error', lambda: lab.press(BTN_BACK, after_ms=400))
        put_gar(base)
        lab.set_tempo(120)
        lab.act('dens_back', lambda: [str(lab.set_param(OFF_DENS, 55))])
        click(lab, 'reacquire_after_back')

        def fail_read():
            lab.fail_next_read = True
            lab.set_tempo(100)
            return lab.press(BTN_CLICK, after_ms=700)

        # Rebuild a valid preview, then fail the read after open has started.
        put_gar(base)
        lab.set_tempo(120)
        click(lab, 'preview_before_read_inject')
        lab.act('read_after_open', fail_read)
        bottom(lab, 'read_after_open_bottom')
        all_rows.extend(lab.rows)
        save('tempo')
        return

    if only in ('len16', 'len32'):
        n = 16 if only == 'len16' else 32
        rec = gar('s16.gar' if n == 16 else 's32.gar')
        gate = 100 if n == 16 else 50
        lab = boot(rec, only, length=n)
        if not require_audio(lab, only):
            return
        lab.act('configure', lambda: [str(v) for v in lab.configure(n, gate=gate).values()])
        before = lab.occupied(lab.read_steps())
        click(lab, 'generate')
        all_rows.append({'name': 'preview_does_not_write', 'before': before,
                         'after': lab.occupied(lab.read_steps())})
        bottom(lab, 'apply', after_ms=800)
        all_rows.append({'name': 'apply_readback', 'after': lab.occupied(lab.read_steps()),
                         'view': lab.view()})
        if only == 'len16':
            click(lab, 'preview_for_exit')
            lab.act('back_from_preview', lambda: lab.press(BTN_BACK, after_ms=400))
            click(lab, 'generate_after_preview_back')
            lab.act('back_clears_preview', lambda: lab.press(BTN_BACK, after_ms=300))
            lab.act('leave', lambda: lab.press(BTN_BACK, after_ms=500))
            all_rows.append({'name': 'after_leave', 'wmode': lab.h.wmode(), 'view': lab.view(),
                             'audio': lab.audio(), 'preview': lab.preview()})
            import flows
            flows.open_menu(lab.s)
            lab.s.run_ms(250)
            all_rows.append({'name': 'menu_after_leave', 'wmode': lab.h.wmode(),
                             'texts': lab.h.texts()[-16:]})
            flows.close_menu(lab.s)
            lab.open_audio(n)
            lab.act('reenter', lambda: lab.h.texts()[-8:])
            lab.act('reconfigure', lambda: [str(v) for v in lab.configure(n, gate=gate).values()])
            click(lab, 'reenter_generate')
            try:
                copy_tree('/tmp/a2js0c-vplay/sd.img', os.path.join(WORK, 'sd.img'), '/Projects/Gamma')
                all_rows.append({'name': 'gamma_copied', 'ok': True})
            except Exception as exc:
                all_rows.append({'name': 'gamma_copied', 'ok': False, 'error': str(exc)})
            lab.act('back_before_project', lambda: lab.press(BTN_BACK, after_ms=300))
            lab.act('leave_for_project', lambda: lab.press(BTN_BACK, after_ms=400))
            flows.open_menu(lab.s)
            lab.s.run_ms(300)
            texts = lab.h.texts()[-20:]
            all_rows.append({'name': 'project_menu_attempt', 'wmode': lab.h.wmode(),
                             'texts': texts, 'audio': lab.audio(),
                             'note': 'Genesis input is swallowed while the view is up. '
                                     'This menu is opened only after Back leaves Genesis. '
                                     'Gamma was copied onto the disposable card after boot.'})
        all_rows.extend(lab.rows)
        save(only)
        return

    if only == 'occupied':
        lab = boot(base, 'occupied')
        if not require_audio(lab, 'occupied'):
            return
        lab.act('configure', lambda: [str(v) for v in lab.configure(64).values()])
        lab.write_step(2, note=40, velocity=20, duration=10, on=True)
        all_rows.append({'name': 'prefill', 'dest': lab.occupied(lab.read_steps())})
        click(lab, 'generate')
        bottom(lab, 'apply_empty_only', after_ms=700)
        bottom(lab, 'apply_replace', after_ms=800)
        all_rows.append({'name': 'replace_readback', 'after': lab.occupied(lab.read_steps()),
                         'view': lab.view()})
        all_rows.extend(lab.rows)
        save('occupied')
        return

    if only == 'stale':
        lab = boot(base, 'stale')
        if not require_audio(lab, 'stale'):
            return
        lab.act('configure', lambda: [str(v) for v in lab.configure(64).values()])
        click(lab, 'generate')
        mutations = [
            ('note', lambda: lab.write_step(0, note=50)),
            ('velocity', lambda: lab.write_step(1, velocity=40)),
            ('duration', lambda: lab.write_step(3, duration=15)),
            ('activation', lambda: lab.write_step(5, on=True, note=42, velocity=30, duration=20)),
            ('pattern', lambda: lab.set_playing((lab.playing() + 1) & 0xFFFFFFFF)),
        ]
        for name, mutate in mutations:
            click(lab, 'preview_' + name)
            mutate()
            all_rows.append({'name': 'mutated_' + name, 'dest': lab.occupied(lab.read_steps()),
                             'pattern_id': lab.playing(), 'preview': lab.preview()})
            bottom(lab, 'apply_' + name, after_ms=600)
        lab.act('track_knob', lambda: [str(lab.set_param(OFF_TRACK, (lab.h.u8(OFF_TRACK) + 1) & 0xFF))])
        bottom(lab, 'apply_after_track_knob')
        all_rows.extend(lab.rows)
        save('stale')
        return

    if only == 'recovery':
        lab = boot(base, 'recovery')
        if not require_audio(lab, 'recovery'):
            return
        lab.act('configure', lambda: [str(v) for v in lab.configure(64).values()])
        click(lab, 'generate')
        lab.h.poke(OFF_DIAG, bytes([4]))
        bottom(lab, 'fail_after_first_write', after_ms=800)
        click(lab, 'preview_for_lock')
        lab.h.poke(OFF_DIAG, bytes([7]))
        bottom(lab, 'fail_during_restore', after_ms=800)
        bottom(lab, 'apply_while_locked')
        click(lab, 'generate_while_locked')
        put_gar(base)
        click(lab, 'reload_while_locked')
        lab.vp.inputs.button(BTN_SHIFT, 0)
        lab.s.run_ms(30)
        lab.act('shift_back', lambda: lab.press(BTN_BACK, after_ms=300))
        lab.vp.inputs.button(BTN_SHIFT, 1)
        lab.s.run_ms(40)
        all_rows.append({'name': 'after_shift_back', 'view': lab.view(), 'audio': lab.audio()})
        all_rows.extend(lab.rows)
        save('recovery')
        return

    if only == 'alloc':
        lab = boot(base, 'alloc')
        if not require_audio(lab, 'alloc'):
            return
        lab.act('configure', lambda: [str(v) for v in lab.configure(64).values()])
        try:
            fits = lab.vp.call_fn(HEAP_FITS, 0x10000000) & 0xFFFFFFFF
        except Exception as exc:
            fits = 'error:' + str(exc)
        all_rows.append({'name': 'heap_fits_oversized', 'result': fits,
                         'class': 'direct call_fn, not a UI generate'})
        lab.malloc_fail = 0x54
        click(lab, 'malloc_null_session')
        click(lab, 'generate_after_malloc_null')
        lab.set_tempo(110)
        lab.malloc_fail = 0x250
        try:
            click(lab, 'malloc_null_during_open')
        except Exception as exc:
            all_rows.append({'name': 'malloc_null_during_open_exception', 'error': str(exc),
                             'stopped': lab.vp.stopped})
        all_rows.append({'name': 'after_open_injection', 'stopped': lab.vp.stopped,
                         'view': lab.view() if lab.h.base else {}, 'audio': lab.audio()})
        try:
            huge = lab.vp.call_fn(NEW, 0x10000000) & 0xFFFFFFFF
            all_rows.append({'name': 'operator_new_huge', 'result': hex(huge),
                             'stopped': lab.vp.stopped,
                             'class': 'direct call_fn of operator new, outside fw_file_open'})
        except Exception as exc:
            all_rows.append({'name': 'operator_new_huge', 'error': str(exc),
                             'stopped': getattr(lab.vp, 'stopped', None)})
        all_rows.extend(lab.rows)
        save('alloc')
        return

    print('unknown scenario', only)
    return


if __name__ == '__main__':
    raise SystemExit(main())
