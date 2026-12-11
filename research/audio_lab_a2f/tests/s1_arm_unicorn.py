#!/usr/bin/env python3
"""S1 ARM differential: execute the frozen engine (with the corrected A2E helpers) and the S1 engine
as Thumb-2 hard-float code in Unicorn on identical inputs and require bit-identical results
(status codes, event bytes, final engine state). Also records the compiler-helper call count and
the executed instruction count per variant on a reference workload.

Emulator-only; no firmware, no device timing claims.
usage: s1_arm_unicorn.py --tree G6D_TREE --out DIR [--random N]"""
import argparse
import json
import os
import random
import struct
import subprocess
import sys

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE, UC_HOOK_BLOCK
from unicorn import arm_const as A

HERE = os.path.dirname(os.path.abspath(__file__))
A2F = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(A2F, '..', '..'))
A2C = os.path.join(ROOT, 'research', 'audio_lab_a2c')
A2D = os.path.join(ROOT, 'research', 'audio_lab_a2d')
A2E = os.path.join(ROOT, 'research', 'audio_lab_a2e')
sys.path.insert(0, os.path.join(A2D, 'tools'))
from dry_link_measure import CFLAGS  # noqa: E402

BASE = 0x60800000
RET = 0x10000
JOB, STATE, OUT, PCM = 0x20000000, 0x20000100, 0x20001000, 0x20100000
PCM_MAX = 0x00F00000
STACK_TOP = 0x2000F000

VARIANTS = {
    'frozen': [os.path.join(A2C, 'src', 'al_rhythm_min.c'), os.path.join(A2E, 'src', 'a2e_aeabi.c')],
    's1': [os.path.join(A2F, 'src', 'al_rhythm_s1.c')],
}


def build(tree, out, name):
    sys.path.insert(0, os.path.join(tree, 'cfw', 'tools'))
    from link import Linker
    tdir = os.path.join(tree, 'cfw', 'targets', 'playplus-1.3.0')
    img = json.load(open(os.path.join(tdir, 'target.json')))['images'][0]
    srcs = [os.path.join(HERE, 's1_arm_driver.c')] + VARIANTS[name] + [os.path.join(A2D, 'src', 'a2d_string.c'),
                                                                      os.path.join(tree, 'cfw', 'src', 'genesis_aeabi.c')]
    objs = []
    for s in srcs:
        o = os.path.join(out, f'{name}_' + os.path.splitext(os.path.basename(s))[0] + '.o')
        subprocess.run(['clang'] + img['cpu'] + CFLAGS + [f'-I{os.path.join(A2C, "include")}', f'-I{tdir}',
                                                         f'-I{os.path.join(tree, "cfw", "src")}', f'-I{os.path.join(A2D, "thumb_sys")}', '-c', s, '-o', o],
                       check=True)
        objs.append(o)
    lk = Linker(BASE, {}, BASE + 0x10000, {}, None, gc=True, gc_keep={'drv_run'})
    for o in objs:
        lk.add(o)
    code = lk.link()
    und = subprocess.run(['llvm-nm', '-u'] + objs[1:2], capture_output=True, text=True).stdout.split()
    return code, lk.symbols, [u for u in und if u not in ('U',)]


