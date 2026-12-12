"""A2H §13: the stock newlib-nano heap lock and interrupt masking around _malloc_r / _sbrk.
usage: python3 alloc_lock_scan.py [G6D_TREE]   (needs PlayPlus_v1.3.0.ppf in the G6D tree, gitignored)"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../audio_lab_a2g/tools')]
from slot_writers import load, BASE  # noqa: E402
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS  # noqa: E402

g6d = sys.argv[1] if len(sys.argv) > 1 else '/tmp/freeplay-g6d'
cwd = os.getcwd()
os.chdir(g6d)
img = load('PlayPlus_v1.3.0.ppf', g6d)
os.chdir(cwd)
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)


def dis(a, n):
    return list(md.disasm(img[a - BASE:a - BASE + n], a))


RANGES = {'_malloc_r': (0x60150bf4, 0x110), 'sbrk_r helper': (0x60150bb4, 0x40), '_sbrk': (0x601713e0, 0x34),
          '__malloc_lock': (0x60153118, 6), '__malloc_unlock': (0x60153124, 6),
          '__retarget_lock_*': (0x601509e0, 10)}
for name, (a, n) in RANGES.items():
    ins = dis(a, n)
    calls = [f'{i.address:#x} {i.mnemonic} {i.op_str}' for i in ins if i.mnemonic in ('bl', 'blx', 'b.w')]
    mask = [f'{i.address:#x} {i.mnemonic} {i.op_str}' for i in ins
            if i.mnemonic.startswith('cpsi') or (i.mnemonic == 'msr' and any(k in i.op_str for k in
                                                                              ('primask', 'basepri', 'faultmask')))]
    print(f'{name} {a:#x}: calls {calls}; interrupt masking {mask or "none"}')
for a in (0x601509e4, 0x601509e8):
    i = dis(a, 2)[0]
    print(f'lock hook {a:#x}: {i.mnemonic} {i.op_str}')