class Machine:
    def __init__(self, code, syms):
        self.mu = mu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
        mu.ctl_set_cpu_model(A.UC_CPU_ARM_MAX)
        mu.mem_map(0, 0x100000)
        mu.mem_map(0x20000000, 0x01000000)
        mu.mem_map(BASE, 0x20000)
        mu.mem_write(BASE, code)
        mu.mem_write(RET, b'\x00\xbf' * 8)
        mu.reg_write(A.UC_ARM_REG_C1_C0_2, 0xF << 20)
        mu.reg_write(A.UC_ARM_REG_FPEXC, 0x40000000)
        self.syms = syms
        self.helpers = {syms[n] & ~1: n for n in ('__aeabi_uldivmod', '__aeabi_ul2f') if n in syms}
        self.min_sp = STACK_TOP

    def run(self, pcm, frames, ch_eff, rate, ch, hop, chunk, out_cap, cancel_at, sens, count=False):
        mu = self.mu
        mu.mem_write(PCM, pcm)
        mu.mem_write(STATE, b'\xA5' * 0x100)
        mu.mem_write(OUT, b'\x5A' * (12 * out_cap + 16))
        mu.mem_write(JOB, struct.pack('<IIIIiIHHfIIiiII', PCM, frames, chunk, out_cap, cancel_at, rate, ch, hop, sens,
                                      STATE, OUT, 0, 0, 0, 0))
        mu.reg_write(A.UC_ARM_REG_R0, JOB)
        mu.reg_write(A.UC_ARM_REG_SP, STACK_TOP)
        mu.reg_write(A.UC_ARM_REG_LR, RET | 1)
        stats = {'insns': 0, 'helper_calls': 0}
        hooks = []
        if count:
            def code_hook(uc, addr, size, _):
                stats['insns'] += 1
                sp = uc.reg_read(A.UC_ARM_REG_SP)
                if sp < self.min_sp:
                    self.min_sp = sp
            hooks.append(mu.hook_add(UC_HOOK_CODE, code_hook, None, BASE, BASE + 0x10000))
        if self.helpers:
            def blk(uc, addr, size, _):
                if addr in self.helpers:
                    stats['helper_calls'] += 1
            hooks.append(mu.hook_add(UC_HOOK_BLOCK, blk, None, BASE, BASE + 0x10000))
        mu.emu_start(self.syms['drv_run'] | 1, RET, count=0)
        for h in hooks:
            mu.hook_del(h)
        job = struct.unpack('<IIIIiIHHfIIiiII', bytes(mu.mem_read(JOB, 56)))
        init_st, st, total, calls = job[11], job[12], job[13], job[14]
        ev = bytes(mu.mem_read(OUT, 12 * total)) if total else b''
        state = bytes(mu.mem_read(STATE, 0x60)) if init_st == 0 else b''
        return (init_st, st, total, calls, ev, state), stats


def sig(rnd, frames, ch, kind, rate):
    period = max(1, rate * 60 // rnd.randint(40, 300) // rnd.randint(1, 4))
    decay = rnd.randint(50, 3000)
    amp = rnd.randint(500, 32767)
    out = []
    for i in range(frames):
        for c in range(ch):
            if kind == 0:
                t = (i + c * 37) % period
                v = (amp * (decay - t) // decay) * (1 if i & 1 else -1) if t < decay else 0
                v += rnd.randint(-30, 30)
            elif kind == 1:
                v = rnd.randint(-32768, 32767) if (i // (1 + period // 3)) & 1 else rnd.randint(-100, 100)
            elif kind == 2:
                v = 0 if ((i // 4410) & 3) == 3 else rnd.choice((-32768, 32767))
            else:
                v = -32768 if rnd.randrange(2000) == 0 else 0
            out.append(max(-32768, min(32767, v)))
    return struct.pack(f'<{len(out)}h', *out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tree', default='/tmp/freeplay-g6d')
    ap.add_argument('--out', default='/tmp/a2f-s1-arm')
    ap.add_argument('--random', type=int, default=240)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    machines, info, fresh = {}, {}, {}
    for name in VARIANTS:
        code, syms, und = build(a.tree, a.out, name)
        machines[name] = Machine(code, syms)
        fresh[name] = (code, syms)
        info[name] = {'image_bytes': len(code), 'engine_undefined': und,
                      'helpers_linked': sorted(n for n in syms if n.startswith('__aeabi_ul'))}
        print(f'{name}: image {len(code)} B, engine object undefined symbols {und}, '
              f'64-bit helpers linked {info[name]["helpers_linked"]}')
    rnd = random.Random(20261210)
    cases = []
    for rate in (0, 7999, 8000, 11025, 22050, 44100, 48000, 96000, 192000):
        for ch in (0, 1, 2, 3):
            cases.append(dict(rate=rate, ch=ch, hop=0, frames=9000, chunk=256, kind=0, cap=256, cancel=-1, sens=0.55))
    for chunk in (1, 7, 256, 257, 4096, 70000):
        for kind in range(4):
            cases.append(dict(rate=44100, ch=1 + (kind & 1), hop=0, frames=22050, chunk=chunk, kind=kind, cap=256,
                              cancel=-1, sens=0.55))
    for hop in (1, 31, 32, 33, 441, 4096, 32768, 65535):
        for ch in (1, 2):
            cases.append(dict(rate=44100, ch=ch, hop=hop, frames=140000 if hop >= 32768 else 30000, chunk=1024,
                              kind=2, cap=256, cancel=-1, sens=0.55))
    for cap in range(4):
        cases.append(dict(rate=44100, ch=1, hop=0, frames=44100, chunk=256, kind=0, cap=cap, cancel=-1, sens=0.9))
    for ca in range(4):
        cases.append(dict(rate=44100, ch=2, hop=0, frames=22050, chunk=512, kind=0, cap=256, cancel=ca, sens=0.55))
    for _ in range(a.random):
        cases.append(dict(rate=rnd.choice((8000, 11025, 16000, 22050, 32000, 44100, 48000, 96000)),
                          ch=rnd.choice((1, 2)), hop=rnd.choice((0, 0, 0, rnd.randrange(65536))),
                          frames=rnd.randint(1, 40000), chunk=rnd.randint(1, rnd.choice((300, 5000))),
                          kind=rnd.randrange(4), cap=rnd.choice((256,) * 9 + (rnd.randrange(8),)),
                          cancel=rnd.choice((-1,) * 19 + (rnd.randrange(6),)), sens=rnd.randrange(101) / 100))
    same, diff, kinds, helper_calls, events = 0, [], {}, {'frozen': 0, 's1': 0}, 0
    for i, c in enumerate(cases):
        ch_eff = c['ch'] if c['ch'] else 1
        pcm = sig(rnd, c['frames'], ch_eff, c['kind'], c['rate'] or 44100)
        res = {}
        for name, m in machines.items():
            r, st = m.run(pcm, c['frames'], ch_eff, c['rate'], c['ch'], c['hop'], c['chunk'], c['cap'], c['cancel'],
                          c['sens'])
            res[name] = r
            helper_calls[name] += st['helper_calls']
        key = f'init={res["s1"][0]} st={res["s1"][1]}'
        kinds[key] = kinds.get(key, 0) + 1
        events += res['s1'][2]
        if res['frozen'] == res['s1']:
            same += 1
        else:
            diff.append((i, c))
    print(f'ARM differential: {same}/{len(cases)} cases bit-identical (status, events, final state); '
          f'events compared {events}; outcomes {kinds}')
    print(f'64-bit helper calls executed: frozen {helper_calls["frozen"]}, s1 {helper_calls["s1"]}')
    for d in diff[:5]:
        print('  DIFF', d)
    # reference workload: 4 x 256-frame chunks of the A2E clean fixture shape (44.1 kHz stereo click train)
    prof = {}
    rr = random.Random(7)
    pcm = sig(rr, 1024, 2, 0, 44100)
    for name in machines:
        m = Machine(*fresh[name])  # fresh translation cache so the counting hook sees every block
        _, st = m.run(pcm, 1024, 2, 44100, 2, 0, 256, 64, -1, 0.55, count=True)
        prof[name] = {'insns_1024_frames_4x256': st['insns'], 'helper_calls': st['helper_calls'],
                      'stack_bytes': STACK_TOP - m.min_sp}
    print(f'instruction profile (driver+engine, 1024 stereo frames as 4x256): {prof}')
    json.dump({'variants': info, 'cases': len(cases), 'identical': same, 'events': events, 'outcomes': kinds,
               'helper_calls': helper_calls, 'profile': prof, 'diffs': diff[:20]},
              open(os.path.join(a.out, 's1_arm_results.json'), 'w'), indent=1)
    return 0 if not diff else 1


if __name__ == '__main__':
    sys.exit(main())
